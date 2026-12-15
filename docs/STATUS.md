# Syria From Space - project status

**Status refreshed:** 2026-12-15 (UTC)
**Release:** 1.0 is not declared.
**Overall:** Research platform with national and governorate-scale analyses; repository/data governance consolidation is in progress.

## Current identity and scope

SFS is a national remote-sensing and geospatial research platform for Syria. It combines source catalogs, reproducible processing, spatial/temporal products and an interactive exploration interface. The companion `national_database/` is a separately governed PostGIS/WaPOR workstream; it is related to SFS but its large data and live database are stored outside Git and must retain separate backup controls. See `PROJECT_IDENTITY_AR.md`.

## Fresh filesystem inventory

Generated 2026-12-15 from the current workstation. The scan covers `data/`, `outputs/`, `src/`, `docs/`, `web/`, `tests/`, `national_database/`, `tools/` and selected root scripts/configuration, while excluding `.git`, `.venv`, `.cache`, `.pytest_cache`, `node_modules` and `__pycache__`.

- Files inventoried: **3,046**
- Total inventoried size: **5.22 GiB (5.61 GB)**
- Full SHA-256 hashes: **all inventoried files**
- Exact duplicate groups: **129** (258 file instances)
- HTML pages scanned: **22**
- Dataset-folder records: **22**

| Area | Files | Size (MiB) |
|---|---:|---:|
| data | 810 | 3,667.57 |
| outputs | 937 | 1,517.64 |
| src | 247 | 1.39 |
| docs | 117 | 0.81 |
| web | 531 | 152.63 |
| tests | 77 | 0.15 |
| national_database | 73 | 5.60 |
| tools | 155 | 0.74 |
| root | 99 | 0.14 |

Detailed artifacts:
- `catalog/file_inventory.csv` - file-level inventory and SHA-256.
- `catalog/inventory_summary.json` - scan date, area counts and exclusions.
- `catalog/datasets.csv` - dataset-family registry, source and provenance status.
- `catalog/exact_duplicate_groups.json` - exact-content groups; classification only, not a deletion list.
- `catalog/root_script_content_review_20261215.csv` - static content classification for the 92 root scripts.
- `catalog/root_script_reproducibility_review_20261215.csv` - input/output lineage and runtime evidence for 21 analytical/output candidates.
- `docs/ROOT_SCRIPT_REPRODUCIBILITY_AUDIT_AR_2026-12-15.md` - detailed isolated reproduction results and decisions.
- `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_restore_manifest_20261215.csv` - verification record for 19 restored MODIS LST bundle files.

## Unified map-first web explorer ? implementation checkpoint

- `web/index.html` is now the single map-first entry point. The previous homepage was preserved byte-for-byte as `web/index.html.pre_unified_app_20261214.bak`; legacy analysis pages remain in place and have not been deleted or moved.
- Shared controls currently drive governorate selection, winter season (2001-2002 to 2024-2025), and five themes: CHIRPS rainfall, MODIS NDVI, rainfall anomaly z-score, daytime LST and nighttime LST. Selecting a governorate on the map or in the selector updates the profile and 24-season chart. English/Arabic labels are available.
- `web/assets/unified/governorate_seasonal_indicators.json` joins four existing sources across the same 14 governorates and 24 seasons (336/336 keys in every source), with the ADM1 GeoJSON and source SHA-256 hashes. Original source files were not modified.
- Rebuild command: `python tools/audit/build_unified_governorate_dataset.py`. Frontend files: `web/assets/unified/app.js` and `app.css`.
- Validation: Node syntax check, Python compile, data-key/geometry checks, mocked frontend initialization and interaction smoke tests, HTTP asset checks, and `git diff --check` passed. A real Edge/Chromium browser rendering pass has now passed.
- Integrated in-page: monthly indicators, monthly joint events, land-cover profiles, daily rainfall-event metrics, terrain sample context, and the 107-feature cropland hotspot vector overlay. Remaining work includes full map-native monthly raster overlays and additional cell-level cropland detail; monthly event and seasonal rainfall-summary polygon overlays are now integrated. Source pages/assets remain preserved.


## Unified explorer extended integration ? 2026-12-14
- Integrated monthly governorate indicators (2,352 rows; 168 calendar months from 2001-10 through 2025-04), monthly joint drought-event records, WorldCover-stratified NDVI profiles (154 rows), daily CHIRPS rainfall-event metrics (336 governorate-season rows at the t0.1 consecutive-day definition plus national metrics), and terrain sample context (6,967 cells) into `web/assets/unified/extended_indicators.json`.
- Added `web/assets/unified/extended.js` and an in-page module in `web/index.html`; it reuses the shared governorate selection and keeps calendar-month, winter-season, and static/multi-year period semantics separate. No separate HTML page was created.
- Rebuild adapter: `python tools/audit/build_unified_extended_indicators.py`. Source paths and SHA-256 values are embedded in adapter metadata. Monthly and land-cover records are governorate summaries, not map rasters; terrain records are a sample from the national terrain/LST analytical dataset.
- Restored 47 missing MODIS VALID_COUNT rasters. The 48th already existed and was verified in place. All 48 VALID_COUNT and all 48 NDVI raster SHA-256 values match the historical inventory; no NDVI file was modified.
- Browser visual QA passed in Edge: 12 OpenStreetMap tiles loaded, all four analysis modes rendered charts/tables, Arabic RTL toggle worked, and no page/console errors were recorded.


## Final integrated explorer and MODIS verification ? 2026-12-14
- One map-first entry point (`web/index.html`) now links the 14-governorate / 24-winter-season explorer to the in-page extended modules. The shared governorate control drives monthly climate, static land-cover profiles, winter-season rainfall-event metrics and terrain sample context. Calendar month, winter season and static/multi-year periods are distinct and never conflated.
- Extended data adapter: `web/assets/unified/extended_indicators.json` (2,352 monthly governorate rows / 168 months; 4 monthly joint events; 154 land-cover class/governorate rows; 336 daily-rainfall governorate-season rows plus 96 national season/configuration rows; 6,967 terrain sample cells). Rebuild: `python tools/audit/build_unified_extended_indicators.py`. Source SHA-256 values are embedded.
- Browser QA: Edge/Chromium at 1440 px; OpenStreetMap tiles loaded; monthly, land-cover, rainfall-event and terrain modules each rendered a chart and detail table; Arabic RTL toggle and shared governorate interaction worked; no page errors, console errors or failed network requests. Screenshot: `outputs/reports/unified_explorer_visual_qa.png`.
- MODIS: 48/48 `VALID_COUNT` rasters match the historical inventory (47 restored in this recovery; the 2001-2002 h20v5 raster already existed and was verified in place). 48/48 NDVI rasters also match historical SHA-256; no NDVI raster was modified.
- `catalog/indicator_registry.csv` now contains the first extended definitions for monthly CHIRPS, monthly MODIS NDVI, monthly joint anomaly events, daily rainfall-event metrics and WorldCover-stratified NDVI trends. This remains a curated indicator subset, not a catalog of every product.
- No legacy pages or source datasets were deleted or moved. No Git add/commit/push or external publication was performed.


## Cropland hotspot overlay integration ? 2026-12-14
- Added the 107-feature `cropland_hotspots_2024_25.geojson` as an in-map overlay within the same unified explorer. The selected governorate filters hotspot polygons; the selected winter season updates the cluster time-series, metrics and popup. The 2024-25 hotspot geometry is a fixed footprint, while embedded temporal values describe those same cells across 24 seasons.
- Edge browser QA: 107 hotspot polygons displayed for Syria; 13 for Aleppo; the selected season updated; no JavaScript/console errors. Sentinel-2 validation is selective (3/107 clusters), and the interface labels unchecked clusters accordingly.


## Map-native monthly and rainfall-event overlays ? 2026-12-14
- Monthly view outlines governorates with strict joint rainfall/NDVI low events in the selected month. Four events are retained under the both-z-scores <= -1 and minimum two consecutive months rule.
- Daily rainfall-event view shades governorates by area-weighted wet days for the selected winter season; popups show wet days, event count, longest dry spell and seasonal rainfall. These are governorate summaries, not gridded rainfall rasters.
- Edge browser QA passed: 2008-02 highlights one governorate, seasonal overlay renders 14 governorate geometries, Aleppo filtering works, and no console/network errors were observed.

## Raster overlays connected to the unified map ? 2026-12-14

- Generated 24 seasonal MODIS NDVI grids, 24 CHIRPS Oct-Apr seasonal grids, and 168 CHIRPS calendar-month grids from already-local source data.
- The map now loads the selected season's NDVI or CHIRPS grid for the corresponding main theme; the monthly climate explorer loads the selected month's CHIRPS grid.
- Raster display derivatives total 216 transparent PNGs (~11.2 MB); direct source rasters/arrays were not modified.
- QA: all 216 manifest paths exist; manifest and sampled raster URLs return HTTP 200; app.js and extended.js pass Node syntax checks; JSON validation and git diff --check pass. Headless Edge QA verified the seasonal rainfall raster, theme switch to seasonal NDVI, monthly CHIRPS image for 2025-04, populated KPI cards, and Plotly chart; screenshot: `outputs/reports/unified_raster_overlay_qa.png`.
- Technical details and limitations: `docs/UNIFIED_RASTER_OVERLAYS_2026-12-14.md`; SHA-256 inventory: `web/assets/unified/rasters/checksums.csv`.

## Governorate-specific raster clipping ? 2026-12-14

- Main seasonal CHIRPS and MODIS NDVI overlays now use client-side transparent masks from the selected governorate geometry; All Syria restores the national grid. Monthly CHIRPS uses the same clipping in the extended explorer.
- Governorate selection zooms to the selected boundary. Async raster tokens prevent stale overlays; switching away from monthly mode clears its raster layer.
- Headless Edge QA: Al-Hasakeh seasonal mask produced a PNG with 957 opaque and 12,543 transparent pixels; April 2025 monthly CHIRPS also produced a governorate-masked PNG. Screenshot: `outputs/reports/unified_governorate_clipped_raster_qa.png`.
- This is a visualization mask only; no source rasters or scientific statistics were modified.


## Governorate raster-derived statistics ? 2026-12-14

- Added `web/assets/unified/governorate_raster_statistics.json`: 336 seasonal governorate records and 2,352 monthly CHIRPS RNL records derived from source arrays/rasters.
- Recomputed CHIRPS seasonal means agree with the existing monthly-COG summary to median absolute difference 0.00000192 mm (P95 0.00002481 mm); MODIS mean NDVI maximum absolute difference is 0.000000149.
- The unified app now shows governorate-specific CHIRPS cell-total range and MODIS NDVI P10?P90 when a governorate is selected. National summaries remain on the existing comparable indicator basis.
- Rebuild and methodology: `tools/audit/build_governorate_raster_statistics.py`; `docs/GOVERNORATE_RASTER_STATISTICS_2026-12-14.md`. Source data unchanged.


## Monthly CHIRPS RNL integration ? 2026-12-14

- The unified monthly climate module now uses the 2,352 raw-grid-derived CHIRPS daily RNL monthly records instead of the earlier monthly governorate summary field for rainfall totals. Monthly totals are calendar-month sums of daily values, spatially weighted by cosine(latitude).
- The national monthly total is recomputed from all valid grid-cell weighted sums and weights (not an unweighted average of governorate means). Governorate views show the local total and cell min?max range. MODIS monthly NDVI and valid-pixel share remain from the existing monthly indicator dataset.
- Fixed the monthly raster manifest adapter: monthly entries are path strings and share a single bounds object; the map layer now resolves that schema correctly before clipping to a selected governorate.
- Edge QA: Tartous, April 2025 returned 69.74 mm, CHIRPS cell range 29.4?161.8 mm, MODIS NDVI 0.556 and 99.8% valid MODIS share; no JavaScript errors.

- Additional Edge QA: the All Syria April 2025 monthly total is 23.7873 mm, calculated from all 7,428 valid CHIRPS cells using the same cosine(latitude) weights; this matches an independent recomputation from the 14 governorate weighted sums. The monthly chart, range card, selected-month details and Arabic labels update without JavaScript errors.


### Monthly anomaly timeline integration
- The unified explorer now includes the existing paired-valid monthly anomaly table (2,251 governorate-month records) in its central data adapter.
- Monthly z-scores use per-governorate calendar-month climatology across quality-screened 2001-2025 October-April observations (MODIS valid pixels >=90%; CHIRPS valid cells >=99%). The baseline is exploratory and full-period, not an independent fixed normal.
- Monthly view displays raw rainfall/NDVI values and their z-scores; the history chart compares rainfall and NDVI z-scores on a common scale. National z-scores are unweighted governorate means.
- Monthly selector now follows the selected winter season (October-April); selecting a month synchronizes the season selector.
- No original datasets were changed; no HTML pages were added; no commit, push, or publication was performed.

Browser QA: `tools/audit/qa_monthly_anomaly_integration.py` passed seven checks in Microsoft Edge headless, including 7-month seasonal filtering, both directions of month/season synchronization, Tartous February 2024 anomaly values against the source CSV, national unweighted governorate means, Arabic labels, and preservation of seasonal rainfall-event mode. No browser page or console errors. Evidence: `outputs/reports/unified_monthly_anomaly_timeline_qa.json` and `outputs/reports/unified_monthly_anomaly_timeline_qa.png`.


### Seasonal anomaly linkage
- Unified seasonal rainfall-event mode now includes the selected governorate's seasonal rainfall and NDVI z-scores, plus the historical seasonal anomaly chart.
- Seasonal z-scores are calculated from each winter's mean monthly anomaly and standardized against qualifying winters within that governorate; >=6 paired-valid months required. They are not averages of monthly z-scores.
- 336 source records are integrated; 306 have >=6 paired-valid months. No unweighted national seasonal z-score is fabricated.
- Tartous 2023-2024 browser check matched source values: precipitation z=0.109455; NDVI z=1.887706.


## National seasonal governorate comparison (2026-12-14)
- In the unified explorer's national (`All Syria`) view, the selected winter produces a paired 14-governorate bar comparison for seasonal precipitation and NDVI z-scores, with a ranked table and a governorate polygon map.
- Both indicators are displayed separately in the chart and popup. Map fill is rainfall seasonal z-score only; it is not a composite of rainfall and NDVI.
- Only governorate-season rows with >=6 paired-valid months and both z-scores available are compared. Baselines remain governorate-specific. The single-governorate view retains the 24-season historical profile.
- Edge browser QA: season 2023-2024 rendered 14 entries in each series and the ranked table; Arabic chart title and Tartous single-governorate profile (24 values per series) passed; no browser errors. Screenshot: `outputs/reports/unified_governorate_seasonal_comparison_qa.png`.


## Two-season governorate comparison (2026-12-14)
- Added a second seasonal selector to the existing unified explorer. It appears only for `All Syria` + `Daily rainfall events`; the single-governorate seasonal history remains unchanged.
- The comparison pairs governorate records by ADM1 code and requires >=6 paired-valid months and both seasonal z-scores in each selected season. It computes descriptive deltas as season B minus season A, separately for precipitation and NDVI, without recomputing or mixing the governorate-specific baselines.
- The map is colored by precipitation z-score delta only; NDVI delta is displayed separately in the grouped bar chart and governorate popups. The ranked table lists both deltas and both season values. These differences are descriptive, not statistical significance tests.
- Edge browser QA for 2023-2024 (A) versus 2022-23 (B): 11 governorates had paired qualifying records; both chart series rendered 11 values, the comparison table rendered 11 governorate rows, Arabic labels passed, and switching to Tartous restored its 24-season history. No browser errors.
- QA artifacts: `outputs/reports/unified_two_season_governorate_delta_qa.png` and `.json`.


## Unified explorer — seasonal LST linkage (2026-12-14)

The rain-events analysis view now includes seasonal MODIS daytime/nighttime LST. National view compares governorates and optional paired seasons; a selected governorate shows its day/night history. Strict-QA share and observation counts accompany every temperature value. LST is explicitly distinguished from 2-m air temperature. Browser QA passed for national 14-governorate view, Damascus seasonal values, Arabic toggle, and zero runtime/console errors. See `docs/UNIFIED_EXPLORER_EXTENDED_INTEGRATION_2026-12-14.md` and `outputs/reports/unified_lst_linkage_qa.png`.


## Unified explorer — synchronized thematic map (2026-12-14)

The main map's thematic color ramp, title and semantic low/high labels now follow the selected map topic in Arabic and English. Five themes are supported: CHIRPS rainfall, MODIS NDVI, rainfall anomaly z-score, daytime LST, and nighttime LST. Rainfall/NDVI retain their gridded display rasters; anomaly and LST are governorate-level choropleths, not gridded rasters. Changing the map topic clears active extended-analysis overlays to avoid stale layers. Edge QA passed all five topics, Arabic labels, monthly-raster removal on topic switch, selected governorate/season and zero browser errors. See `docs/UNIFIED_EXPLORER_EXTENDED_INTEGRATION_2026-12-14.md`.


## Unified explorer — governorate profile table (2026-12-14)

Added a synchronized profile table beneath the KPI cards. National view lists 14 governorates; a governorate selection filters it to one row. It includes seasonal CHIRPS rainfall, MODIS NDVI, paired valid months, source coverage shares, per-governorate seasonal z-scores, daytime/nighttime strict-QA LST and QA shares. No national z-score is inferred by averaging governorate z-scores. Edge QA passed national and Damascus views, Arabic labels and zero browser errors. See `docs/UNIFIED_EXPLORER_EXTENDED_INTEGRATION_2026-12-14.md`.


## Unified explorer — interactive governorate comparison (2026-12-14)

National governorate profile rows now support mouse and keyboard selection, synchronizing the selected governorate and map zoom with the rest of the application. A selected governorate reveals a second-governorate comparison for the same winter season across rainfall, NDVI, seasonal z-scores, daytime/nighttime LST and B-minus-A differences. Arabic labels are supported. Edge QA passed click-through, comparison-target change, season change and Arabic rendering with zero browser errors. Unqualified seasonal anomaly values remain unavailable rather than imputed. See `docs/UNIFIED_EXPLORER_EXTENDED_INTEGRATION_2026-12-14.md`.


The selected governorate profile now supports pairwise winter-season comparison against any other season in the 24-season dataset, with six consistent indicators and comparison-minus-selected differences. The existing historical chart remains available for full temporal context. Arabic UI and Edge QA passed with zero browser errors. See the unified explorer integration report and `outputs/reports/unified_governorate_season_comparison_qa.png`.


Seasonal change-map mode is now integrated in the unified governorate profile. It maps selected-minus-comparison differences for six indicators across all 14 governorates, with red/neutral/green symbology, synchronized metric/season controls, informative polygon popups and a clear caveat that values are governorate summaries rather than pixel-level raster differences. Edge QA passed, including map restore and Arabic labels, with zero browser errors. QA image: `outputs/reports/unified_seasonal_change_map_qa.png`.


The seasonal change-map workflow now includes a 14-governorate ranking for the active metric and season pair, with clickable rows that open a governorate profile and a UTF-8 CSV export containing both season values and their difference. Ranking updates with metric/season changes. Edge QA passed, including CSV download and Arabic UI, with zero browser errors. Example exported test file: `outputs/reports/syria_governorate_change_ranking_rain_2024-2025_vs_2023-2024.csv`.


The selected governorate profile now includes descriptive linear seasonal trends for six indicators (CHIRPS rainfall, MODIS NDVI, seasonal rainfall/NDVI anomaly Z-scores, and daytime/nighttime MODIS LST), with valid-season counts, slope/year, fitted change, R² and first/last values, plus UTF-8 CSV export. Missing values are excluded per indicator; anomaly Z-series have fewer qualifying seasons. The UI explicitly cautions that OLS/R² are descriptive and do not establish statistical significance or causality. Edge QA and CSV download passed with zero browser errors.


The all-Syria profile now includes a national governorate trend ranking and trend-map mode for six indicators. It fits each governorate independently, ranks all 14 by slope, supports metric switching, clickable rows to open governorate profiles, map popups with slope/R²/valid seasons/first-last values, and UTF-8 CSV export. Trend map is governorate-summary, not pixel-level. OLS/R² are descriptive, not significance or causal evidence. Edge QA passed for all 14 rows, metric switching, CSV, row navigation, Arabic labels and map popup; zero browser errors.


A shared seasonal time slider/playback is now available above the unified map. It spans 24 winters (2001–2002 to 2024–2025); slider and play/pause update the shared season across map, raster, indicators, profile and chart. Manual filter changes stop playback. Arabic/English and responsive mobile layout included. Edge QA passed for first/middle/final seasons, playback/pause, vegetation raster and Arabic labels with zero browser errors.

## Synchronized seasonal map atlas (2026-12-14)

Added a three-panel map atlas inside the unified `web/index.html` application; no standalone page was created.

- CHIRPS v3 daily RNL wet-season total: seasonal gridded raster, displayed in mm.
- MODIS winter median NDVI: seasonal gridded raster, using the existing VALID_COUNT transparency mask.
- Daytime MODIS land-surface temperature: governorate-level strict-QA mean choropleth (not a gridded LST raster). The UI explicitly identifies this distinction and the °C unit.
- All three views follow the shared season and governorate selectors and the seasonal playback slider. Selecting a governorate from any atlas map selects it in the main profile and zooms all atlas maps to its boundary. Raster panels use the existing governorate display mask; source rasters and analytical summaries are not modified.
- A synchronized selected-governorate chart displays CHIRPS seasonal rainfall and NDVI on separate y-axes. The chart prompts the user to select a governorate when All Syria is selected; it does not invent a national mean by averaging governorate summaries.
- Arabic/English titles and notes are included. No raw monthly MODIS NDVI or LST raster was created.

QA: Edge headless runtime smoke test passed all 8 checks: three Leaflet maps initialized; season changed to 2023-2024; governorate changed to SY02; two atlas raster overlays remained active; RTL mode and Arabic Unicode labels worked; dual-axis chart rendered; no dataset-load error. See `outputs/reports/unified_synchronized_atlas_qa.json`. `node --check web/assets/unified/app.js`, manifest JSON validation, and `git diff --check` passed.

Scope: display-only integration. No original source rasters, statistical datasets, or upstream analysis outputs were changed. No files were moved/deleted, no Git commit/push was made, and nothing was deployed.

## Monthly CHIRPS wet-season playback (2026-12-14)

Added a second time mode to the existing shared timeline and unified atlas; no separate HTML application was created.

- 168 monthly CHIRPS v3 RNL raster maps across 24 wet seasons, with seven months per season (October–April), spanning 2001-10 to 2025-04.
- Important coverage limit: May–September are not present in this monthly raster package. The slider and chart therefore represent the 168 available wet-season months, not 168 consecutive calendar months or a complete year-round monthly record. The chart uses calendar-date x coordinates so the May–September gaps remain visible.
- Monthly map uses the CHIRPS monthly PNG from the manifest, with the existing governorate display mask. Selecting a governorate also updates its 168-point monthly rainfall history.
- National monthly values are recomputed from the underlying monthly raster-statistics accumulators (`weighted_cell_total_sum_mm / cosine_weight_sum` summed across governorates), not from an unweighted mean of governorate summaries. Governorate values use the corresponding area-weighted grid statistic.
- Monthly mode intentionally shows the rainfall map only. MODIS NDVI and MODIS LST remain seasonal products and are hidden, rather than being presented as if monthly rasters existed. Returning to seasonal mode restores the three seasonal maps and clears the monthly raster overlay.
- Playback, pause, slider navigation, governorate masking, and Arabic RTL labels are supported.

QA: 168 manifest entries; 2,352 governorate-month statistics (14 governorates × 168 months); all 168 referenced PNG files exist. Edge headless runtime tests passed 15/15 checks, including latest/earliest monthly raster loading, governorate masking, 168-point chart, playback/pause, Arabic RTL, and restoration of seasonal mode. See `outputs/reports/unified_monthly_rainfall_qa.json` and visual capture `outputs/reports/unified_monthly_rainfall_atlas.png`. `node --check web/assets/unified/app.js` and `git diff --check` passed.

No original source rasters or analytical statistics were changed. No files were moved/deleted except temporary QA harness files; no Git commit/push or deployment was performed.

## National season-to-season comparison (2026-12-14)

Added a national comparison panel inside the existing unified application; no new HTML page or separate analytical workflow was created.

- The national view now allows the user to compare the currently selected winter with any of the other 23 available winters, and select one of six indicators: CHIRPS seasonal rainfall, MODIS NDVI, seasonal rainfall z-score, seasonal NDVI z-score, daytime LST, or nighttime LST.
- The comparison map colors all 14 governorates using the selected-season value minus the comparison-season value (A-B): red is negative/decrease, green is positive/increase, and gray represents unavailable paired data. The legend and map popups update with the selected indicator and season pair.
- A sortable-by-value governorate table lists both season values and A-B difference. Clicking a row selects that governorate and opens its existing profile, including its local season comparison and change-map controls.
- CSV export is available. For daytime/nighttime LST, the comparison table and CSV also include strict-QA share for both seasons. LST remains land-surface temperature, not 2-m air temperature; strict-QA coverage varies by governorate and must be considered when interpreting the mean.
- Missing pairs remain missing; they are not converted to zero and no national anomaly is manufactured by averaging governorate z-scores. The map is a governorate-summary comparison, not a pixel-by-pixel raster subtraction.

Illustrative QA pair: 2024?2025 minus 2023?2024. CHIRPS rainfall and NDVI differences are negative in all 14 governorates. Seasonal rainfall and NDVI z-score differences are available for 12/14 governorates and are negative in those valid pairs. Daytime LST has 14 pairs (13 negative, one small positive); nighttime LST has 14 negative pairs. This is a descriptive two-season comparison, not by itself a drought classification or causal explanation.

QA: 336 source records (14 governorates ? 24 seasons) checked without modification. Edge runtime checks passed 13/13, including all 14 map features and comparison rows, season/metric switching, Arabic RTL and popup labels, CSV export including LST QA fields, and selecting a governorate from the table. No browser errors. See `outputs/reports/unified_national_season_comparison_qa.json` and `outputs/reports/unified_national_season_comparison.png`. `node --check web/assets/unified/app.js` and `git diff --check` passed.

No original datasets or rasters were modified. No file moves/deletions, Git commit/push, or deployment were performed.

## Synchronized seasonal atlas and 24-winter playback (2026-12-14)

Extended the existing unified web application; no standalone analysis page was added.

- The seasonal atlas now contains four synchronized governorate maps: CHIRPS seasonal rainfall raster, MODIS winter NDVI raster, daytime MODIS land-surface temperature governorate summaries, and seasonal rainfall anomaly z-score governorate choropleth.
- The rainfall-anomaly map uses the existing `precipitation_seasonal_zscore` indicator. Its fixed symmetric display ramp is ?2.5 (red/drier) through 0 (neutral) to +2.5 (green/wetter); grey means no valid value. This is a governorate-level summary, not a gridded anomaly raster. The z-score baseline is each governorate's own qualifying-winter baseline, not a separate fixed climate-normal period.
- The shared 24-winter timeline and playback update the selected season, four map views, governorate profile, and historical chart together. The chart now shows CHIRPS rainfall (mm), MODIS NDVI, and rainfall seasonal anomaly Z on separate axes, with a marker on the currently selected winter.
- The monthly CHIRPS mode remains separate: it shows only the monthly rainfall map because NDVI and LST grids are not monthly products in this local package. Switching back to seasonal mode restores all four maps.
- Seasonal rainfall anomaly values are present for 306 of 336 governorate-season records (91.07%); missing values remain grey and are not imputed.

QA: Edge browser runtime checks passed 14/14. Verified four atlas maps, 14 governorate anomaly features, fixed symmetric legend, all 24 winter frames (2001?2002 to 2024?2025), changing anomaly colors across seasons, selected-season chart marker, three chart traces, governorate selection, Arabic RTL, monthly/seasonal mode switching, playback advance/pause, and zero browser errors. Screenshot: `outputs/reports/unified_seasonal_playback_atlas.png` (1600?1500). QA record: `outputs/reports/unified_seasonal_playback_qa.json`.

No original source rasters or indicator datasets were modified. No file moves/deletions, Git commit/push, or deployment were performed.

## National seasonal governorate anomaly matrix and drought ranking (2026-12-14)

Added to the existing national governorate trend panel in `web/index.html`; no standalone HTML analysis page was created.

- A 14-governorate ? 24-winter heatmap shows rainfall seasonal anomaly Z-score or NDVI seasonal anomaly Z-score. Rows are governorates; columns are winters from 2001?2002 through 2024?2025.
- Both metrics use the existing governorate-specific seasonal z-score series and a fixed symmetric display scale of ?2.5 to +2.5. Values outside this range are clipped for colour display only; hover shows the original value. Missing values are explicitly grey.
- Selecting a winter produces a ranked table of valid governorates. Rank 1 is the lowest (most negative) anomaly, interpreted as driest / weakest vegetation relative to that governorate's own baseline. The table excludes unavailable values, shows valid coverage, and its rows open the corresponding governorate profile.
- The matrix can switch between rainfall and NDVI anomaly. The selected-season ranking updates accordingly. A second chart traces all 14 governorates? rank across the 24 winters, with rank 1 at the top, so rank changes can be followed over time. Arabic RTL is supported.
- Coverage: rainfall seasonal anomaly 306/336 records (91.07%); NDVI seasonal anomaly 306/336 (91.07%). Per-winter valid rainfall anomaly coverage ranges from 11 to 14 governorates. Missing values are not imputed.
- Exploratory reading of the current catalogue: Quneitra is rank 1 (most negative rainfall seasonal Z-score) in 4 of the 24 winters; Al-Hasakeh appears in the bottom three in 8 winters. These are relative departures from each governorate?s own baseline, not absolute rainfall rankings or a national drought declaration.
- Interpretation caution: each governorate's Z-score is relative to its own qualifying-winter baseline; it is not a shared national climate-normal baseline and is not a gridded rainfall anomaly. Cross-governorate ranks compare relative departures, not absolute rainfall totals.

QA: Edge browser checks passed 14/14. Verified 14 ? 24 heatmap dimensions, 306 valid rainfall anomaly cells, 30 grey missing cells, fixed symmetric display scale, season selector and sorted valid-only ranking, metric switching to NDVI anomaly, clickable governorate rows, Arabic RTL, and zero browser runtime errors. QA record: `outputs/reports/unified_national_seasonal_matrix_qa.json`.

No original source data were modified. No file moves/deletions, Git commit/push, or deployment were performed.

- 2026-12-15: National seasonal anomaly heatmap cells now act as combined governorate/season selectors. Static checks 9/9; JavaScript syntax and diff whitespace checks pass. Browser runtime QA remains pending. Details: `outputs/reports/unified_national_matrix_cell_click_qa.json`.

## 2026-12-15 — بدء سجل المجموعات التحليلية
أُنشئ `catalog/analysis_group_register.csv` و`catalog/analysis_group_file_links.csv` و`catalog/ANALYSIS_GROUP_REGISTER_AR.md` لتوثيق كل مجموعة بالتسلسل: الملف ← الكيان ← البيانات المتوفرة ← التحليل المنجز ← النواقص ← الخطوة التالية. المجموعة التجريبية الأولى CHIRPS v3 Daily RNL؛ حالة السجل `PARTIALLY_REVIEWED` لأن بيانات المصدر موثقة لكن lineage على مستوى كل منتج يحتاج استكمالاً. تحقق وجود 22 مساراً مسجلاً وعدم وجود مسارات مفقودة. لم تُنقل أو تُحذف أو تُعدل أي بيانات مصدرية، ولم يُمس `national_database/`.


## CHIRPS v3 RNL × MODIS NDVI isolated reconstruction (2026-12-15)

- Rebuilt 713,088 cell-season-event metric rows and the 7,428-cell ADM1 lookup in `outputs/work/chirps_v3_rnl_rebuild_20261215/`; the large event catalogue was deliberately omitted.
- Reconstructed the 24-season MODIS/WorldCover NDVI panel (536,381 rows) and rainfall–NDVI panel (2,145,524 rows) using both existing MODIS tiles per season. Boundary-normalized valid MODIS coverage within COD-AB and CHIRPS footprints: 99.43–99.49%; historical Natural Earth coverage normalized on its own boundary is 99.42–99.49%. Raw rectangular-extent percentages are not directly comparable.
- Calculated 160 two-way fixed-effect partial-rank associations, 7,425 cellwise temporal records (7,420 complete 24-season series), governorate summaries, and two map figures. Primary all-pixel associations are small and attenuate toward zero after controlling seasonal rainfall; no causal interpretation is supported.
- National aggregates match retained outputs to numerical precision (maximum absolute difference ~1.14e-13). The workspace register now links the isolated products and scripts; `verify_analysis_group_register.py` passes (86 links; five intentionally missing paths, including the omitted event catalogue).
- Scientific review and explicit promotion decision remain pending. No production output was overwritten; no original data, `national_database/`, or deployment/Git history was modified.

## CHIRPS v3 RNL × MODIS NDVI final QA (2026-12-15)

- Audited uniqueness and dimensions of the isolated rainfall, NDVI and joined panels; all analysis keys are unique.
- Confirmed current all-pixel panel: 178,116 cell-season pairs / 7,425 cells / 24 seasons; MODIS valid coverage 99.43–99.49% after boundary normalization; historical Natural Earth coverage is 99.42–99.49%. The earlier retained panel has different support and is documented as a historical run.
- Rechecked the five primary fixed-effect partial-rank coefficients, cellwise correlations, land-cover estimates and both figures. A 100-versus-1,000-iteration check showed no material coefficient change; mean-event-duration residualization has a tiny numerical tolerance plateau, recorded in the analysis note.
- Cellwise summaries use 7,420 eligible cells; five cells have fewer than 18 paired seasons. Damascus remains a five-cell governorate sample.
- No production promotion, data deletion/move, source-data modification, Git commit/push or deployment. Overall group status remains `PARTIALLY_REVIEWED` pending legacy lineage review and a separate promotion decision.
- Detailed results: `docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md`; isolated files: `outputs/work/chirps_v3_rnl_rebuild_20261215/`.

## Precipitation cross-product group (2026-12-15)

- Registered `precipitation_cross_product_validation` as the second analysis group, separate from the canonical CHIRPS daily source group.
- Linked 180 existing output/figure files (119.5 MB), 76 NASA POWER/MERRA-2 JSON point responses, 50 candidate analysis scripts and 25 related test files, plus source manifests and documentation. These are catalogued associations; candidate script links are not asserted as unique producers.
- The initial manifest listed 15 monthly V07B HDF5 granules; all 15 were subsequently restored and SHA-256 verified. The longer 168-month comparison remains blocked by 153 missing IMERG granules and the absence of the 168 CHIRPS monthly GeoTIFF inputs in the canonical processed folder.
- NASA POWER/MERRA-2 has 76 local point JSON responses (PRECTOTCORR, mm/day); exact request manifest and license/attribution follow-up remain open. It is not a full native grid or station dataset.
- The 24 targeted IMERG test modules passed: 93 passed, 1 third-party deprecation warning. Pytest plugin autoload was disabled because the optional langsmith plugin fails to import `requests_toolbelt.adapters.ssl` in this environment.
- Group status: `PARTIALLY_REVIEWED`. No output was moved/deleted/overwritten/promoted; no Git commit/push or deployment.
- Detailed record: `docs/PRECIPITATION_CROSS_PRODUCT_GROUP_REVIEW.md`.

## IMERG source granule recovery (2026-12-15)

- Restored all 15 monthly GPM IMERG Final V07B HDF5 files from the exact URLs in `outputs/reports/imerg_v07b_download_manifest.json` into `data/external/gpm_imerg_final_v07b/`.
- All 15/15 files match both recorded byte sizes and SHA-256 digests; total raw-data size is 276,327,618 bytes. All 15 HDF5 files opened successfully; each contains `Grid/precipitation` with shape `(1, 3600, 1800)`, float32, mm/hr, and expected global 0.1-degree lon/lat coordinates and monthly time bounds.
- Updated the source-folder README, `catalog/datasets.csv`, `catalog/dataset_source_details.csv`, analysis-group register and per-file links. Recovery report: `outputs/work/imerg_recovery_20261215/recovery_report.json`.
- Reproduction blocker discovered: `src/analyze_chirps_imerg_native_grid.py` expects monthly CHIRPS GeoTIFFs in `data/processed/chirps_codab_monthly/`, but that folder and its `CHIRPS_YYYY-MM.tif` inputs are absent. Do not run this script against `outputs/reports/`; first derive/locate the CHIRPS monthly inputs in an isolated work directory and test one month.
- Group status remains `PARTIALLY_REVIEWED`: raw IMERG recovery is complete, but analysis reproduction and NASA POWER request provenance remain open. No existing report outputs were overwritten or promoted.

## IMERG native-grid isolated reproduction (2026-12-15)

- Recreated the 15 monthly CHIRPS v3.0 input rasters from the official global COGs, clipped to Syria ADM0, in `outputs/work/imerg_recovery_20261215/chirps_monthly_inputs/`. Each month has 7,428 valid cells. The canonical `data/processed/chirps_codab_monthly/` folder remains untouched and still contains only its README.
- Ran an isolated copy of `src/analyze_chirps_imerg_native_grid.py`, redirecting all outputs to `outputs/work/imerg_recovery_20261215/`. All 15 months produced 1,788 full-support native IMERG cells each (26,820 cell-months).
- Compared the new panel with the retained native-grid panel: all 26,820 keyed rows and tested numeric fields match exactly; monthly and cell summary products match within 1e-6. Monthly Pearson differences are at floating-point noise (<4e-16).
- This confirms reproducibility of the native 0.1-degree comparison only. The other IMERG/MERRA-2 products remain to be reviewed individually for producer lineage and methods.
- No production reports, source data, or canonical CHIRPS processed folders were overwritten or promoted. Group status remains `PARTIALLY_REVIEWED`.
- Full work record: `outputs/work/imerg_recovery_20261215/README_AR.md`.


## Full repository and national database audit (2026-12-15)

- Refreshed file inventory: **2,670 files / 2.54 GB (2.37 GiB)** with SHA-256 for every inventoried file; **111 exact-duplicate groups / 222 file instances**. Backups and partial downloads are excluded from the canonical inventory. No files were moved or deleted.
- Refreshed product catalog: **835 products**; 173 have direct static file references, 662 have directory-only references, and no active product is unmapped; 86 isolated `outputs/work/` intermediates were excluded from this product index. 737 remain unclassified current-or-legacy; 8 are explicitly deprecated; the current Sentinel-2 validation families and atlas products remain separately identified. Script data links: 817 rows / 28 unresolved paths; 338 Python scripts, 79 without static path references and 2 encoding warnings. Candidate links are not proof of execution.
- Web audit: **317 local references, zero missing**. The lineage index contains 228 unique web assets: 72 exact-hash matches to canonical candidates, 7 with candidate sources requiring provenance review, and 152 present assets without a same-basename output candidate (possibly web-native or linked through a different source path).
- Dataset registry: 22 dataset families; 457 data files have a registry mapping and source URL/license terms; the static processing graph has 406 candidate links across 20 datasets. Nine source folders are empty or manifest-only. A recorded URL does not by itself prove that local source granules, request parameters, CRS or acquisition lineage are complete.
- Analysis-group register: two groups, both `PARTIALLY_REVIEWED`; 581 file links; all required chain fields and existing paths resolve; five expected missing intermediates remain. Neither group is promoted to `REVIEWED`.
- PostgreSQL/PostGIS audit: PostgreSQL 17.9 / PostGIS 3.7.0; database size about 576 MB; 480,702 observations, 116,928 WaPOR administrative monthly statistics, 909 spatial units, 1,387 source assets, 1,352 processing runs, 14 ADM1, 62 ADM2, 272 ADM3, and 2,406 grid/admin weights. The database and WaPOR raster workspace remain outside Git.
- Fixed the local PostgreSQL port mismatch: the documented/API port is now 55440. Read-only API health, WaPOR administrative series and the static UI were smoke-tested; all four WaPOR integration tests passed with services running.
- GitHub Actions initially found a syntax error in a one-off GIF patcher incorrectly placed in `src/`; that patcher was removed. `python -m compileall -q src web tools national_database` passes locally; GitHub Actions Project QA run `49528404655` also passed after cleanup commit `87122d44d55621f3d939f6dd227632eba84ba56d`.
- Software tests: **290 passed** in the full suite; four live integration tests were skipped when services were off and then passed **4/4** when PostgreSQL/API/UI were running. One third-party `dateutil` deprecation warning remains.
- Backup risk: only the C: drive is available in the inspected workstation context and it had about 7.4 GB free. No independent backup of the PostgreSQL cluster and WaPOR archive was verified. Do not treat GitHub or the public Hugging Face Space as a database backup.
- Hugging Face account `samara12s` had no existing repositories; a public Static Space `samara12s/syria-from-space` is now created and running. It contains 531 web files (~160.08 MB); the static `index.html` returned HTTP 200. No raw external data or live database was uploaded.
- GitHub Pages deploy run `49527316326` completed successfully; the published page and Hugging Face static Space both returned HTTP 200.
- The initial GitHub release commit `a09faaf8e91b239cbadaa40706c9119d7f4838cc` added 708 files (~129.2 MB). A broken one-off patcher was then removed from `src/`; the refreshed release manifest now lists the current public payload (706 files, excluding the manifest itself). Untracked root-level inspection/patch/QA scripts and two local web QA harnesses remain local pending classification.
- A preliminary current-tree secret scan found no `.env`, private-key or obvious token-like files/patterns. This is not a full historical Git-secret audit.

### Immediate priorities

1. Create and verify an independent backup of PostgreSQL plus the WaPOR raster workspace before any cleanup or data movement.
2. Resolve the 662 directory-only product links and classify the 737 unclassified products into current, legacy, QA, archive or discard-candidate without deleting anything.
3. Decide whether to restore or formally deprecate the nine empty/manifest-only source folders.
4. Recover the 153 missing IMERG months and the 168 CHIRPS monthly inputs only if the long-period cross-product analysis is still required.
5. The audited code/catalog/portal release is now on GitHub and the curated static web demo is live on Hugging Face. Keep raw source archives and database files out of public repositories.

## فرز الاحتفاظ والأرشفة — 15 ديسمبر 2026

- أُنشئ `catalog/product_retention_triage.csv` لكل المنتجات الـ835، و`catalog/root_script_retention_triage.csv` لكل سكربتات الجذر الـ92 غير المتتبعة.
- أُنشئ `catalog/duplicate_file_triage.csv` لمجموعات التطابق الثنائي. 88 مجموعة تبدو نسخ نشر مقصودة بين outputs وweb/assets؛ 15 مجموعة تتطلب مراجعة تخطيط مصدر؛ 4 نسخ مساحة عمل/استعادة؛ و4 مجموعات مراجعة يدوية.
- الحجم النظري الأقصى القابل للاسترداد من إزالة نسخة مكررة من كل مجموعة يقارب 64.26 MB؛ لم يُحذف أو يُنقل أي ملف.
- فحصت البصمات والمسارات: 835/835 منتجاً و92/92 سكربتاً موجودة وبصماتها مطابقة للفهرس.
- القرار: لا تنظيف فعلي قبل نسخة احتياطية مستقلة واختبار الاستعادة، ثم مراجعة المستهلكين والمنتجات حسب الموضوع.

- جرى تحسين فرز سكربتات الجذر بالاستناد إلى أنماط الأسماء وسجل المراجع: 49 QA/فحص، 25 مرشح إعادة إنتاج، 17 تعديل لمرة واحدة، وواحد غير محسوم. 43 تصنيفاً منخفض الثقة ويتطلب فحص الكود؛ لا توجد عمليات أرشفة أو حذف.
- من المنتجات الـ550 التي تحتاج مراجعة قيمة: 299 هطول/مناخ، 65 غير مصنفة، 48 جغرافيا إدارية، 36 زراعة/بؤر، 29 LST، 28 تحليل متكامل، 17 جفاف/شذوذ، 15 غطاء نباتي، و13 تضاريس.

## ????? ????? 15 ?????? 2026 ? ?????? ???????? ??????? ?????? ???????

### ????? ???????? ??????? ?????????? ??? Hugging Face
- ?? ?????? Hugging Face ????? ??? ???????? ???? ??????? ????? ?? ?????? ??? ?????.
- ????? `syria_national_dev`: 42 ??????? 480,702 ??? ???? 116,928 ??? WaPOR ?????/????? ?19 ?????? ???????? ?????? ???????? ???30 ???? validated ??? ???? ???? ??? ??????.
- ????? ????? `pg_dump` ???? 48,436,481 ????? ?? ??? global roles? ?????? ??????? TOC? ???? SHA-256 ?????? ?????? ?????????.
- ????? ??????? ??? ?????? Hugging Face ????? ??? `backups/postgresql/`? ?? ????? ????? ????? ???????? ?? Hugging Face ??? ????. ???? SHA-256 ?????? ???????? ?????? ?? ?????? ???????.
- ??????? ??????? ??????? ??? ????? ????? ??????: 42 ??????? 480,702 ??? ???? ?19 ?????? ???????? ?? ????? ????? ???????? ?????? ???? PostgreSQL. ?? ????? ?? ??????? ??? ????? ??????? ???????.
- ??? ???? ?????? ????? ????????? ????? ???? ????? ?? ???? PostgreSQL? ???? ???????? ?????? globals ?? ???????.

### ?????? ?????? ?????? ???????
- ??????: 299 ??????? ??????? ????? 137.6 MB.
- ??????? ???299 ??????? ???????? ?????? SHA-256 ????? ??? ??????? 299/299.
- 143 ?????? ??? ???? ?????/????? ????? ????? ???? 41 ??????? ??????? ?? Git.
- 124 ?????? ??? ?????? ??? ??? ??? ???? ????? ?????? ?32 ?????? ??? ????? ????? ??? ?????.
- ???? ???????? ??????? ??????? ??????? ??????? ???? ??????? ?? ????? ???? ?? ????? ?? ????? ?? ?????? ?? ????.
- ????? ????????: `catalog/precip_climate_product_lineage_20261215.csv`.
- ????? ????????: `docs/PRECIP_CLIMATE_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`.

## ????? ????? ???????? ???????? ???????? ? 15 ?????? 2026

### Hugging Face ?????? ??????????
- ?? ?????? ???????? Hugging Face ?????? ????? ????? ????????? ?? ???? ??? ????? ????? ???? ???????.
- ?????? ??????? `samara12s/syria-from-space-full-project` ???? ?????? ??? 6,899 ????? ??? ?????. ???????? ??? 168 ??? CHIRPS ?????? ?168 ??? GPM IMERG Final V07B? ??????? 3,117,190,281 bytes. ?????? ????? ?????? Git blob ??CHIRPS (168/168)? ??????? SHA-256 ?????? IMERG (168/168).
- ?????? ????? ???????? `samara12s/syria-national-environmental-database` ???. ????? ??? ????? PostgreSQL ???? 48,436,481 bytes? ???? globals ???? 672 bytes? ?TOC? ?SHA-256? ?????? ???????. ?????? ????????? ??? ????? ????? ???: 42 ??????? 480,702 ??? observation? 116,928 ??? WaPOR ?????/????? 19 ?????? ???????? ??? ???? ???? ??? ??????. ????? ???????? ????? ??????? ????? ??? ??????? ????? ??????? ?? ??????.

### ????? ????? CHIRPS?IMERG
- ???? ????? `src/analyze_chirps_imerg_full_period_native_grid.py` ?? ????? ??? ?????? `outputs/work/chirps_imerg_reproduction_20261215/`.
- ?????? 2001-10 ??? 2025-04? 168 ????? ?????? (???????????? ???)? ?24 ??????? ?1,788 ????? ?300,384 ??? ????????.
- ???? JSON? ???????? ??????? (168?12)? ???????? ???????? (24?8)? ????? ??????? ???????? (1,788?6) ?????? ?????? ?? ??????? ???????? ???? ??? ???? ???.
- ??????? ????? ??? ?????? ????? ?????? ?????? ????? ?? ??????.
- ???????: `docs/CHIRPS_IMERG_REPRODUCIBILITY_AUDIT_AR_2026-12-15.md`.

### ???? WaPOR ???????
- ????? WaPOR ???? 1,008 ??? dekadal ?????? ?? AETI/E/I/T ???? ???? ???? ?????? 2,786,672,444 bytes? ?336 ?????? ?????? ?????? ???? 1,833,481,648 bytes.
- ????? ?????? 1,344 ????? ???? 4,620,154,092 bytes. ?? ???? ?? ???? ?? ???????? ??????? ??????? ?? ?? ?????? Hugging Face ??????? (0/1,344).
- ????? ???????? ?? ???? ????? ??116,928 ??? WaPOR ?????/????? ??? ?? ??????? ????? SHA-256 ??????? GCS ?????? ???????. ??????? ?????? ???? ?? ???????? ??????? ????? ????? HTTP 200? ??? ???? ??????? ?????? ??????? ?? ??????? ??????.
- ??????: `MISSING_LOCAL_ASSETS / RECOVERABLE_FROM_SOURCE`. ?? ?????? ??????? ?? ??????? ???????? ????? ?? ????????. ?? ???? ??????? 4.62 GB ???? ????? ??? ?????? ????? ??????? ???? ????? ??? Hugging Face.
- ???????: `docs/WAPOR_ARCHIVE_RECOVERY_AUDIT_AR_2026-12-15.md`? ???? ??????: `catalog/wapor_missing_asset_recovery_20261215.csv`.

### GitHub
- ??? ??? ????? ??????? ?????? ??????? ??? ??? `main`? ??? ??? ?????? ??????? ???????? ??? ?????? Hugging Face ????? ??????? ?? ??????.
- ????? ??? Project QA ????? Python ???????????? ???? GitHub Actions ?????? ???????. ???? ????? ????? ??? ???????? ???? GitHub ????? ??? ??? ?????? ???????? ?? ???? ???? ????? ?? ?? ????? ????? ??????? ?????.

## ???? ????? ????? ? ??? ??????? CHIRPS/IMERG? 15 ?????? 2026

- آخر جرد شامل: **3,049 ملفاً / 5,606,425,062 bytes (5.61 GB؛ 5.22 GiB)**، مع SHA-256 لكل ملف. مجلد `data/` يحتوي 810 ملفات بحجم 3,845,725,905 bytes؛ منها 168 ملف CHIRPS و168 ملف IMERG تمت استعادتها والتحقق منها سابقاً.
- التطابقات الدقيقة: **129 مجموعة / 258 ملفاً**. التوفير النظري الأقصى بحذف نسخة زائدة واحدة من كل مجموعة هو **68,188,314 bytes (~68.19 MB)**؛ لم يُحذف أو يُنقل أي ملف. توجد نسخ نشر مقصودة بين `outputs/` و`web/assets/` يجب عدم حذفها آلياً.
- سكربتات الجذر الـ92 أصبحت مصنفة حسب المحتوى في ست مجموعات مراجعة؛ لم تُرفع السكربتات غير المتتبعة ولم تُحذف. تقارير المراجعة وسجلاتها ضمن `docs/ROOT_*_REVIEW*` و`catalog/root_*_review*`.

- ??????? ??????? SHA-256: **129 ?????? / 258 ????**. ????? ?????? ?????? ?????? ????????? ?? ????? ???? ????? ?? ?? ??????: **65,214,234 bytes (~65.21 MB)**. ??? ??? ????? ??? ???? ????? ??????? ?? ????? ????? ?? ?????.
- ???????? ??????? ??? ???????? ?? Git: **103**? ???? 92 ????? Python ?? ?????? ????? QA ?? web ???? backend.txt ????. ????? ??????? ????? ?? ???? 49 QA/???? ?25 ????? ?????? ?17 ????? ???? ?????? ????? ?????? ?????? ?? ????? ?? ?????? ??? ?????? ?????.
- ???? 8 ??????? ??? ?????? ?????? ??????? ????/?????? ????? ?? ??? `catalog/untracked_writer_script_review_20261215.csv`? ??????? `UNREVIEWED_CONTENT`? ?? ?????? ?????? ????? ???.
- ????? ??? ????? ??????? ???????? ??? ?????? ???? ???? ??????? ??????? ?? 111 ??? 119. ?? ???? ??? ???? ????? ???? ?? ????? ????????? ????? ??? ???? ??????.

## ????? ????? ??? ??? ????? ????? ??????? ? 15 ?????? 2026

?? ??? ?????? ?????? ???? ???? ???? ??? ??????? ??????? ????? ??? ???? TEMP ???????:

- `C:\Users\fahad\AppData\Local\SyriaNationalData\national_database_v0_1`: 70 ?????? 58,990,060 bytes? ??? ???? ????? GeoTIFF/HDF5.
- ?????? WaPOR ???? `reports/` ????? ?? ????????.
- ????? ??????? ??????? `C:\Users\fahad\AppData\Local\Temp\sfs_chirps3_pentad_validation\esa_cci_soil_moisture_syria_national_2001_2024`: 603 ?????? 646,619,943 bytes? ??? ???? ????? raster/HDF5. ???? `wapor_v3_aeti_monthly_2018_2024` ????? 163 ??? ????? (CSV/JSON/PNG/PY)? ???? ?????? ??????.
- ??????? ??? ????? 4.568 GB ?? ??? 13 ?????? ???? ???? ????? ?????? ??????. ?? ????? `national_database/docs/DATA_STORAGE_AND_RECOVERY.md` ?????? WaPOR ???? ????????? ?????? ???.

## Root script content review — 2026-12-15

- Completed a static content/AST review of all 92 previously untracked Python scripts in the repository root. All 92 parse successfully. This is not a runtime or scientific-validation result.
- Preliminary content groups: 36 inspection/exploration tools, 15 QA/test scripts, 18 one-off maintenance/patch scripts, 21 analytical/output scripts, and 2 data-download scripts.
- Added `catalog/root_script_content_review_20261215.csv` and `docs/ROOT_SCRIPT_CONTENT_REVIEW_AR_2026-12-15.md`. Per-script SHA-256, size, line count, syntax result, I/O operation signatures and recommended disposition are recorded.
- No root scripts were executed, moved, deleted, committed or uploaded. The 92 files remain untracked pending workflow-level lineage and reproduction review. The detailed static artifacts remain under ignored `outputs/work/root_script_content_audit_20261215/`.
- Next: trace the 21 analytical candidates to their canonical inputs, outputs and existing source scripts; separately validate the 18 patch scripts' target changes before deciding whether to archive them. Then review the two DEM downloaders and their checksum/completion evidence.


## Root script reproducibility review — 2026-12-15
- Static content review completed for all 92 previously untracked root Python scripts (all parse successfully); 21 analytical/output candidates then received input/output lineage review.
- 16 of those 21 candidates were executed in isolated workspaces or read-only mode. Five were not run because one performs live STAC/Sentinel-2 retrieval and four directly mutate published web pages/index navigation.
- Restored 19 missing MODIS LST cell-season and derived-analysis files from the private Hugging Face project repository to `outputs/reports/chirps_v3_rnl_daily_events/` (217,690,658 bytes); every restored file passed size and SHA-256/Git-blob verification. Restore manifest: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_restore_manifest_20261215.csv`.
- Reproduced the 42,039-row six-relationship MODIS LST association table and 96-row spatial-block bootstrap exactly (matching archived SHA-256); cluster assignment/profile/component/share tables also match existing web assets exactly.
- Verified Copernicus DEM tile hashes against the tile manifest. Existing top-10 Sentinel-2 output bundle contains 10 sites, 60 phase-scene records, 20 seasonal rows and 10 comparisons; live STAC retrieval was not repeated.
- Detailed results and script-by-script dispositions: `docs/ROOT_SCRIPT_REPRODUCIBILITY_AUDIT_AR_2026-12-15.md`; `catalog/root_script_reproducibility_review_20261215.csv`.
- No root scripts were deleted, moved, committed or uploaded. The 18 one-off patch scripts and 51 QA/inspection scripts remain for the next review phase.


## Patch-script target review — 2026-12-15
- تمت مراجعة أهداف سكربتات التعديل الـ18 دون إعادة تشغيلها. تغييرات 13 منها موجودة في أهدافها الحالية؛ ثلاثة أصبحت قديمة/مستبدلة؛ `patch_bilingual_map.py` لم يطابق هدفه الحالي بالكامل، فتم تصحيح popup labels واسم طبقة GeoJSON مباشرة ثم اجتاز المصدر py_compile؛ و`patch_monthly.py` أُعيد تصنيفه كمولّد شكل وليس patch.
- اختبار MODIS LST المضاف إلى `tests/` نجح 2/2 عند تعطيل تحميل إضافات pytest التلقائي؛ التحميل العادي تعطل بسبب dependency مفقودة في plugin LangSmith قبل بدء جمع الاختبارات.
- صُححت ثلاث روابط MODIS LST في `catalog/analysis_group_file_links.csv` إلى `restored_from_hf_verified` بعد استعادة الملفات. `verify_analysis_group_register.py` نجح؛ بقي وسيطان متوقع فقدهما.
- التفاصيل: `docs/ROOT_PATCH_SCRIPT_REVIEW_AR_2026-12-15.md` و`catalog/root_patch_script_target_review_20261215.csv`.


## QA-script execution review — 2026-12-15
- تم تشغيل سكربتات QA/الاختبار الـ15 كلها قراءة فقط أو في بيئات معزولة. شبكة 7,428 خلية داخل سوريا؛ طبقات HOT/OCHA صالحة؛ لوحة البؤر 107 مضلعات وثلاثة تحققات Sentinel-2؛ GIF الشبكة الوطنية 24 إطاراً؛ ولوحة المحافظات الزمنية أعادت HTTP 200 لجميع الأصول الثلاثة.
- رُصد فحص هندسي مضلل في `qa_hotosm_final.py` (يقارن أقرب نقطة بمركز البؤرة)؛ الفحص الصحيح `qa_hotgeom.py` أعطى فرقاً صفرياً مع إحداثيات النقطة المطابقة. كما أن فحوص روابط الصفحات المنفصلة قديمة بسبب المستكشف الموحد.
- سجل النتائج: `docs/ROOT_QA_SCRIPT_REVIEW_AR_2026-12-15.md` و`catalog/root_qa_script_execution_review_20261215.csv`.


## Analysis/build-script review — 2026-12-15
- تمت مراجعة السكربتات الـ23 المتبقية من جذر المشروع؛ فحص AST ناجح للجميع، و42/42 مخرجاً متوقعاً موجودة. لم تُشغّل عمليات البناء/النشر التي قد تستبدل منتجات قائمة ولم تُكرر تنزيلات DEM أو استعلامات Sentinel-2.
- شُغّلت سكربتات القراءة فقط `summarize_hotspot_temporal.py` و`summarize_regions.py` في مساحة معزولة. وسيط المواسم المشتركة منخفضة المطر وNDVI للبؤرة 7/23؛ وسيط شذوذ المطر الحالي −41.49% ووسيط فرق NDVI −0.0246.
- التفاصيل: `docs/ROOT_ANALYSIS_SCRIPT_REVIEW_AR_2026-12-15.md` وملفا الجرد في `catalog/`.


## Inspection-script review — 2026-12-15
- تمت مراجعة 36 سكربت استكشاف: 34 نجحت من أول تشغيل، و`inspect_panel.py` نجح بعد تصحيح المسار داخل sandbox؛ `_inspect_full_polygon.py` بقي محجوباً لأن ملف العينة المطلوب غير موجود. لم تُكتب نتائج هذه الاختبارات إلى المشروع الحي.
- التفاصيل: `docs/ROOT_INSPECTION_SCRIPT_REVIEW_AR_2026-12-15.md` و`catalog/root_inspection_script_review_20261215.csv`.


## WaPOR cloud archive correction — 2026-12-15
- تصحيح نتيجة الفحص السابق: كل أصول WaPOR الـ1,344 (1,008 dekadal خام + 336 شهرية مشتقة؛ 4,620,154,092 bytes) موجودة في مستودع HF الخاص `samara12s/syria-national-environmental-database` تحت `reports/`، وليس مستودع المشروع `syria-from-space-full-project` الذي فُحص أولاً.
- 1,344/1,344 TIFF موجودة وأحجامها مطابقة؛ 1,344/1,344 manifests موجودة وقيم SHA-256 والحجم المسجلة فيها تطابق الجرد. ثماني عينات TIFF نُزّلت وفُحص SHA-256 الفعلي لها ونجحت 8/8.
- استعيد حد OCHA الأصلي ببصمة مطابقة، وأُعيد إنتاج AETI 2018-01-D1 من COG عبر HTTP range؛ الحجم وSHA-256 مطابقان تماماً للأرشيف. لم ننفذ استعادة محلية جماعية؛ مساحة C: الحرة (~4.50 GB) أقل من حجم الأرشيف.
- الحالة: `CLOUD_ARCHIVED_VERIFIED / LOCAL_COPY_NOT_REQUIRED`. السجل المصحح: `catalog/wapor_missing_asset_recovery_20261215.csv` والتقرير: `docs/WAPOR_ARCHIVE_RECOVERY_AUDIT_AR_2026-12-15.md`.


## Precipitation/climate product lineage refinement — 2026-12-15
- تمت مراجعة 299 منتجاً من مجموعة المطر/المناخ. يوجد 143 منتجاً لها استدعاء كتابة مباشر، و124 لها مراجع كود فقط. فحص أنماط f-string أضاف 24 مخرجاً مرتبطاً بكُتّاب ديناميكيين، كما وُثّق مصدر CHC لمنتجي montage وتصدير المتصفح لملف governorate ranking. بقيت خمسة ملفات فقط بلا مصدر إنشاء حاسم.
- تم تحليل 41 سكربتاً مرتبطاً بالكتابة؛ صياغة Python سليمة في 41/41، وسُجلت 161 إحالة/سطر دليل كتابة مباشر عبر 143 منتجاً. ثلاثة سكربتات تتضمن اتصالات HTTP (اثنان STAC POST وواحد CHC GET)، ولم تُشغّل أي منها خلال هذه المراجعة.
- التفاصيل: `docs/PRECIP_CLIMATE_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`، `catalog/precip_climate_dynamic_writer_evidence_20261215.csv`، و`catalog/precip_climate_script_io_audit_20261215.csv`.


## Reference-only precipitation products — 2026-12-15
The remaining 124 reference-only precipitation/climate products have 239 reference-only citations across 92 named scripts; 42 products still lack a clear script name in the reference field. Many references are audit/test consumers, so this is not yet proof of a production dependency. They remain preserved and pending input-vs-test-vs-documentation classification; no archive/delete action was taken. See `docs/PRECIP_CLIMATE_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`.


## Reference-only use classification — 2026-12-15
Of the 124 reference-only precipitation/climate products, 58 have AST-confirmed read calls (20 by `src/`, 45 by tests, 7 by audit tools, 2 by root visualization scripts; overlaps apply). 21 were classified as supporting data because source/visualization scripts read them; 35 test/audit-only products were classified as validation evidence. 24 have script references but no explicit read call; 42 lack a clear script name. Current 835-product disposition counts are recorded in `docs/PRODUCT_AND_SCRIPT_RETENTION_TRIAGE_AR_2026-12-15.md`.


## MODIS LST product lineage review — 2026-12-15

- تمت مراجعة 29 سجل LST وربط مخرجات السلسلة الأساسية بسكربتات القراءة/الكتابة؛ التقرير: `docs/MODIS_LST_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`.
- MOD11A2: 1,294/1,296 سجلات tile-granule موجودة، 648 تاريخاً، 24 موسماً؛ جدول القياسات 9,072 صفاً، الملخص الموسمي 336، والاتجاهات 84.
- ملف cache مطابق تماماً للجدول النهائي؛ لم يُحذف شيء. ملفات HDF الخام غير محفوظة محلياً، وMOD13Q1 NDVI منفصل عن LST.
- بقيت مجموعة `integrated_climate_vegetation_lst` (35 منتجاً) للمراجعة التالية.


## Integrated climate–vegetation–LST review — 2026-12-15

- بدأت مراجعة 35 منتجاً من مجموعة `integrated_climate_vegetation_lst`؛ التقرير الأولي: `docs/INTEGRATED_CLIMATE_VEGETATION_LST_REVIEW_AR_2026-12-15.md`.
- فحص AST لمسارات الملفات الحرفية رصد 15 منتجاً لها استدعاء كتابة مباشر و4 منتجات لها استدعاء قراءة مباشر؛ الفحص لا يحسم المسارات الديناميكية.
- لم تتغير تصنيفات هذه المجموعة، ولم تُحذف/تؤرشف ملفات أو تُشغّل سكربتات كتابة على المخرجات الأصلية.

- اكتملت مراجعة مجموعة `integrated_climate_vegetation_lst` (35 منتجاً): صُنفت المنتجات الـ35 بأدوار تحليل/دعم/تحقق منفصلة، وتحقق GIFان من 24 إطاراً لكل منهما وتطابق نسخة النشر.
- صُحح صف detailed-review QA في `web/MODIS_LST_CHIRPS_EVENT_NDVI_ASSOCIATIONS.md` بعد مطابقة القيم مع CSV المنشور؛ اختبارات التحليل الخمسة نجحت.

- اكتملت مراجعة منتجات `land_surface_temperature` وعددها 29: 5 مخرجات تحليلية، 1 بيانات مساندة، 3 حساسية/تحقق حالي، 19 أدلة تحقق، ومرشح أرشفة واحد مع إبقاء الأصل. لا حذف أو نقل. التقرير: `docs/MODIS_LST_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`.

- بدأت مراجعة مجموعة `other_or_unclassified` (174 منتجاً)؛ الدفعة الأولى: تصنيف 48 إطار PNG وسيط كبيانات مساندة بعد مطابقتها بإطارات GIF، مع بقاء 48 ملف MODIS valid-count مصنفة بيانات مساندة. التقرير: `docs/OTHER_UNCLASSIFIED_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`.

- اكتملت مراجعة الـ65 ملفاً المتبقية من `other_or_unclassified` عبر ربط التقارير وملفات QA والمصادر؛ أضيف `catalog/other_unclassified_product_lineage_evidence_20261215.csv` وتحديث التقرير العربي. لا حذف أو نقل.

- اكتمل فرز مجموعة `other_or_unclassified` بالكامل (174/174): 102 بيانات مساندة، 50 أدلة تحقق، 20 مخرجاً تحليلياً حالياً، و2 تحقق حالي؛ لا توجد عناصر مراجعة علمية متبقية في هذه المجموعة. الأدلة: `catalog/other_unclassified_product_lineage_evidence_20261215.csv` و`catalog/other_unclassified_animation_frame_audit_20261215.csv`.

- تم تصحيح توثيق MODIS winter counts: 48/48 NDVI و48/48 `VALID_COUNT` موجودة، والأحجام وSHA-256 تطابق الجرد التاريخي؛ manifest الحالي 96/96 `present_verified`. أزيلت العبارات القديمة التي كانت تصفها كمفقودة من `GOVERNORATE_ANALYSIS.md` و`MODIS_NDVI_WINTER_MIGRATION_READINESS.md`.

- تمت مراجعة 15 منتجاً من مجموعة `vegetation_and_landcover`: 13 مخرجاً/بياناً مسانداً حُسمت، وبقي `governorate_specific_event_ndvi_correlations.csv` قيد تتبع المصدر لأنه لا يملك writer مطابقاً في السكربت الحالي رغم قراءته في اختبار قديم. التقرير: `docs/VEGETATION_LANDCOVER_LINEAGE_REVIEW_AR_2026-12-15.md`.

- اكتملت مراجعة مجموعة `agriculture_hotspots_and_validation` (36 منتجاً)؛ صُنفت الخرائط والجداول وملفات GeoPackage ونتائج Sentinel-2/OCHA/HOT حسب دورها. بقي ملف Sentinel-2 أولي مرشحاً للأرشفة مع الاحتفاظ بالأصل؛ ورُصد تقريران عربيان مشوهان يجب إصلاحهما قبل النشر. التقرير: `docs/AGRICULTURE_HOTSPOT_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`.

- اكتملت مراجعة مجموعتي `drought_and_anomalies` (17) و`terrain` (15): حُسمت أدوار المنتجات مع توثيق حدود المناخ المرجعي، وقيود DEM 10m coverage (6/76)، واختلاف EGM96/EGM2008. التقرير: `docs/DROUGHT_TERRAIN_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`.

- اكتملت مراجعة مجموعة `administrative_geography` (58 منتجاً): حُسمت أدوار 48 منتجاً، و9 كانت مخرجات حالية مسبقاً، وبقي `spatial_cellwise_governorate_summary.csv` قيد تتبع المصدر. التقرير: `docs/ADMINISTRATIVE_GEOGRAPHY_LINEAGE_REVIEW_AR_2026-12-15.md`.

- اكتملت مراجعة 71 منتجاً من عائلة CHIRPS–IMERG: الفترة الكاملة 168 شهراً/24 موسماً، التجميع الإداري، تحليل الأحداث المنتقاة، والحساسية الشمالية. التقرير: `docs/CHIRPS_IMERG_FULLPERIOD_NATIVE_LINEAGE_REVIEW_AR_2026-12-15.md`.

- اكتملت مراجعة 55 منتجاً من تحليلات التضاريس المرتبطة بالهطول: 16 مخرجاً تحليلياً، 17 اختبار حساسية/تحقق، و22 بيانات مساندة. التقرير: `docs/TERRAIN_PRECIPITATION_LINEAGE_REVIEW_AR_2026-12-15.md`.

- اكتملت مراجعة 14 منتجاً من CHIRPS v3 RNL ودعم المحطات، مع توثيق أن daily RNL توزيع مشتق من مجاميع pentadal باستخدام ERA5 وليس رصداً يومياً مستقلاً. التقرير: `docs/CHIRPS_V3_RNL_STATION_LINEAGE_REVIEW_AR_2026-12-15.md`.

- اكتملت مراجعة 22 منتجاً من مقارنة CHIRPS–NASA POWER/MERRA-2: 76 موقعاً، 168 شهراً أكتوبر–أبريل، 24 موسماً، وفحوص DEM/terrain. التقرير: `docs/CHIRPS_MERRA2_POINTGRID_LINEAGE_REVIEW_AR_2026-12-15.md`.

- اكتملت مراجعة 79 منتجاً من المقارنة القديمة والخلايا القصوى والخرائط الموحدة: حُسم 74 منتجاً، وبقيت 5 عناصر `review_lineage_before_use` مع منع استخدامها/أرشفتها حتى التتبع. التقرير: `docs/PRECIP_SELECTED_EXTREME_LEGACY_LINEAGE_REVIEW_AR_2026-12-15.md`.


## متابعة lineage — 15 ديسمبر 2026

- حُسمت 6/7 منتجات lineage المعلقة بإعادة إنتاج مستقلة أو ربطها بأدلة QA: سجل خلايا CHIRPS القصوى، حساسية connectivity، ارتباطات NDVI للمحافظات، ملخص الارتباطات الخلوية للمحافظات، ولقطة/سجل QA للمستكشف الموحد. بقيت `outputs/figures/_rain_qa_preview.jpg` وحدها قيد المراجعة لأن الكاتب المباشر غير مثبت.
- نتائج QA: 633/633 سجل شهر-خلية متطابق المفتاح مع CHIRPS daily RNL (أقصى فرق 0.0001831 مم)؛ connectivity 12/12 مطابق تماماً؛ ارتباطات المحافظات 70/70 (أقصى فرق rho 9.71e-17)؛ ملخص المحافظات 14/14 (أقصى فرق 4.95e-7)؛ Unified Explorer 15/15 runtime checks ناجحة.
- التوزيع المحدّث لفرز المنتجات الـ835: 258 supporting data، 221 current analysis output، 182 current validation، 160 validation evidence، 10 archive candidate keep original، 1 review_lineage_before_use، و3 publication outputs.
- لم تُشغّل سكربتات كتابة على المخرجات الأصلية، ولم يُحذف أو يُنقل أو يُؤرشف أي ملف. الأدلة: `catalog/lineage_resolution_followup_20261215.csv` و`catalog/lineage_resolution_qa_20261215.json`.

## مراجعة محتوى السكربتات الجذرية الـ92 — 15 ديسمبر 2026

اكتملت مراجعة AST لكل السكربتات الـ92 غير المتتبعة. جميعها سليمة نحوياً، وبصماتها SHA-256 تطابق سجل الجرد السابق. التصنيف المستند إلى المحتوى: 52 سكربت فحص/قراءة فقط؛ 16 تعديل لمرة واحدة/صيانة؛ 18 منشئ مخرجات تحليلية/خرائط؛ سكربت QA واحد يكتب JavaScript مؤقتاً؛ سكربت Sentinel-2 واحد يتصل بـ Microsoft Planetary Computer ويكتب نتائج؛ سكربتا تنزيل Copernicus DEM؛ سكربت اختبار HTTP محلي يعدّل `web/index.html`؛ وسكربت QA واحد يكتب JS ويشغّل `node --check`.

لم يُعثر على `eval/exec/compile` أو استدعاءات حذف/نقل تدميرية ضمن APIs التي فُحصت. لا يعني ذلك ضمان السلامة التنفيذية؛ التحليل ساكن فقط. لم نشغّل أي سكربت ولم نعدّل أو نحذف أو ننقل أي سكربت من المجموعة. تفاصيل كل استدعاء ومسار في `catalog/root_script_content_audit_20261215.csv`، والشرح في `docs/ROOT_PYTHON_SCRIPTS_CONTENT_REVIEW_AR_2026-12-15.md`.
