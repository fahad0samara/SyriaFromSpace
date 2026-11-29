# Raster Pixel-Value Audit — Syria From Space

Date: 2026-11-29

## Scope

A full-band pixel scan was run against all 1,546 GeoTIFF files under `data/processed/`. The scan read approximately 2.344 billion valid pixels and recorded valid/masked counts, finite-value checks, quantiles, extrema, means, unique counts where feasible, NoData metadata, and dataset tags. It did not modify source rasters.

Machine-readable outputs:
- `outputs/reports/raster_pixel_value_audit.csv`
- `outputs/reports/raster_pixel_value_audit_summary.json`

This is a screening audit, not independent validation of the source products.

## Interpretation corrections

The first-pass generic filename-prefix thresholds are not suitable as scientific acceptance criteria. They generated false positives because they did not distinguish anomaly, trend, count, and weighted-observation layers. In particular:
- `NDVI_anomaly_*.tif` stores a difference from a baseline; it is not constrained to the raw NDVI interval [-0.2, 1.0].
- `NDVI_trend_per_decade.tif` stores a slope, not an NDVI observation.
- `NDVI_valid_season_count.tif` and `NDVI_VALID_SEASONS_COUNT.tif` store counts up to the 24-season analysis span, not NDVI values.
- `VALID_DAYS_*.tif` is written from the sum of overlap-day weights for QA-valid MODIS composites. It is intended to represent the effective number of calendar days with QA-valid observations per pixel, not the number of distinct source composites. The initial build reached about 46 days in some months. After correcting the one-day end-date error and removing alternate STAC processing versions, a second audit still found up to 34 days in January. The remaining excess was traced to overlapping year-boundary MOD13Q1 intervals; those overlaps are now partitioned at their shared midpoint in the source logic. All 23 affected January months have been selectively rebuilt, and the dedicated post-rebuild pixel audit passed for all 336 monthly rasters.
- `COUNT_*.tif` stores the number of QA-valid composite contributions; observed values were 1–4 and should be interpreted as a contribution count.

## Findings requiring investigation

### CHIRPS v3 monthly and seasonal precipitation

The 168 cached monthly CHIRPS rasters contain unusually high local monthly values. The maximum observed monthly pixel was approximately 1,027.5 mm (December 2012); other months included maxima around 700–786 mm. These values are present in the monthly cached rasters themselves, so the seasonal summation step alone did not create them.

The same coastal/mountainous western Syria area contains seasonal totals above 2,000 mm in several years. For example, the 2018–2019 seasonal raster reaches approximately 2,931.7 mm; 202 valid pixels in that raster exceed 1,500 mm. The 2002–2003 raster reaches approximately 2,908.9 mm, with 152 pixels above 1,500 mm. These values are geographically clustered rather than isolated single-pixel noise.

A source-level check confirmed that the December 2012 maximum (36.225003° E, 35.324999° N) is approximately 1,027.5 mm in the original CHIRPS v3 monthly COG and in the local clipped raster; the source has no scale/offset adjustment, and a 5 × 5 neighborhood ranges from approximately 421.7 to 1,027.5 mm. The value is therefore not introduced by clipping or resampling. Independent nearby reanalysis estimates are much lower: CERRA 323.9 mm, ERA5 185.5 mm, and NASA POWER MERRA-2 287.7 mm for December 2012. Seasonal comparisons are also lower: for 2002–2003, CHIRPS 2,908.9 mm versus CERRA 1,337.7 and ERA5 995.2 mm; for 2018–2019, CHIRPS 2,931.7 mm versus CERRA 1,350.5, ERA5 1,100.6, and ECMWF IFS 1,452.9 mm. These are not exact pixel matches: CERRA is approximately 5 km, ERA5 0.25°, and NASA POWER meteorology is much coarser.

A further targeted comparison used 15 monthly GPM IMERG Final V07B HDF5 files for December 2012 and the seven months of each October–April season in 2002–03 and 2018–19. The monthly mean rate (mm/hr) was converted to depth using the exact hours in each calendar month before seasonal summation. At the CHIRPS maximum locations, CHIRPS / IMERG nearest-cell totals were 1,027.5 / 366.8 mm (December 2012), 2,908.9 / 1,000.2 mm (winter 2002–03), and 2,931.7 / 1,100.3 mm (winter 2018–19), ratios of 2.80, 2.91, and 2.66. The IMERG 3 × 3 neighborhood ranges were 331.1–383.9, 922.2–1,059.1, and 989.5–1,198.0 mm, respectively. The nearest IMERG cell centres were approximately 3.59 km from the CHIRPS pixel centres. Across the 14 seasonal month pairs, CHIRPS exceeded IMERG in every month.

IMERG Final is itself a merged satellite–gauge product. Calendar-hour-weighted mean gauge-relative weighting at these locations was 71.0%, 82.6%, and 72.0%, while the corresponding calendar-hour-weighted mean monthly precipitation quality index was 13.31, 20.97, and 13.05 equivalent gauges per 2.5° box. These are product-level weighting and relative-quality metrics. NASA defines the monthly quality index as an approximate gauge-equivalent number for the estimated random error over a 2.5° × 2.5° box; it does not address bias and is not an actual local gauge count or proof of station coverage at the sampled pixel. IMERG therefore adds an important gauge-adjusted product comparison but does not supply ground-truth validation. Details, monthly pairs, and checksums are in outputs/reports/imerg_chirps_extreme_pixel_comparison.csv, outputs/reports/imerg_chirps_monthly_details.csv, and outputs/reports/imerg_v07b_download_manifest.json.

CHIRPS v3 documentation describes a revised satellite algorithm designed to capture a wider range of rainfall values and a transition to gauge-undercatch-corrected station observations. The December Legates–Willmott correction grid is 1.08 at the corresponding 0.5° cell; this climatological diagnostic does not validate the monthly pixel and does not by itself explain the cross-product difference. CHC recommends using Early Warning Explorer reality checks to inspect time-varying station coverage. No local gauge validation is available in this project.

This is now a documented **large cross-product discrepancy**, not a proven corrupt-data diagnosis. Reanalysis products are not ground truth, and complex coastal orography may be under-represented at coarser resolutions. Do not clip, replace, or silently exclude these values. See docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md and outputs/reports/chirps_extreme_pixel_cross_product_comparison.csv for the source URLs, point comparisons, and limitations.

### MODIS monthly temporal weights

The monthly builder writes the sum of temporal weights from QA-valid MOD13Q1 composites as `VALID_DAYS_*.tif`. The first pixel audit found values up to approximately 46 days. Two defects contributed:

1. The builder advanced the inclusive STAC `end_datetime` by one full day, although the timestamp already ended at `23:59:59`. This was corrected by adding one second to create a half-open interval.
2. The STAC query returned alternate processing versions for identical tile/acquisition starts. Across the full-period STAC queries, approximately 1,100 Terra items were returned; the latest full-period audit returned 1,098 items, with 14 duplicate tile/start groups (16 extra items), including duplicate November 2024 acquisitions. The builder now retains the latest-created version per tile/start.

A first 168-month rebuild after those changes completed successfully (2,352 governorate-month records), but a follow-up pixel audit still found up to 34 weighted days in January. Inspection of the 2002 STAC records identified a genuine overlap at the year boundary: the day-353 composite spans 2001-12-19 through 2002-01-03, while the day-001 composite spans 2002-01-01 through 2002-01-16. The adjacent day-017 composite starts 2002-01-17. Summing the raw overlaps produced 3 + 16 + 15 = 34 January days. This is not a duplicate-version issue.

The source now partitions any overlapping adjacent composite intervals at the midpoint of their shared interval, assigning each instant to one composite rather than counting the overlap twice. A fresh full-period STAC metadata check found 1,098 raw items / 1,082 deduplicated scenes (541 per tile) and zero residual overlaps after partitioning. The targeted rebuild mode `--month YYYY-MM --rebuild-month` preserves the other months, the CHIRPS cache, and the rest of the report/manifest while replacing one selected month. Four focused temporal-weight tests and the full 41-test suite pass. All 23 affected January months (2002–2024, both tiles) have now been selectively rebuilt. The reproducible post-rebuild audit checked all 336 monthly weight rasters: maximum 31.0 days, zero over-month pixels, zero negative or non-finite pixels, zero missing or unexpected month/tile pairs, and status PASS. Outputs are `modis_monthly_temporal_weight_audit.csv` and `modis_monthly_temporal_weight_audit_summary.json`.

### NDVI anomaly and count layers

Many first-pass NDVI range warnings were false positives caused by applying the raw-NDVI interval to anomaly, trend, and season-count rasters. The observed NDVI anomaly values should be assessed against their mathematical construction and source/baseline masks, not the raw NDVI bound.

## No-data and mask checks

The scan found no zero-valid-pixel rasters in the processed raster set. The first-pass summary did not identify non-finite valid pixels or non-NoData values outside the GDAL validity mask as the cause of the reported range warnings. A clean status in this scan does not prove that a pixel is scientifically correct.

## Required next actions

1. Obtain CHIRPS v3 station-source / station-density diagnostics for Syria and the relevant months; use CHC Early Warning Explorer reality checks where available.
2. If suitable independent station observations become available, compare the same periods and locations after reconciling gauge undercatch correction, observation windows, and station provenance.
3. Add synthetic-raster tests for NoData handling and validity-mask edge cases; the temporal-overlap regression tests are already in place.
4. Preserve the original full-band raster scan as a pre-correction baseline and retain explicit caveats until station or other independent observations can resolve the CHIRPS discrepancy.

## Release status

**MODIS temporal-weight correction verified; overall raster audit remains investigative / not release-cleared because CHIRPS high values are not independently validated.** The 23 January rebuilds, monthly governorate tables, winter summaries, lag correlations, maps, and static-site assets were regenerated and deployed in commit 01cfc70; the public monthly-analysis page was verified. The follow-up CI-only commit 7bbfea7 also passed. The manuscript was not changed. The original full-band raster audit remains a pre-correction baseline; the dedicated MODIS temporal-weight audit is the post-rebuild verification. The CHIRPS source-level and cross-product investigation now includes targeted GPM IMERG Final V07B comparisons; station-source diagnostics and local gauge validation remain open.
