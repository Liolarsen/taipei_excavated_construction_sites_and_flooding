# Taipei Active Excavation Flood & Groundwater Uplift Monitor (Web GIS)
# 臺北市開挖工地防洪與地下水上浮監測 Web GIS

An original, **100% real-data Civil Engineering Web GIS** monitoring Taipei City's active earthwork & deep excavation sites (`255` active excavating/foundation pits by default, plus optional manual toggles for `423` planned sites, `485` earthwork-completed superstructures, and `115` municipal public works), combining **QGIS / GDAL (`EPSG:3826`)** flood analysis with **live Open-Meteo weather & 7-day forecasts**, **RainViewer rain radar**, and **real-time Taipei Basin groundwater uplift / basal heaving alerts (`FS < 1.20`)**.

---

## Core Features / 核心功能

1. **Bright White Mode (Default) + Dark Mode Toggle (`Light / Dark`):** Professional light/white engineering UI by default with instant switching to dark mode (automatically updating UI surfaces, charts, district labels, Taipei outer focus mask, and basemap).
2. **Active Excavations Only by Default (`255` Pits) + Optional Manual Toggles:** Hides planned pre-excavation lots (`423`), earthwork-finished superstructures (`485`), and municipal public works (`115`) by default so engineers focus on active open excavations — while keeping all three available via one-click manual checkboxes.
3. **Real-Time Flood & Groundwater Hydraulic Uplift / Heaving Auto-Alerts (`⚠`):** Automatically computes live Taipei Basin groundwater table (`GWT_live`, adjusted by real-time Open-Meteo rainfall), pit base hydrostatic uplift pressure (`kPa`), and basal heave/uplift Factor of Safety (`FS_live` vs. Taiwan Foundation Code minimum `1.20`), automatically displaying a floating alert banner and clickable `⚠` map warning markers on the default view.
4. **100% Full English Mode & Traditional Chinese Mode (`EN / 繁中`):** Every site address, building permit number, construction stage, Taipei soil formation, drainage catchment, pumping station, river, public works title, historical flood record, and Google Street Map basemap is 100% English in `EN` mode (zero untranslated Chinese strings) and switches cleanly to Traditional Chinese in `繁中` mode.
5. **Taipei-Only Focus, Real Parcel Polygons & 7-Day Forecast Thresholds:** Locked Taipei bounds + outside focus mask, crisp Taipei & 12 district boundaries, `1,077` exact official cadastral/building permit parcel polygons, live current weather + rain radar, per-site 7-day rain probability chart, rainfall threshold IDF table (`mm/h` × duration), and 7-day flood possibility (`%`) with exact timing ("WHEN").

---

## How to Open Locally & Update GitHub Pages

- **Local Preview:** Double-click `index.html` directly (works offline via `data/bundle.js` for vector layers; live weather requires internet), or run `python -m http.server 8000` and open `http://localhost:8000`.
- **Update GitHub Pages (`Liolarsen/taipei_excavated_construction_sites_and_flooding`):**
  Upload `index.html`, `README.md`, and all updated files from `data/` (`building_sites.geojson`, `public_works.geojson`, `pumping_stations.geojson`, `catchments.geojson`, `flood_prone.geojson`, `historical_floods.geojson`, `districts.geojson`, `taipei_mask.geojson`, `bundle.js`). Both `data/<file>` and flat root layouts are supported automatically.
