# Taipei Active Excavation Flood & Groundwater Uplift Monitor (Web GIS)
# 臺北市開挖工地防洪與地下水上浮監測 Web GIS

An original, **100% real-data Civil Engineering Web GIS** monitoring Taipei City's active earthwork & deep excavation sites (`252+` active excavating/foundation pits by default, plus optional manual toggles for planned sites, earthwork-completed superstructures, and municipal public works), combining **QGIS / GDAL (`EPSG:3826`)** spatial flood analysis with **live Open-Meteo weather & 7-day forecasts**, **RainViewer live radar**, **real-time Taipei Basin groundwater uplift / basal heaving alerts (`FS < 1.20`)**, **official project & engineering firm records**, and **automated weekly GitHub Actions data syncing** directly from `data.taipei`.

---

## Automated Weekly Data Sync (GitHub Actions)

In addition to real-time live weather, radar, forecasts, and hydraulic alerts (updated on every page visit), this repository includes a free **GitHub Actions workflow** (`.github/workflows/auto-update-sites.yml`) + updater script (`scripts/auto_update_taipei_sites.py`):

- **Automatic Schedule:** Runs every **Monday at 03:00 AM Taipei time** (`cron: '0 19 * * 0'`), or manually anytime via **Actions → Weekly Auto-Update Taipei Construction Sites → Run workflow**.
- **What Updates Automatically:**
  1. Downloads Taipei City's latest official `臺北市新建工程` CSV, `臺北市政府工務局工程範圍圖` CSV, and current-year Building Permit XML from `data.taipei`.
  2. Updates active construction stages (`Planned` → `Excavating` → `Earthwork Done`), automatically hiding sites once earthwork finishes.
  3. Removes completed buildings closed out of Taipei's active list and adds newly started sites with Shapely spatial flood/catchment/pump joins and 100% English translations.
  4. Recalculates 12-district statistics (`districts.geojson`), updates `last_sync.json` & `bundle.js`, and commits directly to `main` — triggering GitHub Pages to redeploy automatically.

---

## How to Enable on GitHub Pages (`Liolarsen/taipei_excavated_construction_sites_and_flooding`)

1. Upload `index.html`, `README.md`, `data/` (including `last_sync.json`), `scripts/auto_update_taipei_sites.py`, and `.github/workflows/auto-update-sites.yml` to your repository.
2. In GitHub: go to **Settings → Actions → General → Workflow permissions**, select **Read and write permissions**, and click **Save**.
3. Open the **Actions** tab → click **Weekly Auto-Update Taipei Construction Sites** → click **Run workflow** once to test live auto-updating!
