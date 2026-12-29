# Taipei Active Excavation Flood & Groundwater Uplift Monitor (Web GIS)
# 臺北市開挖工地防洪與地下水上浮監測 Web GIS

An original, **100% real-data Civil Engineering Web GIS** monitoring Taipei City's active earthwork & deep excavation sites (`255` active excavating/foundation pits by default, plus optional manual toggles for `423` planned sites, `485` earthwork-completed superstructures, and `115` municipal public works), combining **QGIS / GDAL (`EPSG:3826`)** spatial flood analysis with **live Open-Meteo weather & 7-day forecasts**, **RainViewer live radar**, **real-time Taipei Basin groundwater uplift / basal heaving alerts (`FS < 1.20`)**, **official project & engineering firm records**, **verified copyright attribution**, and an interactive **first-time user quick-start guide**.

---

## Core Features / 核心功能

1. **First-Time Welcome & Quick-Start Guide (`? Guide`):** Automatically opens on first visit to explain the system's civil engineering purpose and 4-step usage workflow (with `"Don't show again"` option and `? Guide` button to reopen anytime).
2. **Bright White Mode (Default) + Dark Mode Toggle (`Light / Dark`):** Professional light/white engineering UI by default with instant Dark Mode switching across all cards, charts, district labels, Taipei outer mask, and basemaps.
3. **Active Excavations Only by Default (`255` Pits) + Optional Manual Layers:** Hides planned lots (`423`), earthwork-completed superstructures (`485`), and public works (`115`) by default so engineers focus on active open excavations — all toggleable manually anytime.
4. **Real-Time Flood & Groundwater Heaving Alerts (`⚠`) with 1-Click ON/OFF Toggle:** Automatically flags active deep pits under surface flood risk or basal heaving / hydrostatic uplift risk (`FS < 1.20`), with a **`Hide ⚠ / Show ⚠`** button in the alert bar (synced with the sidebar and Map Layers panel) to remove or restore warning signs anytime.
5. **Official Project Name, Engineering Companies & Live Verification:** Displays every permit's official **Project / Development Classification**, **Architect Firm (`100%`)**, **Structural Engineering Consultant (`93.3%`)**, **Geotechnical Investigation Firm (`96.2%`)**, **Structure / Foundation / Retaining Wall System**, **Official Soil Liquefaction Zone (`70.2%`)**, **Zoning**, **Issue Date**, **Duration**, and **Construction Budget**, plus a direct link to verify private developer & general contractor (`承造人`) filings on **Taipei BCMO (`cmo.gov.taipei`)**.
6. **100% Full English (`EN`) & Traditional Chinese (`繁中`) + Verified Copyright Sources:** Zero untranslated Chinese text in `EN` mode, plus a dedicated **`QGIS & Sources`** tab and persistent copyright footer with **10 live-verified official government & API verification links**.

---

## How to Open Locally & Update GitHub Pages

- **Local Preview:** Double-click `index.html` directly (works offline via `data/bundle.js` for vector layers; live weather requires internet), or run `python -m http.server 8000` and visit `http://localhost:8000`.
- **Update GitHub Pages (`Liolarsen/taipei_excavated_construction_sites_and_flooding`):**
  Upload `index.html`, `README.md`, and the updated files from `data/` (`building_sites.geojson`, `public_works.geojson`, `pumping_stations.geojson`, `catchments.geojson`, `flood_prone.geojson`, `historical_floods.geojson`, `taipei_mask.geojson`, `bundle.js`).
