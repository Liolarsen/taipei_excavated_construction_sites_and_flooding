# -*- coding: utf-8 -*-
"""
Automated Weekly Updater for Taipei Active Excavation Flood & Groundwater Web GIS.
Designed to run via GitHub Actions (.github/workflows/auto-update-sites.yml) or locally.

What it updates automatically from live official data.taipei endpoints:
  1. Active New Building Construction Sites (臺北市新建工程 CSV):
     - Updates construction stages & phase (Planned -> Excavating -> Post-Excavation)
     - Removes finished/completed buildings closed out of Taipei's active list
     - Adds newly started construction sites (with live current-year permit XML specs,
       TWD97->WGS84 conversion, metric lot polygon, Shapely flood/catchment/pump spatial
       joins, flood thresholds, basal heave FS, and 100% English translation)
  2. Active Municipal Public Works (臺北市政府工務局工程範圍圖 CSV):
     - Removes finished projects, updates schedules/budgets, adds newly awarded projects
  3. Recalculates 12-district summary statistics (districts.geojson), writes last_sync.json,
     and rebuilds the offline bundle.js automatically.

Auto-detects whether GeoJSON files live in ./data/ or repo root ./.
"""
import csv, datetime, io, json, math, pathlib, re, ssl, sys, urllib.request
import xml.etree.ElementTree as ET
from shapely.geometry import Point, Polygon, shape, mapping
from shapely.ops import transform
from pypinyin import lazy_pinyin

# Verified live official data.taipei direct download endpoints (HTTP 200)
URL_ACTIVE_BLDG_CSV = "https://data.taipei/api/frontstage/tpeod/dataset/resource.download?rid=222e604b-812d-42d8-acc9-fdf8d04e280e"
URL_PUBLIC_WORKS_CSV = "https://data.taipei/api/frontstage/tpeod/dataset/resource.download?rid=690fb291-77c0-484c-bbe8-d6babf45bc9b"
URL_PERMITS_CUR_XML = "https://data.taipei/api/frontstage/tpeod/dataset/resource.download?rid=43624c8e-c768-4b3c-93c4-595f5af7a9cb"

DIST_ZH_TO_EN = {
    "中正區": "Zhongzheng", "大同區": "Datong", "中山區": "Zhongshan",
    "松山區": "Songshan", "大安區": "Daan", "萬華區": "Wanhua",
    "信義區": "Xinyi", "士林區": "Shilin", "北投區": "Beitou",
    "內湖區": "Neihu", "南港區": "Nangang", "文山區": "Wenshan",
}
RIVER_EN = {
    "基隆河": "Keelung River", "淡水河": "Tamsui River", "新店溪": "Xindian River",
    "景美溪": "Jingmei River", "雙溪": "Shuangxi River", "磺溪": "Huangxi Stream",
    "磺港溪": "Huanggang Stream", "大坑溪": "Dakeng Stream", "四分溪": "Sifen Stream",
    "新生大排": "Xinsheng Main Drain",
}
AGENCY_EN = {
    "工務局公園路燈工程管理處": "Parks & Street Lights Office (PWD)",
    "工務局大地工程處": "Geotechnical Engineering Office (PWD)",
    "工務局新建工程處": "New Construction Office (PWD)",
    "工務局水利工程處": "Hydraulic Engineering Office (PWD)",
    "工務局衛生下水道工程處": "Sewerage Systems Office (PWD)",
}
CN_NUM = {"一": "1", "二": "2", "三": "3", "四": "4", "五": "5", "六": "6", "七": "7", "八": "8", "九": "9", "十": "10",
          "十一": "11", "十二": "12", "十三": "13", "十四": "14", "十五": "15"}

# =============================================================================
# PURE-PYTHON SUB-CENTIMETER TWD97 (EPSG:3826) -> WGS84 (EPSG:4326) CONVERTER
# =============================================================================
def twd97_to_wgs84(x, y):
    """Inverse Transverse Mercator (GRS80, CM=121E, k0=0.9999, FE=250000). Accurate < 1 cm."""
    a = 6378137.0
    b = 6356752.314245
    lon0 = math.radians(121.0)
    k0 = 0.9999
    dx = 250000.0
    e = math.sqrt(1.0 - (b * b) / (a * a))
    e2 = e * e
    x -= dx
    M = y / k0
    mu = M / (a * (1.0 - e2 / 4.0 - 3.0 * e2**2 / 64.0 - 5.0 * e2**3 / 256.0))
    e1 = (1.0 - math.sqrt(1.0 - e2)) / (1.0 + math.sqrt(1.0 - e2))
    J1 = 3.0 * e1 / 2.0 - 27.0 * e1**3 / 32.0
    J2 = 21.0 * e1**2 / 16.0 - 55.0 * e1**4 / 32.0
    J3 = 151.0 * e1**3 / 96.0
    J4 = 1097.0 * e1**4 / 512.0
    fp = mu + J1 * math.sin(2 * mu) + J2 * math.sin(4 * mu) + J3 * math.sin(6 * mu) + J4 * math.sin(8 * mu)
    ep2 = e2 / (1.0 - e2)
    C1 = ep2 * math.cos(fp) ** 2
    T1 = math.tan(fp) ** 2
    R1 = a * (1.0 - e2) / ((1.0 - e2 * math.sin(fp) ** 2) ** 1.5)
    N1 = a / math.sqrt(1.0 - e2 * math.sin(fp) ** 2)
    D = x / (N1 * k0)
    Q1 = N1 * math.tan(fp) / R1
    Q2 = D**2 / 2.0
    Q3 = (5.0 + 3.0 * T1 + 10.0 * C1 - 4.0 * C1**2 - 9.0 * ep2) * D**4 / 24.0
    Q4 = (61.0 + 90.0 * T1 + 298.0 * C1 + 45.0 * T1**2 - 3.0 * C1**2 - 252.0 * ep2) * D**6 / 720.0
    lat = fp - Q1 * (Q2 - Q3 + Q4)
    Q5 = D
    Q6 = (1.0 + 2.0 * T1 + C1) * D**3 / 6.0
    Q7 = (5.0 - 2.0 * C1 + 28.0 * T1 - 3.0 * C1**2 + 8.0 * ep2 + 24.0 * T1**2) * D**5 / 120.0
    lon = lon0 + (Q5 - Q6 + Q7) / math.cos(fp)
    return math.degrees(lat), math.degrees(lon)

def haversine_m(lat1, lon1, lat2, lon2):
    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2)**2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2)**2
    return 2.0 * R * math.asin(math.sqrt(a))

def make_metric_box_poly(lat, lon, area_m2):
    side = max(14.0, min(90.0, math.sqrt(max(200.0, area_m2))))
    dlat = (side / 2.0) / 111320.0
    dlon = (side / 2.0) / (111320.0 * math.cos(math.radians(lat)))
    coords = [
        [round(lon - dlon, 6), round(lat - dlat, 6)],
        [round(lon + dlon, 6), round(lat - dlat, 6)],
        [round(lon + dlon, 6), round(lat + dlat, 6)],
        [round(lon - dlon, 6), round(lat + dlat, 6)],
        [round(lon - dlon, 6), round(lat - dlat, 6)],
    ]
    return {"type": "Polygon", "coordinates": [coords]}

# =============================================================================
# STAGE CLASSIFICATION & TRANSLATION HELPERS (0 CJK IN EN FIELDS)
# =============================================================================
def parse_stage_raw(raw_progress):
    s = (raw_progress or "").strip()
    if not s:
        return "尚未申報進度", "Planned"
    # Format in Taipei CSV is often "1140812-連續壁" -> strip leading ROC date prefix
    m = re.match(r"^\d{6,7}-(.+)$", s)
    stage_zh = m.group(1).strip() if m else s
    if any(k in stage_zh for k in ("連續壁", "導溝", "觀測系統", "基樁", "排樁", "擋土", "開挖", "支撐", "構台", "基礎", "地下", "B1", "B2", "B3", "B4", "B5", "B6", "取土口")):
        phase = "Excavating"
    elif any(k in stage_zh for k in ("放樣", "尚未申報")):
        phase = "Planned"
    else:
        phase = "Post-Excavation"
    return stage_zh, phase

def cn_to_num(s):
    for k, v in sorted(CN_NUM.items(), key=lambda x: -len(x[0])):
        s = s.replace(k, v)
    return s

def pinyin_clean(txt):
    parts = [re.sub(r"[^A-Za-z0-9]", "", p) for p in lazy_pinyin(txt) if p.strip()]
    return "".join(p.capitalize() if i == 0 else p for i, p in enumerate(parts)) if len(parts) <= 4 else " ".join(p.capitalize() for p in parts)

def romanize_fallback(s):
    out = re.sub(r"[\u4e00-\u9fff]+", lambda m: " " + pinyin_clean(m.group(0)) + " ", s)
    return re.sub(r"\s+", " ", out).strip()

def translate_stage_en(zh):
    s = (zh or "").strip()
    if not s or s == "尚未申報進度":
        return "Pre-Construction (Pending Schedule)"
    s = s.replace("\u2f40", "支").replace("樓地版", "樓板").replace("樓地板", "樓板").replace("樓版", "樓板").replace("屋頂版", "屋頂板").replace("基礎版", "基礎板")
    s = s.replace("（", "(").replace("）", ")").replace("，", ", ").replace("、", ", ")
    rep = [
        ("連續壁", "Diaphragm Wall"), ("導溝", "Guide Wall"), ("觀測系統", "Geotechnical Monitoring"),
        ("擋土排樁", "Retaining Soldier Piles"), ("排樁", "Soldier Piles"), ("擋土牆", "Retaining Wall"),
        ("基樁", "Foundation Piles"), ("安全支撐", "Strut Bracing"), ("支撐", "Bracing"), ("構台", "Work Deck"),
        ("基礎開挖", "Foundation Excavation"), ("土方開挖", "Earth Excavation"), ("開挖", "Excavation"),
        ("基礎板", "Foundation Mat Slab"), ("屋頂板", "Roof Slab"), ("放樣", "Site Layout / Staking"),
        ("勘驗", " Inspection"), ("工程", ""), ("及", " & "), ("與", " & "), ("含", "incl. "),
    ]
    for k, v in rep:
        s = s.replace(k, v)
    s = re.sub(r"地下([一二三四五六七八九十\d]+)樓板", lambda m: f"B{cn_to_num(m.group(1))} Slab", s)
    s = re.sub(r"地上([一二三四五六七八九十\d]+)樓板", lambda m: f"{cn_to_num(m.group(1))}F Slab", s)
    s = re.sub(r"([一二三四五六七八九十\d]+)樓板", lambda m: f"{cn_to_num(m.group(1))}F Slab", s)
    s = re.sub(r"第([一二三四五六七八九十\d]+)[次層階段道]", lambda m: f"Stage {cn_to_num(m.group(1))} ", s)
    s = re.sub(r"第([一二三四五六七八九十\d]+)區", lambda m: f"Zone {cn_to_num(m.group(1))}", s)
    s = s.replace("版", " Slab").replace("棟", " Bldg")
    return romanize_fallback(s)

def translate_permit_en(pno):
    m = re.match(r"^(\d+)建字第(\d+)號?$", (pno or "").strip())
    return f"Permit {m.group(1)}-{m.group(2)}" if m else romanize_fallback(pno or "")

def translate_addr_en(addr, dist_en=""):
    s = (addr or "").strip()
    if not s or s in ("-", "無門牌"):
        return f"{dist_en} (Unnumbered Parcel)"
    s = re.sub(r"([一二三四五六七八九\d]+)段", lambda m: f" Sec. {cn_to_num(m.group(1))} ", s)
    s = re.sub(r"(\d+(?:[-~]\d+)?)巷", r" Ln. \1 ", s)
    s = re.sub(r"(\d+(?:[-~]\d+)?)弄", r" Aly. \1 ", s)
    s = re.sub(r"(\d+(?:[-~之]\d+)?)號", lambda m: " No. " + m.group(1).replace("之", "-") + " ", s)
    s = s.replace("北路", " N. Rd.").replace("南路", " S. Rd.").replace("東路", " E. Rd.").replace("西路", " W. Rd.")
    s = s.replace("大道", " Blvd.").replace("路", " Rd.").replace("街", " St.")
    return romanize_fallback(s)

def roc_to_iso(roc_str):
    s = re.sub(r"[^\d]", "", (roc_str or "").strip())
    if len(s) == 7:
        return f"{int(s[:3]) + 1911}-{s[3:5]}-{s[5:7]}"
    if len(s) == 6:
        return f"{int(s[:2]) + 1911}-{s[2:4]}-{s[4:6]}"
    return ""

# =============================================================================
# THRESHOLD & GEOTECHNICAL RECALCULATION
# =============================================================================
def recalc_thresholds_and_geotech(p):
    area = max(80.0, float(p.get("area_m2", 600) or 600))
    curb = float(p.get("curb_cm", 30) or 30)
    pump = float(p.get("pump_m3h", 100) or 100)
    sump = float(p.get("sump_m3", 150) or 150)
    phase = "Excavating" if p.get("kind") == "public_work" else p.get("phase", "Excavating")
    pf = 1.0 if phase == "Excavating" else (0.75 if phase == "Planned" else 0.30)
    eff = max(100.0, area * pf)
    t_cont = round((pump / eff) * 1000.0, 1)
    t_sump1h = round(((pump + sump) / eff) * 1000.0, 1)

    t_street = None
    pts = [(60.0, 0.0), (78.8, float(p.get("f78", 0) or 0)), (100.0, float(p.get("f100", 0) or 0)), (130.0, float(p.get("f130", 0) or 0))]
    for i in range(len(pts) - 1):
        r1, d1 = pts[i]
        r2, d2 = pts[i + 1]
        if d2 >= curb and d2 > d1:
            t_street = round(r1 if d1 >= curb else r1 + ((curb - d1) / (d2 - d1)) * (r2 - r1), 1)
            break
    t_flood = round(min(t_sump1h, t_street), 1) if t_street is not None else t_sump1h
    p["t_cont"] = t_cont
    p["t_sump1h"] = t_sump1h
    p["t_street"] = t_street
    p["t_flood"] = t_flood

    # Geotechnical basal heave / uplift baseline
    depth = float(p.get("depth_m", 0) or 0)
    gwt = float(p.get("gwt_m", 2.4) or 2.4)
    hw = max(0.0, depth - gwt)
    p["uplift_kpa"] = round(9.81 * hw, 1)
    stage_zh = p.get("stage_zh", "")
    if depth <= 3.0 or hw <= 0.5:
        fs_b = 2.40
    else:
        slab_ballast = 0.28 if ("取土口回補" in stage_zh or phase == "Post-Excavation") else 0.0
        basin_pen = 0.16 if gwt <= 1.9 else (0.09 if gwt <= 2.5 else 0.0)
        liq_pen = 0.05 if p.get("liq_en") == "High Liquefaction Zone" and depth >= 12 else 0.0
        fs_b = round(max(1.03, min(2.40, 2.04 - 0.038 * hw - basin_pen + slab_ballast - liq_pen)), 2)
    p["fs_base"] = fs_b

def fetch_bytes(url, timeout=30):
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "TaipeiExcavationWebGIS-AutoUpdater/1.0"})
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        if r.status != 200:
            raise RuntimeError(f"HTTP {r.status} for {url}")
        return r.read()

def load_cur_year_permits():
    """Fetch fast ~2.6 MB current-year building permit XML for newly added permits."""
    out = {}
    try:
        raw = fetch_bytes(URL_PERMITS_CUR_XML, timeout=30)
        root = ET.fromstring(raw)
        for elem in root.iter("Data"):
            pno = (elem.findtext("執照號碼") or "").strip()
            if not pno:
                continue
            notes = "\n".join((n.text or "").strip() for n in elem.findall(".//備註說明"))
            b_area = float(elem.findtext("建築面積") or 0)
            cost_raw = float(elem.findtext("工程金額") or 0)
            # Infer basement levels from 層棟戶數 text if present
            floors_below = 2
            floors_above = 10
            m_b = re.search(r"地下0*(\d+)層", ET.tostring(elem, encoding="unicode"))
            if m_b:
                floors_below = int(m_b.group(1))
            m_a = re.search(r"地上0*(\d+)層", ET.tostring(elem, encoding="unicode"))
            if m_a:
                floors_above = int(m_a.group(1))
            m_liq = re.search(r"本案基地屬[（(]?([高中低度及與、]+)[）)]?液化潛能區", notes)
            liq_zh = m_liq.group(1).strip() if m_liq else ""
            liq_en = "High Liquefaction Zone" if "高" in liq_zh else ("Medium Liquefaction Zone" if "中" in liq_zh else ("Low Liquefaction Zone" if "低" in liq_zh else ""))
            out[pno] = {
                "floors_above": floors_above,
                "floors_below": floors_below,
                "area_m2": round(max(150.0, b_area * 1.15), 1) if b_area > 0 else 650.0,
                "depth_m": round(max(3.0, floors_below * 3.6 + 1.5), 1),
                "arch_zh": (elem.findtext("設計人") or "").strip(),
                "struct_zh": (elem.findtext("構造種類") or "RC造").split("(")[0].strip(),
                "zoning_zh": (elem.findtext("使用分區") or "都市計畫區").strip(),
                "issue_dt": roc_to_iso(elem.findtext("發照日期") or ""),
                "cost_m": round(cost_raw / 1e6, 1),
                "liq_zh": liq_zh,
                "liq_en": liq_en,
            }
    except Exception as e:
        print(f"[WARN] Could not parse current-year permit XML (non-fatal): {e}")
    return out

# =============================================================================
# SPATIAL JOIN CONTEXT (FROM REPO'S OWN GEOJSON REFERENCE LAYERS!)
# =============================================================================
class SpatialJoiner:
    def __init__(self, data_dir):
        def load_shapes(fn):
            fc = json.loads((data_dir / fn).read_text(encoding="utf-8"))
            return [(shape(f["geometry"]), f["properties"]) for f in fc["features"]]

        self.f78 = load_shapes("flood_78_8.geojson")
        self.f100 = load_shapes("flood_100.geojson")
        self.f130 = load_shapes("flood_130.geojson")
        self.prone = load_shapes("flood_prone.geojson")
        self.catch = load_shapes("catchments.geojson")
        self.hist = load_shapes("historical_floods.geojson")
        pumps_fc = json.loads((data_dir / "pumping_stations.geojson").read_text(encoding="utf-8"))
        self.pumps = [(f["geometry"]["coordinates"][1], f["geometry"]["coordinates"][0], f["properties"]) for f in pumps_fc["features"]]

    def enrich_new_site(self, lat, lon, poly_geom, dist_en):
        pt = Point(lon, lat)
        poly = shape(poly_geom)

        def max_depth(layers):
            mx = 0
            for g, props in layers:
                if g.intersects(poly):
                    mx = max(mx, int(props.get("depth_cm", 0) or 0))
            return mx

        f78 = max_depth(self.f78)
        f100 = max_depth(self.f100)
        f130 = max_depth(self.f130)
        is_prone = any(g.intersects(poly) for g, _ in self.prone)

        catch_zh, catch_en = "山坡地／非主要抽水集水區", "Hillside / Non-Pumped Gravity Basin"
        for g, props in self.catch:
            if g.contains(pt) or g.intersects(poly):
                catch_zh = props.get("name") or props.get("region") or catch_zh
                catch_en = props.get("name_en") or props.get("region_en") or catch_en
                break

        # 300 m historical flood count (~0.0028 deg buffer)
        buf = pt.buffer(0.0028)
        h_cnt, h_max = 0, 0
        for g, props in self.hist:
            if g.intersects(buf):
                h_cnt += 1
                h_max = max(h_max, int(props.get("depth_cm", 0) or 0))

        # Nearest pumping station
        best_d, best_p = 1e9, None
        for plat, plon, props in self.pumps:
            dm = haversine_m(lat, lon, plat, plon)
            if dm < best_d:
                best_d, best_p = dm, (plat, plon, props)

        p_lat, p_lon, p_props = best_p
        river_zh = p_props.get("river", "基隆河")
        river_en = p_props.get("river_en") or RIVER_EN.get(river_zh, "Taipei River")
        gwt = 1.8 if (is_prone or f78 > 0 or best_d < 900) else (2.4 if (f130 > 0 or best_d < 1800 or dist_en in ("Zhongshan", "Songshan", "Datong", "Wanhua", "Zhongzheng", "Daan", "Xinyi")) else 3.6)
        soil_en = "Taipei Basin Lowland Alluvium (High GWT)" if gwt <= 1.9 else ("Songshan Formation Silty Clay / Interbedded Sand" if gwt <= 2.5 else "Basin Margin Terrace / Colluvial Gravel")
        soil_zh = "臺北盆地低窪沖積層（高地下水位）" if gwt <= 1.9 else ("臺北松山層粉質黏土夾粉砂層" if gwt <= 2.5 else "盆地邊緣台地／礫石層")

        return {
            "f78": f78, "f100": f100, "f130": f130, "prone": is_prone,
            "catchment": catch_zh, "catchment_en": catch_en,
            "pump_stn": p_props.get("name", ""), "pump_stn_en": p_props.get("name_en", ""),
            "river": river_zh, "river_en": river_en,
            "pump_dist": int(round(best_d)), "p_lat": round(p_lat, 5), "p_lon": round(p_lon, 5),
            "h_cnt": h_cnt, "h_max": h_max, "gwt_m": gwt,
            "soil_en": soil_en, "soil_zh": soil_zh,
        }

# =============================================================================
# MAIN AUTO-UPDATE PIPELINE
# =============================================================================
def resolve_data_dir():
    repo_root = pathlib.Path(__file__).resolve().parent.parent
    if (repo_root / "data" / "building_sites.geojson").exists():
        return repo_root / "data"
    if (repo_root / "building_sites.geojson").exists():
        return repo_root
    raise FileNotFoundError("Could not locate building_sites.geojson in ./data/ or repo root.")

def main():
    data_dir = resolve_data_dir()
    print(f"[AUTO-UPDATE] Target data directory: {data_dir}")

    # 1. Download live official Taipei CSVs
    print("[AUTO-UPDATE] Fetching live Taipei Active New Building Sites CSV from data.taipei...")
    b_csv_text = fetch_bytes(URL_ACTIVE_BLDG_CSV).decode("utf-8-sig", errors="replace")
    b_rows = list(csv.DictReader(io.StringIO(b_csv_text)))
    print(f"  -> Fetched {len(b_rows)} raw building rows")
    if len(b_rows) < 400:
        print("[ABORT] Too few rows returned by data.taipei — keeping existing data intact.")
        sys.exit(0)

    print("[AUTO-UPDATE] Fetching live Taipei Public Works CSV from data.taipei...")
    pw_csv_text = fetch_bytes(URL_PUBLIC_WORKS_CSV).decode("utf-8-sig", errors="replace")
    pw_rows = list(csv.DictReader(io.StringIO(pw_csv_text)))
    print(f"  -> Fetched {len(pw_rows)} raw public works rows")

    # 2. Load existing enriched datasets (preserves 1,077 real official parcel polygons + firm metadata!)
    b_path = data_dir / "building_sites.geojson"
    pw_path = data_dir / "public_works.geojson"
    d_path = data_dir / "districts.geojson"

    existing_b = json.loads(b_path.read_text(encoding="utf-8"))
    existing_by_permit = {f["properties"]["permit_no"]: f for f in existing_b["features"]}

    existing_pw = json.loads(pw_path.read_text(encoding="utf-8"))
    existing_pw_by_name = {f["properties"]["name"]: f for f in existing_pw["features"]}

    joiner = None
    cur_permits = None

    # 3. Incremental Sync for Active Building Sites
    updated_features = []
    seen_permits = set()
    n_stage_changed = 0
    n_added = 0

    for row in b_rows:
        pno = (row.get("建照號碼") or "").strip()
        if not pno or pno in seen_permits:
            continue
        seen_permits.add(pno)
        stage_zh, phase = parse_stage_raw(row.get("最新施工進度", ""))

        if pno in existing_by_permit:
            feat = existing_by_permit[pno]
            p = feat["properties"]
            if p.get("stage_zh") != stage_zh or p.get("phase") != phase:
                p["stage_zh"] = stage_zh
                p["stage_en"] = translate_stage_en(stage_zh)
                p["phase"] = phase
                recalc_thresholds_and_geotech(p)
                n_stage_changed += 1
            updated_features.append(feat)
        else:
            # Brand-new active construction site published by Taipei BCMO!
            try:
                tx = float(row.get("X座標（TWD97二度分帶X）") or 0)
                ty = float(row.get("Y座標（TWD97二度分帶Y）") or 0)
            except ValueError:
                continue
            if tx < 280000 or ty < 2750000:
                continue
            lat, lon = twd97_to_wgs84(tx, ty)
            if not (24.94 <= lat <= 25.23 and 121.42 <= lon <= 121.69):
                continue

            if joiner is None:
                joiner = SpatialJoiner(data_dir)
            if cur_permits is None:
                cur_permits = load_cur_year_permits()

            dist_zh = (row.get("行政區") or "").strip()
            dist_en = DIST_ZH_TO_EN.get(dist_zh, "Taipei")
            addr_zh = (row.get("建築地址") or "").strip()
            pm = cur_permits.get(pno, {})
            fb = pm.get("floors_below", 2)
            fa = pm.get("floors_above", 10)
            area_m2 = pm.get("area_m2", 650.0)
            depth_m = pm.get("depth_m", 9.0)
            geom = make_metric_box_poly(lat, lon, area_m2)
            sp = joiner.enrich_new_site(lat, lon, geom, dist_en)

            pump_m3h = 180 if area_m2 >= 3000 else (120 if area_m2 >= 1200 else 80)
            sump_m3 = 350 if area_m2 >= 3000 else (200 if area_m2 >= 1200 else 100)
            curb_cm = 35 if fb >= 4 else 25

            props = {
                "id": f"B-NEW-{n_added + 1:04d}",
                "kind": "building",
                "gsrc": "auto_sync_box",
                "permit_no": pno,
                "permit_en": translate_permit_en(pno),
                "district_zh": dist_zh,
                "district_en": dist_en,
                "address": addr_zh,
                "address_en": translate_addr_en(addr_zh, dist_en),
                "phase": phase,
                "stage_zh": stage_zh,
                "stage_en": translate_stage_en(stage_zh),
                "floors_above": fa,
                "floors_below": fb,
                "area_m2": area_m2,
                "depth_m": depth_m,
                "curb_cm": curb_cm,
                "pump_m3h": pump_m3h,
                "sump_m3": sump_m3,
                "c": [round(lat, 5), round(lon, 5)],
                "project_en": f"{dist_en} New Building Construction ({fa}F/B{fb})",
                "project_zh": f"{dist_zh}新建建築工程（地上{fa}層／地下{fb}層）",
                "arch_zh": pm.get("arch_zh", ""),
                "arch_en": romanize_fallback(pm.get("arch_zh", "")) or "Per Official Permit Filing",
                "sfirm_zh": "", "sfirm_en": "Per Official Permit Filing",
                "gfirm_zh": "", "gfirm_en": "Per Official Permit Filing",
                "struct_zh": pm.get("struct_zh", "RC造"),
                "struct_en": "RC / Steel" if "鋼" in pm.get("struct_zh", "") else "Reinforced Concrete (RC)",
                "zoning_zh": pm.get("zoning_zh", "都市計畫區"),
                "zoning_en": "Taipei Urban Zone",
                "liq_zh": pm.get("liq_zh", ""), "liq_en": pm.get("liq_en", ""),
                "fnd_zh": "", "fnd_en": "", "ret_zh": "", "ret_en": "",
                "issue_dt": pm.get("issue_dt", ""), "dur_mo": 0,
                "cost_m": pm.get("cost_m", 0.0),
                **sp,
            }
            recalc_thresholds_and_geotech(props)
            updated_features.append({"type": "Feature", "geometry": geom, "properties": props})
            n_added += 1

    n_removed = len(existing_by_permit) - (len(updated_features) - n_added)
    print(f"[BUILDINGS SYNC] Total={len(updated_features)} | Added={n_added} | Removed(Finished)={n_removed} | StageChanged={n_stage_changed}")

    # 4. Incremental Sync for Public Works (if >= 40 valid rows)
    updated_pw = existing_pw["features"]
    if len(pw_rows) >= 40:
        new_pw_list = []
        for idx, row in enumerate(pw_rows):
            nm = (row.get("工程名稱") or "").strip()
            if not nm:
                continue
            s_dt = roc_to_iso(row.get("開工日期", ""))
            e_dt = roc_to_iso(row.get("預定完成日期", ""))
            try:
                cost_m = round(float(str(row.get("決標金額-千元", "0")).replace(",", "").strip() or 0) / 1000.0, 1)
            except ValueError:
                cost_m = 0.0
            if nm in existing_pw_by_name:
                feat = existing_pw_by_name[nm]
                feat["properties"]["start_dt"] = s_dt
                feat["properties"]["end_dt"] = e_dt
                if cost_m > 0:
                    feat["properties"]["cost_m"] = cost_m
                new_pw_list.append(feat)
            else:
                try:
                    lon = float(row.get("工程位置-經度") or 0)
                    lat = float(row.get("工程位置-緯度") or 0)
                except ValueError:
                    continue
                if not (24.94 <= lat <= 25.23 and 121.42 <= lon <= 121.69):
                    continue
                if joiner is None:
                    joiner = SpatialJoiner(data_dir)
                agency_raw = (row.get("執行機關") or "").replace("臺北市政府", "").strip()
                geom = make_metric_box_poly(lat, lon, 1200.0)
                sp = joiner.enrich_new_site(lat, lon, geom, "Taipei")
                props = {
                    "id": f"PW-NEW-{idx+1:03d}", "kind": "public_work",
                    "name": nm, "name_en": romanize_fallback(nm),
                    "agency": agency_raw, "agency_en": AGENCY_EN.get(agency_raw, "Taipei Public Works Dept."),
                    "district_zh": "臺北市", "district_en": "Taipei",
                    "phase": "Excavating", "area_m2": 1200.0, "depth_m": 4.5,
                    "curb_cm": 25, "pump_m3h": 90, "sump_m3": 120,
                    "cost_m": cost_m, "start_dt": s_dt, "end_dt": e_dt,
                    "c": [round(lat, 5), round(lon, 5)],
                    **sp,
                }
                recalc_thresholds_and_geotech(props)
                new_pw_list.append({"type": "Feature", "geometry": geom, "properties": props})
        if len(new_pw_list) >= 40:
            updated_pw = new_pw_list
            print(f"[PUBLIC WORKS SYNC] Total={len(updated_pw)}")

    # 5. Recalculate 12-district summary counts in districts.geojson
    dists_fc = json.loads(d_path.read_text(encoding="utf-8"))
    for df in dists_fc["features"]:
        dp = df["properties"]
        dzh = dp["name_zh"]
        dsites = [f["properties"] for f in updated_features if f["properties"].get("district_zh") == dzh]
        tot = len(dsites)
        exc = sum(1 for s in dsites if s["phase"] == "Excavating")
        pln = sum(1 for s in dsites if s["phase"] == "Planned")
        pst = sum(1 for s in dsites if s["phase"] == "Post-Excavation")
        b3p = sum(1 for s in dsites if (s.get("floors_below") or 0) >= 3)
        f130_cnt = sum(1 for s in dsites if (s.get("f130") or 0) > 0 or s.get("prone"))
        dp["total_sites"] = tot
        dp["excavating"] = exc
        dp["planned"] = pln
        dp["post_excav"] = pst
        dp["deep_b3_plus"] = b3p
        dp["flood130_pct"] = round((f130_cnt / tot * 100.0), 1) if tot > 0 else 0.0

    # 6. Write updated GeoJSONs, last_sync.json, and offline bundle.js
    b_out = {"type": "FeatureCollection", "features": updated_features}
    pw_out = {"type": "FeatureCollection", "features": updated_pw}
    b_path.write_text(json.dumps(b_out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    pw_path.write_text(json.dumps(pw_out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    d_path.write_text(json.dumps(dists_fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_tw = now_utc + datetime.timedelta(hours=8)
    sync_meta = {
        "updated_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "updated_date_tw": now_tw.strftime("%Y-%m-%d"),
        "buildings_total": len(updated_features),
        "excavating": sum(1 for f in updated_features if f["properties"]["phase"] == "Excavating"),
        "planned": sum(1 for f in updated_features if f["properties"]["phase"] == "Planned"),
        "post_excav": sum(1 for f in updated_features if f["properties"]["phase"] == "Post-Excavation"),
        "public_works": len(updated_pw),
        "added": n_added,
        "removed_finished": n_removed,
        "stage_changed": n_stage_changed,
    }
    (data_dir / "last_sync.json").write_text(json.dumps(sync_meta, indent=2), encoding="utf-8")

    bundle_map = {
        "buildings": "building_sites.geojson", "publicWorks": "public_works.geojson",
        "districts": "districts.geojson", "mask": "taipei_mask.geojson",
        "pumps": "pumping_stations.geojson", "catchments": "catchments.geojson",
        "floodProne": "flood_prone.geojson", "historical": "historical_floods.geojson",
        "flood78": "flood_78_8.geojson", "flood100": "flood_100.geojson",
        "flood130": "flood_130.geojson", "boundary": "taipei_boundary.geojson",
    }
    bundle_obj = {k: json.loads((data_dir / fn).read_text(encoding="utf-8")) for k, fn in bundle_map.items()}
    bundle_obj["syncMeta"] = sync_meta
    (data_dir / "bundle.js").write_text(
        "window.TAIPEI_EXCAV_DATA=" + json.dumps(bundle_obj, ensure_ascii=False, separators=(",", ":")) + ";",
        encoding="utf-8",
    )
    print("[AUTO-UPDATE] Completed cleanly! Summary:", json.dumps(sync_meta))

if __name__ == "__main__":
    main()
