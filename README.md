# SYRIA FROM SPACE
### Syria Green Watch â€” Open Earth Observation Initiative

**A reproducible satellite-based view of Syria's winter vegetation signal and rainfall context, 2001â€“2025.**

Syria Green Watch combines MODIS Terra vegetation indices and CHIRPS precipitation to describe seasonal vegetation dynamics across Syria. It is designed as a transparent, open-data geospatial research and portfolio project.

## What the project delivers

- 24 winter seasons of pixel-QA-screened MODIS Terra MOD13Q1.061 NDVI composites (Octoberâ€“April).
- Per-pixel valid-observation counts and long-term baseline.
- Per-pixel seasonal NDVI anomalies and linear trend estimates (NDVI per decade).
- CHIRPS v3 Octoberâ€“April rainfall totals and national seasonal summaries.
- Landsat and Sentinel-2 candidate scene inventory for higher-resolution follow-up.
- Publication-quality atlas, 24-frame seasonal animation, PDF report, and interactive dashboard.
- Governorate-level seasonal NDVI and CHIRPS aggregation for 14 ADM1 units using a topology-checked HDX/OCHA COD-AB boundary set.
- Reproducible scripts, dataset inventory, data citations, QA notes, and automated tests.

## Primary data

| Dataset | Role | Resolution | Period |
|---|---|---:|---|
| MODIS Terra MOD13Q1.061 | Primary vegetation time series | 250 m nominal, 16-day | 2001â€“2025 winters |
| CHIRPS v3 monthly | Rainfall context | 0.05Â° | 2001â€“2025 winters |
| Sentinel-2 L2A | Higher-resolution scene inventory / follow-up | 10 m visible/NIR | 2015â€“2025 |
| Landsat Collection 2 Level-2 | Independent scene inventory / follow-up | 30 m | 2015â€“2025 |
| Natural Earth Admin 0 | Generalized country AOI for the original national release | 1:10m generalized | Current source release |
| HDX/OCHA COD-AB v02 | ADM0-ADM3 administrative boundaries for the separate governorate analysis | Administrative polygons | Valid on 2020-12-17 |

No commercial imagery, paid APIs, private field data, or Google Earth Engine account is required by the current workflow. Microsoft Planetary Computer STAC is accessed anonymously; short-lived asset URLs are signed programmatically.

## Quick start

Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\run_pipeline.ps1
```

Run the interactive dashboard:

```powershell
streamlit run web\app.py
```

See [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) for detailed acquisition and processing instructions.

## Key outputs

- `outputs/figures/syria_green_watch_atlas.png` â€” six-panel spatial atlas.
- `outputs/figures/syria_green_pulse_2001_2025.gif` â€” seasonal NDVI animation.
- `outputs/reports/Syria_Green_Watch_Report.pdf` â€” concise research report.
- `outputs/reports/national_winter_metrics.csv` â€” national seasonal indicators.
- `outputs/reports/governorate_winter_metrics.csv` and `governorate_trends.csv` - governorate seasonal indicators and descriptive trends.
- `outputs/reports/governorate_trend_robustness.csv` and `docs/GOVERNORATE_ROBUSTNESS.md` - robust slope and temporal-sensitivity diagnostics.
- `outputs/reports/governorate_spatial_trend_summary.csv` and `docs/SPATIAL_NDVI_TRENDS.md` - pixel-wise NDVI trends and within-governorate spatial heterogeneity.
- `outputs/reports/landcover_stratified_ndvi_summary.csv` and `docs/WORLDCOVER_STRATIFIED_NDVI.md` - NDVI trend stratification by ESA WorldCover 2021 reference classes.
- `outputs/figures/syria_governorate_ndvi_rainfall_2024_2025.png` - latest-season governorate map.
- `docs/RESULTS.md` â€” concise results snapshot.
- `web/index.html` â€” static portfolio website.
- `web/governorates.html` - interactive governorate-level explorer.
- `web/app.py` â€” interactive Streamlit dashboard.

## Method and quality control

MOD13Q1 NDVI is scaled by 0.0001. The current conservative DetailedQA screen retains VI quality class 0, land/coast pixel classes, and excludes snow/ice and shadow flags. Valid 16-day observations are composited into pixel-wise Octoberâ€“April medians. The project retains a per-pixel valid-observation count and only estimates long-term trends where at least 12 winter seasons are valid.

CHIRPS v3 monthly precipitation grids are summed over Octoberâ€“April. Rainfall and NDVI have different spatial resolutions and are compared only as national seasonal context; no pixel-scale equivalence or causal attribution is claimed.

## Limitations

- NDVI is a spectral vegetation indicator, not crop yield, biomass, soil moisture, or a direct land-degradation measurement.
- Soil background, crop calendars, irrigation, terrain, phenology, and land-cover changes can influence NDVI.
- CHIRPS is a blended gridded rainfall product, not a substitute for local gauge observations.
- Catalogue scene counts and scene cloud percentages do not equal cloud-free pixel coverage.
- Natural Earth country boundaries are generalized and not suitable for legal, cadastral, or fine-scale applications.
- Governorate summaries use a separate HDX/OCHA COD-AB v02 boundary set; they are not directly comparable with the original Natural Earth-based national metrics. See [docs/GOVERNORATE_ANALYSIS.md](docs/GOVERNORATE_ANALYSIS.md) and [docs/GOVERNORATE_RESULTS.md](docs/GOVERNORATE_RESULTS.md).
- Landsat and Sentinel-2 inventories are candidate-scene audits; their pixel-level cross-validation is a separate follow-up task.

## Repository structure

- `src/` â€” acquisition, processing, analysis and report scripts.
- `data/external/` â€” generalized Syria boundary and supporting external inputs.
- `data/raw/` â€” local raw downloads (git-ignored).
- `data/processed/` â€” local rasters (git-ignored).
- `outputs/figures/` â€” release maps and animation.
- `outputs/reports/` â€” release tables and PDF.
- `docs/` â€” methods, policy, attribution, QA and status.
- `web/` â€” static site and Streamlit dashboard.
- `tests/` â€” automated project QA.

## Attribution

- MODIS Terra MOD13Q1.061: Didan (2021), NASA LP DAAC, [DOI](https://doi.org/10.5067/MODIS/MOD13Q1.061).
- CHIRPS v3: Funk et al. (2026), *Scientific Data*, 13, 718, [DOI](https://doi.org/10.1038/s41597-026-07096-4).
- See [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) for full source and attribution notes.

## License

Project code and documentation are released under the MIT License. Third-party datasets retain their own terms and attribution requirements.



## Seasonal land-cover response

See [seasonal NDVI response by land-cover class](docs/LANDCOVER_SEASONAL_RESPONSE.md) and the reproducible analysis in src/analyze_landcover_seasonal_response.py.


### Temporal lag analysis

- [Lagged response data-readiness assessment](docs/LAGGED_RESPONSE_READINESS.md)
