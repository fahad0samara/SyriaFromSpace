# SYRIA FROM SPACE
### Open Earth Observation & Climate Intelligence Initiative

**A reproducible satellite-based analysis of Syria's vegetation, rainfall, land-surface temperature, and climate variability, 2001–2025.**

Syria From Space is an open-data geospatial research platform. It combines satellite-derived vegetation indicators, gridded precipitation, land-surface temperature, administrative boundaries, and reproducible analysis workflows to describe environmental patterns across Syria. The project includes national and governorate-scale analyses, interactive map explorers, downloadable tables, and visual atlases.

**Public platform:** https://fahad0samara.github.io/SyriaFromSpace/
**Repository:** https://github.com/fahad0samara/SyriaFromSpace

> **Scientific scope:** The platform provides descriptive remote-sensing evidence and exploratory anomaly screening. It is not a field-validated drought-monitoring service, crop-yield estimator, operational water-balance model, or official early-warning system.

## What the platform contains

- 24 winter seasons (2001–02 to 2024–25) of MODIS Terra MOD13Q1.061 vegetation-index analysis.
- CHIRPS v3 monthly and winter precipitation context.
- Monthly climate/vegetation analysis covering October 2001–April 2025.
- Governorate-scale summaries for 14 ADM1 units using the HDX/OCHA COD-AB v02 administrative boundary set.
- Calendar-month and winter-season anomaly screening, with explicit paired-data quality rules.
- Monthly joint rainfall–vegetation anomaly episodes with threshold and duration sensitivity.
- MODIS Terra MOD11A2.061 8-day day/night land-surface-temperature analysis and QA diagnostics.
- ESA WorldCover 2021 land-cover stratification of vegetation response.
- Trend robustness, spatial heterogeneity, downloadable CSV/JSON products, PDF atlases, and interactive visualizations.

## Explore the platform

- [Main project portal](https://fahad0samara.github.io/SyriaFromSpace/)
- [Climate Intelligence](https://fahad0samara.github.io/SyriaFromSpace/climate-intelligence.html)
- [Vegetation and rainfall anomalies](https://fahad0samara.github.io/SyriaFromSpace/anomalies.html)
- [Drought Watch](https://fahad0samara.github.io/SyriaFromSpace/drought-watch.html)
- [Monthly joint-event explorer](https://fahad0samara.github.io/SyriaFromSpace/monthly-events.html)
- [Monthly climate analysis](https://fahad0samara.github.io/SyriaFromSpace/monthly-analysis.html)
- [Land-surface-temperature analysis](https://fahad0samara.github.io/SyriaFromSpace/lst-analysis.html)
- [Governorate explorer](https://fahad0samara.github.io/SyriaFromSpace/governorates.html)
- [Interactive atlas](https://fahad0samara.github.io/SyriaFromSpace/atlas-interactive.html)
- [PDF atlas](https://fahad0samara.github.io/SyriaFromSpace/atlas.html)
- [24-winter story](https://fahad0samara.github.io/SyriaFromSpace/winter-story.html)

## Primary datasets

| Dataset | Role | Nominal resolution / cadence | Main caveat |
|---|---|---|---|
| MODIS Terra MOD13Q1.061 | Vegetation index (NDVI) | 250 m / 16-day | QA-screened vegetation greenness, not crop yield |
| CHIRPS v3 monthly | Precipitation | 0.05° / monthly | Gridded estimate, not local gauge observations |
| GPM IMERG Final V07B | Targeted CHIRPS cross-product check | 0.1° / monthly | 15-month sample at three extreme-pixel locations; merged satellite–gauge estimate, not ground truth |
| MODIS Terra MOD11A2.061 | Day/night land-surface temperature | 1 km / 8-day | Surface skin temperature, not 2 m air temperature |
| ESA WorldCover 2021 v200 | Land-cover stratification | 10 m / reference year 2021 | Fixed reference classes, not a historical transition series |
| HDX/OCHA COD-AB v02 | Governorate boundaries | ADM0–ADM3 | Analytical boundary source, not a legal boundary assertion |
| Natural Earth Admin 0 | Original national AOI | 1:10m generalized | Not suitable for legal, cadastral, or fine-scale analysis |

The project uses publicly accessible sources and does not require Google Earth Engine. Microsoft Planetary Computer STAC and public CHIRPS COG resources are used where applicable. See [DATA_SOURCES.md](docs/DATA_SOURCES.md) for product identifiers, access methods, terms, and citations.

## Data and methods

- MOD13Q1 NDVI is converted using the product scale factor and screened with the documented DetailedQA policy.
- Winter seasons are defined as October–April; monthly and seasonal aggregation rules are documented separately.
- CHIRPS precipitation is aggregated to monthly and seasonal summaries using documented spatial weighting.
- Governorate summaries use the COD-AB boundary track; national products based on Natural Earth are a separate analytical track and must not be conflated.
- Missing dates and QA-screened observations remain explicit. No silent interpolation is used for the MODIS LST missing composite.
- Seasonal anomaly standardization is centered within each governorate across qualifying winters before division by the sample standard deviation.
- Monthly joint-event thresholds and minimum durations are exploratory parameters; sensitivity outputs are provided.

## Important limitations

- No complete independent in-country station dataset is available for validation of all precipitation and temperature estimates.
- NDVI measures spectral vegetation greenness; it is not crop yield, biomass, soil moisture, or direct agricultural loss.
- CHIRPS is a gridded precipitation estimate and may differ from local conditions. An extreme-pixel investigation found a large discrepancy against CERRA, ERA5, NASA POWER MERRA-2, ECMWF IFS, and targeted GPM IMERG Final V07B samples; this is not proof of corruption or a validated error diagnosis. No CHIRPS values were clipped or replaced. See [the investigation](docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md).
- GPM IMERG Final V07B is used only as a targeted satellite–gauge cross-product comparison at three extreme-pixel locations; it is not a station-based validation dataset.
- MODIS LST is land-surface skin temperature, not near-surface air temperature.
- MODIS LST has a missing composite date on 2022-10-16 for both processed tiles; no interpolation was applied.
- Strict-QA acceptance in Damascus is exceptionally low; strict and detailed-review metrics are reported separately.
- Anomaly classes and joint events are descriptive screens, not official drought declarations, significance tests, causal estimates, or validated impact assessments.
- The current evidence does not establish a complete water balance, river discharge, reservoir operations, or groundwater storage.
- Landsat and Sentinel-2 scene inventories are candidate-data audits, not completed independent pixel-level validation.

## Reproducibility and quality assurance

Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

See [REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) for acquisition and processing commands. The latest project status, release roadmap, and release checklist are in [STATUS.md](docs/STATUS.md), [ROADMAP.md](docs/ROADMAP.md), and [RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md).

The initial Master Data Audit includes a file inventory and SHA-256 manifest:
- [Master Data Audit](docs/MASTER_DATA_AUDIT.md)
- outputs/reports/master_data_inventory.csv
- outputs/reports/master_data_inventory_summary.json

Software tests verify processing and interface assumptions; they do not prove geophysical accuracy. Accuracy claims require appropriate independent reference observations.

## Repository structure

- src/ — acquisition, processing, analysis, and report scripts.
- data/external/ — boundary files and external inputs.
- data/raw/ and data/processed/ — local source and derived data (not generally committed to Git).
- outputs/figures/ and outputs/reports/ — maps, charts, reports, and tabular outputs.
- docs/ — methods, attribution, QA, status, and release documentation.
- web/ — static site and interactive pages.
- tests/ — automated QA tests.

## Attribution and licensing

- MODIS Terra MOD13Q1.061: Didan (2021), NASA LP DAAC, [DOI](https://doi.org/10.5067/MODIS/MOD13Q1.061).
- CHIRPS v3: Funk et al. (2026), *Scientific Data*, 13, 718, [DOI](https://doi.org/10.1038/s41597-026-07096-4).
- GPM IMERG Final monthly V07B (targeted cross-product sample): NASA GPM, [DOI](https://doi.org/10.5067/GPM/IMERG/3B-MONTH/07); archived sample files from NSF NCAR GDEX, [DOI](https://doi.org/10.5065/KRNV-Y644).
- ESA WorldCover 2021 v200: [DOI](https://doi.org/10.5281/zenodo.7254221).
- HDX/OCHA COD-AB Syria v02: see the [HDX dataset record](https://data.humdata.org/dataset/cod-ab-syr).

Project code and documentation are released under the MIT License. Third-party datasets retain their own terms and attribution requirements. See [LICENSE](LICENSE) and [DATA_SOURCES.md](docs/DATA_SOURCES.md).


## National environmental and geospatial database

A companion national database workstream is now versioned under [`national_database/`](national_database/README.md). It provides the architecture, PostGIS schema, local API/MapLibre UI, WaPOR processing pipelines, administrative statistics, data catalogs and QA reports.

Current WaPOR coverage includes 1,008 dekadal national raster derivatives and 336 derived monthly rasters (AETI, E, I, T; 2018–2024), plus 116,928 administrative monthly statistics across ADM1/ADM2/ADM3. The latest documented milestone is v1.39. These monthly layers are derived from dekadal products and are not official FAO monthly products.

**Large rasters and the live PostgreSQL data directory are not stored in GitHub.** They remain on the development workstation and require a verified external backup. See [the storage and recovery register](national_database/docs/DATA_STORAGE_AND_RECOVERY.md) before attempting migration or cleanup. The local API is not a public service and must remain bound to loopback unless a separate security deployment is designed.


### Repository and local data inventory

The 13 December 2026 release audit records the pushed national-database commits, the 4.568 GB persistent local workspace, the live PostGIS row counts, and a SHA-256 inventory of 400 other untracked local research assets. See [the repository worktree audit](docs/REPOSITORY_WORKTREE_AUDIT_2026-12-13.md) and its [CSV file inventory](docs/LOCAL_UNTRACKED_ASSET_INVENTORY_2026-12-13.csv). Large raster and database files remain outside GitHub and require an independent backup.
