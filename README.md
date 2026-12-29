# Taipei Citywide Construction & Excavation Flood Web GIS
# 臺北市建築工地與深開挖防洪蓄水 Web GIS

An original, **100% real-data Civil Engineering Web GIS** covering **all 1,278 official active construction sites in Taipei City** (`1,163` active new building permits + `115` municipal public works projects), spatially analyzed in **QGIS / GDAL (`EPSG:3826`)** against official **Taipei City Hydraulic Engineering Office (`工務局水利處`)** flood simulations, historical flood records, stormwater catchments, and pumping stations.

---

## Authoritative Official Data Sources (Verified Live 2026)

1. **Taipei Building Construction Management Office (`都發局建管處`, updated `2026-12-07`):**
   - **1,163 Active New Building Construction Sites** (`臺北市新建工程`) with exact TWD97 X/Y coordinates, building permit number (`建照號碼`), street address, and live official construction stage (`連續壁`, `觀測系統`, `導溝`, `基樁`, `開挖`, `地下室`, `放樣`, `屋頂板`).
2. **Taipei Building Permits Registry (`115年` + `歷年建造執照摘要`, updated `2026-12-15`):**
   - **100.0% joined (1,163 / 1,163)** by `建照號碼` to extract every site's official **basement levels (`B1–B8`)**, **actual basement floor footprint area (`m²`)**, **cumulative excavation depth (`m`, up to `31.2 m`)**, above-ground floors, structure type, and engineering budget.
3. **Taipei Public Works Department (`工務局工程範圍圖`, updated `2026-11-06`):**
   - **115 Active Municipal Public Works Projects** (bridges, schools, roads, markets, parks) with WGS84 coordinates, contract schedules, and budgets.
4. **Taipei Hydraulic Engineering Office (`工務局水利處`, updated `2026-09`):**
   - Official `78.8 / 100 / 130 mm/h` short-duration storm flood simulations (`39,011` polygons), `739` historical flood events (`2000–2025`, incl. Typhoon Nari), `9` chronic flood-prone zones (`易積水地區`), `80` stormwater drainage catchments (`主集水區`), and `88` pumping stations (`抽水站`).
5. **MOI National Land Surveying & Mapping Center (`2025`):**
   - Official 12 Taipei City District Boundaries (`TOWN_MOI_1140318`, zero TWD67 datum shift).

---

## Key Citywide Findings (QGIS Spatial Audit)

- **Active Construction Phases:** `255` sites actively in **Excavating / Retaining / Foundation / Basement** stage, `423` **Planned / Pre-Excavation**, `485` **Post-Excavation / Superstructure** (`604` are deep excavations `B3+`).
- **Storm Flood Exposure:** `23` sites flood at `78.8 mm/h`, `72` at `100 mm/h`, `267` at `130 mm/h` (`205` Critical Risk), and `813` sites have real historical flood records within `300 m`.
- **Highest-Exposure Districts (`130 mm/h`):** **Zhongzheng (`51.8%`)**, **Songshan (`33.3%`, deepest pit `31.2 m`)**, **Daan (`32.3%`)**, and **Zhongshan (`31.5%`, `42` active excavations)**.

---

## How to Open Locally & Update GitHub Pages

- **Local Preview:** Double-click `index.html` directly (works offline via `data/bundle.js`!), or run:
  ```powershell
  python -m http.server 8000
  ```
  and visit `http://localhost:8000`.
- **Upload / Update on GitHub Pages:**
  - Open the `website/` folder, select `index.html`, `README.md`, and the `data/` folder (or upload `index.html`, `README.md`, and the contents of `data/` together — `index.html` automatically detects both `data/` and root paths!).
  - Wait ~45 seconds for **Actions** to turn green ✔ and press `Ctrl + F5`.
