# Governorate raster-derived statistics ? 2026-12-14

## Result

A reproducible build now derives statistics from the canonical CHIRPS daily array and the original MODIS seasonal NDVI / VALID_COUNT tiles. The original source rasters and prior scientific summary tables were not changed.

- 14 governorates; 24 wet seasons (2001-2002 through 2024-2025).
- 336 seasonal governorate records containing CHIRPS RNL and MODIS NDVI distributions.
- 2,352 governorate-month CHIRPS RNL records covering 168 October-April months.
- Unified app payload: `web/assets/unified/governorate_raster_statistics.json`.
- Audit tables and metadata: `outputs/reports/governorate_raster_statistics/`.
- Rebuild: `python tools/audit/build_governorate_raster_statistics.py`.

## Method

CHIRPS daily RNL values are summed by calendar month and October-April wet season for each grid cell. Governorate membership follows the existing cell-centre-in-polygon convention. Spatial means use cosine(latitude) weights. A cell contributes only when all daily values in the aggregation period are finite. The cell minimum, median and maximum describe the spatial distribution of cell totals; they are not uncertainty bounds.

MODIS seasonal NDVI tiles are mosaicked on their native grid. Statistics use the companion `VALID_COUNT >= 1` mask, the existing strict QA-filtered NDVI values, the existing NDVI range [-0.2, 1.0], and pixel-centre governorate masks. P10/P90 and min/max describe spatial pixel distributions, not confidence intervals.

## Independent consistency checks

The new CHIRPS RNL totals were compared with the established seasonal CHIRPS summary based on the monthly COG pathway. Median absolute difference was 0.00000192 mm and the 95th percentile absolute difference was 0.00002481 mm. MODIS mean NDVI differed from the established governorate summary by a maximum of 0.000000149. These checks support consistency; they do not establish independent observational validation.

## Interpretation limits

- CHIRPS daily timing is ERA5-based disaggregation of pentadal CHIRPS totals, not independent daily gauge observations.
- The monthly and seasonal coverage is October-April only; May-September gaps are intentional.
- Cell and pixel ranges express spatial variability, not measurement uncertainty.
- NDVI is a vegetation-greenness indicator, not crop yield.
- No anomalies are calculated by these new distribution fields; anomaly baselines remain separately defined.

## Web integration

The unified map app loads this payload alongside its existing seasonal indicators. When a single governorate is selected, the rainfall topic shows the range of CHIRPS cell totals and the vegetation topic shows the NDVI P10-P90 range for that governorate-season. The national view retains the existing comparable governorate summaries rather than presenting an incorrectly weighted national raster aggregate.

## Runtime QA

- Edge headless loaded the unified explorer without an application load error.
- Interaction test selected Tartous (SY10), changed the topic to vegetation, and confirmed the seasonal NDVI P10-P90 card displayed `0.450?0.632` for 2024-2025 alongside the established mean and QA coverage.
- The new JSON and application JavaScript passed structural/syntax checks; HTTP checks returned 200 for the app and the new payload.

## Provenance

`outputs/reports/governorate_raster_statistics/metadata.json` records SHA-256 hashes for the CHIRPS arrays, date/grid tables, boundary file, baseline comparison table, and all 96 MODIS NDVI/VALID_COUNT tiles.


## Monthly CHIRPS RNL integration ? 2026-12-14

- The unified monthly climate module now uses the 2,352 raw-grid-derived CHIRPS daily RNL monthly records instead of the earlier monthly governorate summary field for rainfall totals. Monthly totals are calendar-month sums of daily values, spatially weighted by cosine(latitude).
- The national monthly total is recomputed from all valid grid-cell weighted sums and weights (not an unweighted average of governorate means). Governorate views show the local total and cell min?max range. MODIS monthly NDVI and valid-pixel share remain from the existing monthly indicator dataset.
- Fixed the monthly raster manifest adapter: monthly entries are path strings and share a single bounds object; the map layer now resolves that schema correctly before clipping to a selected governorate.
- Edge QA: Tartous, April 2025 returned 69.74 mm, CHIRPS cell range 29.4?161.8 mm, MODIS NDVI 0.556 and 99.8% valid MODIS share; no JavaScript errors.

- Additional Edge QA: the All Syria April 2025 monthly total is 23.7873 mm, calculated from all 7,428 valid CHIRPS cells using the same cosine(latitude) weights; this matches an independent recomputation from the 14 governorate weighted sums. The monthly chart, range card, selected-month details and Arabic labels update without JavaScript errors.
