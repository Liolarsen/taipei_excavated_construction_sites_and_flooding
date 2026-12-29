# Taipei Construction & Excavation Flood / Water-Storage Web GIS
# 臺北市施工工地與深開挖防洪蓄水 Web GIS

An original **Civil Engineering Web GIS** built from hands-on **QGIS spatial analysis** (`sites_master.gpkg` & `sites_history_300m.gpkg`) and official **Taipei City Hydraulic Engineering Office (`工務局水利處`)** open datasets.

---

## Core Engineering Purpose / 系統目標

When a construction site is **planned, actively excavating, or already excavated into an open pit**, heavy rain creates two simultaneous hazards:
1. **Direct rainfall stored inside the open pit** (`V_rain = A_pit × I × t`), filling sumps and submerging foundation work.
2. **External street floodwater overtopping the site gate barrier (`curb_cm`)** and pouring into the pit.

This Web GIS lets engineers:
- Inspect all **7 QGIS-analyzed Taipei construction sites** (with 300 m flood-influence buffers, drainage catchments, nearest pumping stations, and real historical flood records).
- Click **`+ Click Map: New Site`** to drop and analyze **any location in Taipei City** live against official `78.8 / 100 / 130 mm/h` flood simulations, 80 drainage catchments, 88 pumping stations, and 739 historical flood events.
- Adjust **Rainfall Intensity (`20–150 mm/h`)**, **Storm Duration (`1–12 hr`)**, **Construction Phase (`Planned / Excavating / Excavated`)**, **Site Barrier Height (`cm`)**, **Dewatering Pumps (`m³/h`)**, **Sump Capacity (`m³`)**, **Pit Depth (`m`)**, and **Pit Area (`m²`)** while watching the **Live Excavation Pit Cross-Section Diagram** update in real time.
- Click **`Auto-Size Safe Barrier & Pumps`** to calculate recommended barrier height (`street flood + 30 cm freeboard`) and extra 6-inch submersible pumps needed to drain the pit within 4 hours.
- Compare all 7 sites via **3 live Chart.js charts** and export a **CSV Engineering Report**.

---

## Folder Structure (`website/` — 1.32 MB Total)

```text
website/
├─ index.html                       # Self-contained bilingual Web GIS (EN / 繁中)
├─ README.md                        # Documentation & deployment steps
└─ data/
   ├─ construction_sites.geojson    # Your 7 QGIS-analyzed sites (from sites_master.gpkg)
   ├─ sites_buffer_300m.geojson     # Your 300m flood-influence buffers (from sites_history_300m.gpkg)
   ├─ pumping_stations.geojson      # 88 Taipei City pumping stations (TWD97 -> WGS84)
   ├─ catchments.geojson            # 80 Taipei stormwater drainage catchments
   ├─ flood_prone.geojson           # 9 chronic flood-prone zones (易積水地區)
   ├─ historical_floods.geojson     # 739 real historical flood events (2000–2025)
   ├─ flood_78_8.geojson            # Official 78.8 mm/h flood simulation (simplified)
   ├─ flood_100.geojson             # Official 100 mm/h flood simulation (simplified)
   ├─ flood_130.geojson             # Official 130 mm/h flood simulation (simplified)
   ├─ taipei_boundary.geojson       # Official 2025 MOI Taipei City boundary
   └─ bundle.js                     # Offline fallback so index.html works even if double-clicked!
```

---

## How to Open & Preview Locally

1. **Recommended Local Server (`localhost`):**
   ```powershell
   cd "C:\Users\Public\Civil Eingineering\Third Year\G.I.S\Web GIS\Taipei Excavation Flood\website"
   python -m http.server 8000
   ```
   Open: `http://localhost:8000`
2. **Offline Double-Click Supported Too:** Thanks to `data/bundle.js`, double-clicking `index.html` directly from Windows Explorer also works without CORS errors!

---

## How to Publish Free on GitHub Pages

1. Go to GitHub → **`+` → New repository** (e.g., `taipei-excavation-flood-gis`), set to **Public**, leave **Add a README** OFF → **Create repository**.
2. Click **uploading an existing file**.
3. Open your `website\` folder, select **`index.html`, `README.md`, and the `data\` folder** *(do NOT drag the outer `website` folder itself!)*, and drag them into GitHub.
4. Confirm uploaded paths start with `index.html` and `data/...`, then click **Commit changes**.
5. Go to **Settings → Pages** → **Source:** `Deploy from a branch` → **Branch:** `main` / `/(root)` → **Save**.
6. Wait ~45 seconds until **Actions** turns green ✔, then open:
   `https://<your-username>.github.io/taipei-excavation-flood-gis/`
