# Taipei Active Construction Site Flood & Live Weather Monitor (Web GIS)
# 臺北市建築工地即時氣象與淹水風險監測 Web GIS

An original, **100% real-data Civil Engineering Web GIS** monitoring **all 1,278 official active construction sites in Taipei City** (`1,163` active new building permit polygon footprints + `115` municipal public works polygons), integrating **real-time Taipei weather & rain radar**, **per-site 7-day rainfall forecasts**, **engineering rainfall-flood threshold analysis (intensity × duration)**, and **QGIS / GDAL (`EPSG:3826`)** spatial flood analysis from the **Taipei City Hydraulic Engineering Office (`工務局水利處`)**.

---

## Core Capabilities / 核心功能

1. **Taipei-Only Focused Map & Boundary View:** Locked viewport bounds (`maxBounds`) with a dimmed outer mask (`taipei_mask.geojson`), crisp **Taipei City outer boundary** and **12 district boundaries** clearly visible when zoomed out.
2. **Real Construction Site Polygon Footprints (Not Dots):** `1,077 / 1,163` (`92.6%`) exact official cadastral/building-permit parcel polygons from `臺北市建築執照套繪圖` + `86` metric permit lot-area footprints + `115` municipal public works footprints — tap any polygon to inspect its full engineering profile.
3. **Default = Live Outside Reality:** Opens directly in **Live Weather (Now)** mode rather than an artificial disaster scenario, displaying current Taipei weather conditions, temperature, humidity, live rainfall (`mm/h`), daily accumulation, and an optional **live RainViewer precipitation radar** overlay.
4. **7-Day Per-Site Weather Forecast & Rain Probability:** Tapping any site loads its location-specific **Open-Meteo 7-day forecast** (daily rain probability `%`, daily total `mm`, peak hourly intensity `mm/h`, and dual-axis hourly/daily chart).
5. **Engineering Rainfall Flood Thresholds (Intensity × Duration):** Computes site-specific **Pump Capacity Limit (`mm/h`)**, **1-Hour Sump Overflow Threshold (`mm/h`)**, **Street Overtopping Threshold (`mm/h`)**, and a full **Intensity–Duration–Flooding (IDF) threshold table** (`15 / 40 / 78.8 / 100 / 130 mm/h`) based on each permit's actual basement footprint area, excavation depth (`B1–B8`, up to `31.2 m`), dewatering pumps, sump storage, and barrier height.
6. **7-Day Flood Possibility (`%`) & Exact Risk Window ("WHEN"):** Evaluates all 168 forecast hours against the site's physical flooding threshold to report the exact flood probability and highest-risk time window over the coming week.
7. **QGIS Spatial Context & Optional Stress Tests:** Preserves all **QGIS (`EPSG:3826`)** spatial joins (drainage catchment, `78.8 / 100 / 130 mm/h` flood depth, `300 m` historical flood count, nearest pumping station distance & link) plus an optional mode switcher for `78.8 / 100 / 130 mm/h` extreme storm stress testing.

---

## Authoritative Official Data Sources (Verified Live 2026)

1. **Taipei Building Construction Management Office (`都發局建管處`):**
   - **1,163 Active New Building Sites** (`臺北市新建工程`, updated `2026-12-07`) — TWD97 X/Y, permit number (`建照號碼`), street address, and active construction stage.
   - **100.0% Permit Spec Join (`1,163 / 1,163`)** against `臺北市115年度` + `歷年建造執照摘要` (updated `2026-12-15`) — official basement levels (`B1–B8`), basement footprint area (`m²`), cumulative excavation depth (`m`), structure, and budget.
   - **Official Building Permit Polygon Footprints** (`臺北市建築執照套繪圖`, updated `2026-10-05`) — real parcel/building footprints matched to `1,077` permits.
2. **Taipei Public Works Department (`工務局工程範圍圖`, updated `2026-11-06`):**
   - **115 Active Municipal Public Works Sites** (roads, bridges, schools, parks, markets).
3. **Taipei Hydraulic Engineering Office (`工務局水利處`, updated `2026-09`):**
   - Official `78.8 / 100 / 130 mm/h` flood simulations (`39,011` polygons), `739` historical flood events (`2000–2025`), `9` chronic flood-prone zones (`易積水地區`), `80` stormwater catchments (`主集水區`), and `88` pumping stations (`抽水站`).
4. **MOI National Land Surveying & Mapping Center (`2025`):**
   - Official Taipei City & 12 District Boundaries (`COUNTY_MOI_1140318` / `TOWN_MOI_1140318`, zero TWD67 datum shift).
5. **Real-Time Weather & Rain Radar (Live CORS APIs):**
   - **Open-Meteo Weather & Forecast API** (`Asia/Taipei`, live current conditions + 7-day daily/hourly forecast) and **RainViewer Live Precipitation Radar**.

---

## How to Open Locally & Update GitHub Pages

- **Local Preview:** Double-click `index.html` directly (works offline via `data/bundle.js` for vector layers; live weather requires internet), or run:
  ```powershell
  python -m http.server 8000
  ```
  and visit `http://localhost:8000`.
- **Upload / Update on GitHub Pages (`Liolarsen/taipei_excavated_construction_sites_and_flooding`):**
  - Upload `index.html`, `README.md`, and all files inside `data/` (especially the updated `building_sites.geojson`, `public_works.geojson`, `districts.geojson`, `taipei_mask.geojson`, and `bundle.js`). Both `data/<file>` and flat root `<file>` layouts are automatically supported by `index.html`.
  - Wait ~45 seconds for GitHub Pages Actions to turn green ✔, then hard-refresh (`Ctrl + F5`).
