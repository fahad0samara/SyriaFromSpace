# Syria National WaPOR v3 Archive — Completion and QA v1.30

**Status:** COMPLETE FOR THE 2018-01 THROUGH 2024-12 ARCHIVE; monthly products are SFS-derived layers, not official FAO monthly mapsets.

## 1. Archive coverage

| Product | Native temporal support | Registered national assets | Coverage |
|---|---:|---:|---|
| AETI | Dekadal | 252 | 2018-01-01 to 2024-12-31 |
| E | Dekadal | 252 | 2018-01-01 to 2024-12-31 |
| I | Dekadal | 252 | 2018-01-01 to 2024-12-31 |
| T | Dekadal | 252 | 2018-01-01 to 2024-12-31 |
| AETI | Derived monthly | 84 | 2018-01 to 2024-12 |
| E | Derived monthly | 84 | 2018-01 to 2024-12 |
| I | Derived monthly | 84 | 2018-01 to 2024-12 |
| T | Derived monthly | 84 | 2018-01 to 2024-12 |

Dekadal database QA: each component has 252 succeeded processing runs, 252 registered assets, 252 unique hashes, and 1,008 processing_run_io rows. The three early AETI sample clips are included in the same complete archive and registered lineage; they are not additional dates.

Monthly database QA: each component has 84 succeeded processing runs, 84 assets, 84 unique hashes, and 420 processing_run_io rows. All 336 monthly assets have SHA-256 values and are registered with asset_role=intermediate.

## 2. Monthly derived product method

The monthly rasters are generated from the three dekadal daily-rate rasters belonging to each calendar month. For each pixel, the monthly depth is the sum of each dekadal mean daily rate multiplied by the actual number of calendar days represented by that dekad. This handles 8-, 9-, 10- and 11-day third dekads and leap-year February correctly.

- Source unit: mm/day.
- Source scale factor: 0.1.
- Stored monthly data: Int16 raw values with scale factor 0.1, interpreted as mm/month.
- CRS/grid: EPSG:4326; 6,925 × 5,130.
- NoData: -32768.
- Validity: all three dekads must be valid at a pixel for a monthly total to be valid.
- National mask: OCHA COD-AB Syria Admin0; boundary SHA-256 6ca86a38e2cd2574cdb3c3ebcae4b73f0bac18670e93d6cab2fd6cc57a6ef924.
- Each month has 19,413,328 valid pixels under the retained national grid/mask.

**Product identity:** monthly layers are labelled SFS-DERIVED-L2-{AETI|E|I|T}-M and explicitly tagged derived_monthly_aggregation_not_official_FAO_monthly_mapset. The official global FAO dekadal COGs are the source; these monthly rasters are local national derivatives, not a claim that FAO publishes these as monthly L2 mapsets.

## 3. Monthly inventory and integrity

Combined inventory: `wapor_v3_syria_monthly_archive_inventory_v1.json` and CSV equivalent. Component-specific JSON/CSV inventories are also present.

| Component | TIFF bytes | Sample p50 | Sample p95 | Sample p98 | Sample p99 |
|---|---:|---:|---:|---:|---:|
| AETI | 793,400,530 | 5.2 | 59.2 | 93.0 | 120.4 |
| E | 477,100,648 | 4.1 | 20.7 | 26.8 | 33.2 |
| I | 48,431,590 | 0.0 | 0.0 | 1.0 | 2.0 |
| T | 514,548,880 | 0.0 | 40.0 | 67.8 | 86.7 |

Total monthly raster bytes: 1,833,481,648. Each component has 84 unique SHA-256 hashes. The manifest builder independently checked every TIFF hash against its sidecar manifest, expected dimensions, CRS, dtype, NoData, scale, unit, three input dekads, and calendar-day coverage before writing the inventories.

Sample percentiles use a 1,000 × 741 nearest-neighbour sample per monthly raster (34015548 valid sampled values per component across the archive); they are descriptive display-support statistics, not full-resolution national zonal statistics.

## 4. AETI versus E+I+T consistency check

A sampled pixelwise comparison was run for all 84 months using 404,947 common sampled cells per month. Exact floating-point equality averaged 94.94% (minimum 78.42%; median 96.17%). Mean monthly mean absolute difference was 0.00000209 mm; the largest isolated absolute difference was 3.20 mm.

This is not a claim of exact identity. Most sampled differences are at floating-point precision scale, but isolated outliers exist and need targeted inspection before treating AETI = E + I + T as a strict pixelwise invariant. The sampled test is a QA diagnostic, not field validation or independent product validation.

## 5. API and map interface

New read-only endpoints:
- `GET /api/wapor/monthly/scenes?component=AETI|E|I|T`
- `GET /api/wapor/monthly/info?component=E&month=2024-07`
- `GET /api/wapor/monthly/image?component=E&month=2024-07`

The map UI adds a temporal-frequency selector (dekadal/monthly), preserves the AETI/E/I/T component selector, and updates date options, legend, unit, metadata and map overlay. Monthly display upper bounds are rounded from each component's national sampled 98th percentile (AETI 100, E 30, I 2, T 70 mm/month); this affects visualization only. Raw Int16 raster values are preserved.

## 6. Verification results

- Database: all four dekadal archives and all four monthly archives have complete expected run/asset/hash counts.
- Monthly asset role: 336 intermediate; 336 SHA-256 values; no missing hashes.
- HTTP 200: health, provenance, lineage, governance, all four monthly scene endpoints, and existing dekadal scene endpoint.
- Monthly raster image endpoint: HTTP 200, image/png (I, 2020-02).
- Chrome browser QA: monthly E, July 2024, loaded 84 dates and displayed map layer; switched back to dekadal and T, loaded 252 dates and displayed July 21, 2024. No page errors.
- Screenshot: `wapor_monthly_ui_v1_30_E.png`.
- API Python compilation and UI JavaScript syntax checks passed.

## 7. Remaining caveats

- The archive is limited to 2018-2024, the period represented by the retrieved WaPOR v3 L2 dekadal catalogue.
- All national rasters are derivatives clipped to the selected OCHA Admin0 boundary; their coverage count is grid/mask support, not a count of independent observations.
- Local SHA-256 values establish local file integrity; they are not provider-issued checksums.
- Display stretches are visual choices based on sampled percentiles; values above the upper limit are saturated in the map only.
- Monthly aggregation and AETI/E/I/T consistency are not independently validated by in-situ measurements.
- Work products remain in the active TEMP project workspace pending an explicit promotion/release step. The production repository and GitHub were not changed.


## 8. National monthly area-weighted time series (v1.31)

A full-resolution national monthly summary was computed from all 336 monthly rasters. Each pixel is weighted by its WGS84 geodesic area, calculated from its EPSG:4326 cell corners. This is not a cosine-latitude approximation. The result contains 84 monthly values for each component (336 rows total).

- Valid pixels: 19,413,328 in every component/month.
- Valid pixel area: 187,422.958 km² in every component/month.
- CSV: wapor_v3_syria_monthly_national_series_v1.csv; component CSVs are also retained.
- JSON metadata: wapor_v3_syria_monthly_national_series_v1.json.

| Component | 84-month mean of monthly national means (mm/month) | Minimum month | Maximum month |
|---|---:|---|---|
| AETI | 13.620 | 2.937 (2024-12) | 35.442 (2019-05) |
| E | 7.445 | 1.702 (2024-12) | 15.286 (2020-07) |
| I | 0.053 | 0.000 (2022-07) | 0.764 (2019-03) |
| T | 6.121 | 0.957 (2019-12) | 24.761 (2019-04) |

New endpoint: GET /api/wapor/monthly/series?component=AETI|E|I|T. It returns 84 national area-weighted means, valid pixel count, valid area, and the WGS84 geodesic weighting method. The UI now draws the national monthly time-series chart in the WaPOR panel whenever monthly frequency is selected; it hides the chart in dekadal mode.

Browser QA v1.31 passed: monthly E shows 84 chart points from 2018-01 to 2024-12 alongside the July 2024 map; switching to dekadal T hides the monthly chart and still renders 252 dates. No browser page errors. Screenshot: wapor_monthly_ui_v1_31_E_series.png.

These are descriptive summaries of the WaPOR-derived raster archive, not in-situ measurements or independently validated water-balance estimates. The E+I+T versus AETI sampled consistency caveat in section 4 remains in force.


## 9. Monthly national series export (v1.32)

- Added a CSV export control directly beneath the monthly national time-series chart.
- Browser interaction test intercepted the actual export action and verified filename, MIME type, header and all 84 monthly rows (85 CSV lines including the header).
- Export fields: component, month, national area-weighted mean, unit, valid pixel count and valid area (km²). The CSV is UTF-8 with BOM for spreadsheet compatibility.
- The export button is populated from the same API series shown in the chart; it does not recalculate or alter raster data.


## 10. Final raster overlay visual acceptance (v1.33)

- Added an explicit wait for MapLibre image-source readiness to the browser QA. The map source reports loaded, no failed network requests were observed, and the monthly raster is visibly rendered across the Syria national mask.
- Final side-by-side visual QA screenshot with the map and national monthly chart visible: reports/wapor_monthly_chart_visible_v1_32.png. Separate map-only source-loaded screenshot: reports/wapor_overlay_loaded_v1_32.png.
- Full browser regression was rerun after the export control was added: monthly E 2024-07, 84 chart points (2018-01–2024-12), valid CSV export (84 data rows), then dekadal T 2024-07-21 with 252 date options. Zero JavaScript page errors.

## v1.34 — Administrative zonal statistics (2026-12-13)

Completed national WaPOR monthly zonal statistics for all 348 OCHA administrative units (ADM1=14, ADM2=62, ADM3=272), four components (AETI/E/I/T), and 84 months (2018–2024): 116,928 rows. The products use EPSG:6933 equal-area pixel weights and fractional polygon-cell intersections for boundary cells; ADM2 and ADM1 are computed from child weighted sums and valid areas. Hierarchy area reconciliation residual is below 1.1e-10 km². ADM1 roll-ups agree with the independent national series to within 0.0053 mm/month maximum absolute difference (AETI).

Results are stored in platform.wapor_admin_monthly_stats, registered as processing run WAPOR_V3_SYRIA_ADMIN_ZONAL_2018_2024_V1 with run_id=1354 and 352 I/O lineage records and three intermediate output assets. API endpoint /api/wapor/admin-series and the selected-administrative-unit monthly chart/CSV export are integrated. See reports/WAPOR_ADMIN_ZONAL_STATS_QA_v1.md for coverage, hashes, and limitations.

## v1.35 — Administrative choropleth UI (2026-12-13)

Implemented the WaPOR monthly administrative GeoJSON endpoint and MapLibre choropleth for ADM1/ADM2/ADM3. API tested for all four components and all three administrative levels; 14, 62, and 272 polygon features respectively. Browser checks verified layer stacking over the WaPOR monthly raster, level/component/month switching, toggle visibility, and zero JavaScript exceptions. Five quantile-derived classes are recalculated for the selected level/month; map colours are relative, not cross-month or cross-level absolute classes. Screenshot: reports/wapor_admin_choropleth_ADM1_AETI_2024_07_v1_35.png.

## v1.36 — Fixed temporal colour thresholds (2026-12-13)

Added stable quantile thresholds derived from the full 84-month 2018–2024 zonal-statistics distribution for each WaPOR component and administrative level. This allows month-to-month visual comparison without recalculating the colour breaks. The UI also retains current-month quantiles for within-month relative ranking. Thresholds remain level- and component-specific.

## v1.37 — Administrative anomaly layer (2026-12-13)

Added a map mode for monthly anomalies by administrative unit. The reference is the same calendar month in the other six years of 2018–2024 (leave-one-year-out). The API returns absolute anomaly in mm/month, z-score, relative anomaly, baseline mean/SD, and spatial coverage. This is a descriptive short-record comparison; it is not a formal drought classification or significance test.

## v1.38 — Administrative anomaly maps and monthly playback (2026-12-13)

Added administrative anomaly mapping using same-calendar-month leave-one-year-out reference means from the other six years in 2018–2024, with absolute anomaly, z-score (except zero-inflated interception I), percentage anomaly where defined, CSV export and an 84-month playback timeline. Browser/API acceptance tests and limitations are documented in WAPOR_ADMIN_ANOMALY_QA_v1_38.md.
