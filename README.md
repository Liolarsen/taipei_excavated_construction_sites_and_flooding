# Taipei Seismic Hazard & Emergency Shelter Accessibility Web GIS
# 臺北市地震避難與防救災可及性 Web GIS

An original, static **Civil Engineering Web GIS** application built from official Taiwan open geospatial data and QGIS/GDAL processing (`TWD97 EPSG:3826 → WGS84 EPSG:4326`), designed for free zero-backend deployment on **GitHub Pages**.

---

## Key Features / 系統特色

- **Live Click-to-Analyze Seismic Assessment (`點位地震風險與避難分析`)**
  - Click anywhere in Taipei (or jump to NTUT Civil Engineering Dept., Taipei Main Station, Taipei 101, Datong High-Liquefaction Zone, or Beitou Shanchiao Fault Zone).
  - Exact client-side **point-in-polygon** Soil Liquefaction lookup against the official MOEA GSMMA map (`High / Medium / Low / Bedrock`).
  - Exact geodesic **distance to the Category-II Shanchiao Active Fault (`山腳斷層`)**.
  - Interactive **Earthquake Scenario Simulator** (`Shanchiao Fault M6.9`, `Taipei Basin M6.5`, `East Offshore M7.2`) estimating local Peak Ground Acceleration (`PGA gal`) and **Taiwan CWA Seismic Intensity (`震度 3級–6強`)** with soil amplification.
  - Automatic **Dip-Slope landslide proximity alert** (`順向坡地質敏感區`) and **Safe-Ground Shelter Advisory** when the nearest shelter sits inside a High Liquefaction zone.
- **Walking-Time Evacuation Service Zones (`步行可及性服務圈`)**
  - Concentric `5 / 10 / 15 min` (or `20 min`) rings adjusted for **Adult (`4.8 km/h`)** vs **Elderly / Assisted (`2.8 km/h`)** mobility using an urban street detour factor (`1.30×`).
  - Ranks **Top 5 Nearest Shelters** across **272 verified Taipei evacuation sites** (including **12 official Disaster Prevention Parks**), plus nearest **Emergency Responsibility Hospital** and **TCFD Fire Station**.
- **District Analytics & Interactive Charts (`行政區空間統計與圖表`)**
  - Switchable thematic choropleth across 12 Taipei districts (Evacuation Readiness Index, High Liquefaction %, Hazard Exposure, Shelter Capacity Coverage %, Population Density).
  - 3 interactive Chart.js visualizations + **CSV Engineering Report Export**.
- **Bilingual UI & Official Taiwan Basemaps (`中英雙語切換與國土測繪底圖`)**
  - Instant **English / 繁體中文** toggle updating all menus, charts, popups, legends, and map labels.
  - 4 basemaps: **Esri Dark Gray**, **Taiwan NLSC Electronic Map (`通用電子地圖`)**, **Taiwan NLSC Orthophoto (`正射影像`)**, and **Taiwan NLSC Grayscale**.

---

## Folder Structure / 檔案結構 (Total ~400 KB)

```text
taipei-seismic-webgis/
├─ index.html                       # Self-contained Web GIS app (Leaflet + Chart.js)
├─ README.md                        # Documentation
└─ data/                            # Validated WGS84 (EPSG:4326) GeoJSON layers (352 KB total)
   ├─ districts.geojson             # 12 Taipei districts + 2025 pop + spatial join metrics
   ├─ shelters.geojson              # 272 shelters (12 official Disaster Parks + 260 MOI sites)
   ├─ emergency_facilities.geojson  # 21 Emergency Responsibility Hospitals + 38 TCFD Fire Stations
   ├─ liquefaction.geojson          # Polygonized MOEA GSMMA Soil Liquefaction Potential zones
   ├─ active_faults.geojson         # Shanchiao Active Fault + 1:50,000 Taipei Basin Faults
   ├─ dip_slopes.geojson            # 124 MOEA GSMMA Dip-Slope hazard polygons in Taipei
   └─ ntut_campus.geojson           # NTUT Campus buildings (digitized from GIS Homework 2)
```

---

## Local Preview / 本機預覽測試

> **Important:** Do **not** double-click `index.html` (`file://`), because browsers block `fetch()` requests to `data/*.geojson`.

Run a local HTTP server inside the `taipei-seismic-webgis` folder:

```powershell
cd "C:\Users\Public\Civil Eingineering\Third Year\G.I.S\Web GIS\taipei-seismic-webgis"
python -m http.server 8000
```

Then open: `http://localhost:8000`

---

## Deploy Free on GitHub Pages / GitHub Pages 免費上線步驟

1. Sign in to GitHub → click **`+` → New repository** (e.g., `taipei-seismic-webgis`), set visibility to **Public**, leave **Add a README** OFF, and click **Create repository**.
2. Click **uploading an existing file** on the empty repo page.
3. Open your local `taipei-seismic-webgis/` folder, select **the contents inside** (`index.html`, `README.md`, and the `data/` folder — **do not drag the outer folder itself!**), and drag them into the GitHub upload box.
4. Confirm uploaded paths start with `index.html` and `data/...`, then click **Commit changes**.
5. Go to **Settings → Pages**:
   - **Source:** `Deploy from a branch`
   - **Branch:** `main` and folder `/(root)` → click **Save**.
6. Wait ~40–60 seconds until the **Actions** tab shows a green checkmark ✔, then visit:
   `https://<your-github-username>.github.io/taipei-seismic-webgis/`

---

## Data Sources / 資料來源

- **MOI National Fire Agency (Open Data #73242):** Official Evacuation Shelter Locations & Capacities
- **Taipei Parks & Street Lights Office:** 12 District Disaster Prevention Parks
- **MOEA GSMMA (Geology Cloud):** Soil Liquefaction Potential Map, Category-II Shanchiao Active Fault, 1:50K Faults & Dip-Slope Hazard Map
- **Taipei Dept. of Health & OpenStreetMap:** 21 Emergency Responsibility Hospitals & 38 Taipei City Fire Dept. Stations
- **NTUT Civil Engineering GIS Course Datasets:** Taipei Districts (`Taipei.shp`), NTUT Campus (`NTUT.shp`), 2025/114年 MOI District Population (`opendata114N010.csv`)
