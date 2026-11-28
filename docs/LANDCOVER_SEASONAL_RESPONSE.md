# Seasonal NDVI response by land-cover class

## Scope

This analysis summarizes the 24 winter seasons from 2001–02 through 2024–25 for 14 COD-AB ADM1 governorates and 11 ESA WorldCover 2021 classes. The seasonal MODIS NDVI values are summarized by governorate and modal land-cover class on the MODIS sinusoidal grid. The land-cover map is a **single-year 2021 reference stratum**, not a historical land-cover time series.

## Processing

- MODIS Terra MOD13Q1.061 seasonal composites, COD-AB ADM0-clipped, on the original aligned h20v5/h21v5 grid.
- ESA WorldCover 2021 v200 categorical map, 10 m source, aggregated to the MODIS grid by categorical mode.
- Governorate inclusion uses pixel-centre masking against COD-AB ADM1 v02.
- A seasonal mean is calculated only from valid MODIS NDVI pixels in each governorate/class intersection. Pixel counts are retained to expose small strata.
- CHIRPS v3 Oct–Apr area-weighted governorate rainfall is joined by season and governorate. Pearson and Spearman correlations are calculated across paired seasons only when at least 12 seasons are present and each retained governorate/class/season has at least 100 valid MODIS pixels.
- Water, snow/ice, mangroves and moss/lichen are excluded from vegetation-response correlation interpretation. Other classes, including built-up and bare/sparse vegetation, remain descriptive NDVI strata and should not be mistaken for vegetation-only land use.

## Interpretation

NDVI and rainfall associations are descriptive correlations, not causal effects, forecast skill, or statistical-significance claims. They may reflect rainfall timing, crop calendars, irrigation, land management, topography, sensor/QA behaviour, and other factors. Spatially aggregated governorate rainfall and class-specific MODIS NDVI have different spatial supports; correlations should therefore be treated as ecological, governorate-scale diagnostics.

The country class-season series is pixel-count weighted across governorates. It is not an area-weighted estimate corrected for latitude or subpixel class proportions beyond the modal 10 m-to-MODIS aggregation.

## Outputs

- `outputs/reports/landcover_seasonal_ndvi_by_governorate.csv` — 3,696 rows (24 × 14 × 11).
- `outputs/reports/landcover_seasonal_ndvi_chirps_association.csv` — 154 governorate/class association rows.
- `outputs/reports/landcover_seasonal_ndvi_country.csv` — 168 country class-season rows (7 interpreted classes × 24 seasons).
- `outputs/figures/syria_seasonal_ndvi_by_landcover_class.png`.
- Reproduction: `python src/analyze_landcover_seasonal_response.py`.

## Data and attribution

ESA WorldCover 2021 v200, DOI [10.5281/zenodo.7254221](https://doi.org/10.5281/zenodo.7254221), CC BY 4.0. CHIRPS and MODIS product provenance is documented in the project data inventory and reproducibility notes. Administrative aggregation uses HDX/OCHA COD-AB Syria ADM1 v02 as fixed analytical zones, not legal or cadastral boundaries.
