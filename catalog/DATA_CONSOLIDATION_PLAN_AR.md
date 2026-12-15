# Data consolidation and canonical storage plan

## Decision

Use one central catalog and one canonical data location per dataset family, not a single flat folder. The logical hierarchy remains `data/external`, `data/raw`, and `data/processed`; every dataset family has one authoritative folder and a catalog ID. Outputs and web assets are consumers/distribution products, not alternate source-of-truth locations.

## Why no bulk move was performed

The repository has active references in Python, HTML, JavaScript, manifests and prior reports. Some exact-hash copies are intentional web distribution assets; same-name files can have different content. Moving them now would break paths or erase provenance. The first-pass inventory found exact duplicate groups but does not prove which copy is canonical.

## Canonical rules

1. External provider inputs: `data/external/<dataset_id>/`. Preserve provider package names and manifests.
2. Raw acquired inputs: `data/raw/<dataset_id>/`. Never overwrite; include original URL/DOI, provider product/version, access date, license and SHA-256.
3. Processed data: `data/processed/<theme>/<dataset_id-or-product>/`. Include input dataset IDs, code version, parameters, grid/CRS, temporal definitions, units and QA.
4. Reports/figures: `outputs/` only; no source datasets should be parked there as the only surviving copy.
5. Web assets: `web/assets/` is a deployment cache/copy only. Record its canonical source in `catalog/web_page_data_links.csv`; regenerate from canonical products where possible.
6. National database rasters and PostgreSQL: remain in the separately registered persistent storage locations until independent backup and restore are verified.

## Migration gates

- Gate A: complete source metadata and exact file inventory.
- Gate B: static reference map from scripts and pages, plus runtime build tests.
- Gate C: choose canonical copy per dataset using provider provenance, manifest, hash, version and consumers.
- Gate D: create verified backup and reversible copy/migration plan.
- Gate E: update all references, regenerate products, run tests and web QA.
- Gate F: mark old paths deprecated; delete only after a separate approval.

## Current status

The initial checklist has been superseded by the verified inventory update below. Use the current migration blockers listed in that section; do not rely on earlier provisional notes.



## Verified inventory update - 2026-12-14

- Repository inventory: 2,021 files across audited areas, approximately 1.36 GiB; SHA-256 recorded for every inventoried file.
- Dataset registry: 22 families, including the external Sentinel-2 L2A STAC service. Ten data folders are empty or manifest-only: seven legacy processed placeholders, two MODIS raw staging folders, and one GPM external-sample folder with a manifest but no local granules. Their paths are retained and explicitly marked inactive in `catalog/empty_data_folders.csv`; no folder was deleted. The source-details register records URL/DOI, license/terms, version, temporal coverage, spatial resolution, CRS and cadence. All 22 families now have a recorded upstream URL or external-service reference. HDX/OCHA populated places is identified as CC BY 3.0 IGO; its local snapshot checksum match and CRS/positional accuracy remain unverified. Eleven family records still need some metadata follow-up.
- Data files: 394 non-documentation files under `data/`; all map to a registered dataset family. 393 currently inherit a recorded source URL/DOI and license/terms.
- Product index: 725 files across `outputs/` and `data/processed/`. 173 have direct script path references; 552 have directory-level references; none are currently without a static path reference. Filename-derived theme/time/geography values remain hints, not scientific definitions.
- Product lifecycle: 78 Sentinel-2 top-3 full-polygon validation files, 10 top-10 representative-cell validation files, 8 deprecated uncorrected-offset files, and 2 atlas publication files.
- Processing graph: 406 candidate dataset -> script -> output links across 20 dataset families. Two families have no static script link: the CHIRPS pilot and MODIS LST test staging folder.
- Web portal: 234 unique data/media assets. All 340 local page references now resolve. The deployment manifest maps 85 assets to unique canonical candidates: 65 byte-identical, 2 reviewed anomaly CSVs refreshed after schema checks, 11 CHIRPS event CSVs refreshed after exact header/row and numeric-equivalence checks (maximum absolute difference below 1e-9), and 7 terrain PNGs pixel-identical despite metadata-byte differences; 78 of the 85 mappings now match source SHA-256 exactly. Local Markdown reports remain under `web/` where the static pages consume them; docs-only references point to tracked repository documentation.
- Duplicate analysis: 107 exact-content groups (214 file instances). There are 28 same-basename groups with divergent content; the rise in exact groups includes intentional web deployment copies, not a deletion recommendation. Exact matches may be deployment copies; none were deleted.
- CHIRPS decision: `data/external/chirps_v3_daily_rnl_syria/` is the canonical production subset (2001-10-01 to 2025-04-30, 24 October-April wet seasons, 5,094 daily slices). The pilot has only three valid days and 209 NoData rows; the valid slices match the canonical package exactly.
- CHIRPS path audit: 42 non-catalog/non-output files reference the canonical daily RNL package (30 scripts, 10 documentation files and 2 manifests/web references). All package shape/date/grid/manifest checks pass; SHA-256 snapshots are stored in `catalog/chirps_migration_snapshot.json`. The canonical package remains in place; no path move is justified.
- MODIS LST audit: the LAADS inventory has 1,294 of 1,296 expected tile granules, with both tiles missing on 2022-10-16; no raw HDF granules are archived locally. The derived 9,072-row governorate table and 336 seasonal rows reconcile. Five figures are available only as web delivery assets and have no source-builder mapping; see `docs/MODIS_LST_MIGRATION_READINESS.md`.
- MODIS NDVI audit: 48 COD-AB-clipped MOD13Q1 seasonal NDVI rasters are present and all 48 hashes match the 2026-11-28 master inventory. Their 48 companion `VALID_COUNT` rasters are missing from the current workspace, although the historical inventory records them. A 620-row Microsoft Planetary Computer STAC scene manifest has now been captured and reconciled to all 48 tile-season groups; see `docs/MODIS_NDVI_WINTER_MIGRATION_READINESS.md`.
- Sentinel-2 source: `sentinel2_l2a_mpc` is registered as an external service. The top-10 and top-3 builder/output directories are mapped; raw scenes are not locally archived. See `docs/SENTINEL2_VALIDATION_LINEAGE.md`.
- Script inventory: 332 Python scripts were classified (247 under `src/`, 85 at repository root). 817 static code path references are recorded; 28 scanner findings are classified in `docs/UNRESOLVED_CODE_PATH_REVIEW_2026-12-14.md`. Root-level scripts are now included in the scan.
- Text encoding: 653 Markdown/Python files scanned; three exceptions are preserved but flagged (two CP1252 files and one untracked repair script containing U+FFFD). They were not auto-normalized or executed.
- Folder documentation: 72 README files are present across the repository; relevant folder README files include direct and recursive inventory counts.

## Remaining migration blockers

1. Product-level metadata is not complete for all 725 outputs: units, exact time window, CRS/grid, baseline, QA status and limitations must be verified before comparisons or migration.
2. Preserve the numeric-equivalence refresh checks for the 11 CHIRPS event CSV delivery copies; do not allow future material differences to be overwritten automatically.
3. Several high-priority families still need source/processing provenance follow-up, including NASA POWER request parameters, GPM sample lineage, and processed CHIRPS/MODIS families. MODIS LST archive inventory is complete but raw HDF files are not retained locally and figure-builder lineage remains unresolved. HDX/OCHA source URL/license are registered, with local checksum/CRS still pending.
4. NASA POWER needs a complete request-parameter manifest for all 76 point responses.
5. MODIS LST raw HDF granules are not archived locally; retain the LAADS inventory and 2022-10-16 gap. Identify/restore the source builders for the five LST web figures before claiming full reproducibility.
6. MODIS NDVI: recover the 48 missing `VALID_COUNT` rasters using the captured 620-scene manifest without overwriting the 48 verified NDVI rasters. The first count-only probe exactly matched its historical SHA-256; the resumable recovery script is prepared but the full 48-group rebuild has not been run.
7. Copernicus DEM coverage is limited to four selected tiles, not a complete national DEM.
8. `national_database/` remains separately governed; independent backup and restore are not verified. Do not migrate its persistent raster or PostgreSQL assets.
9. The 28 static path findings have been classified: six are scanner false positives, one is a stale manifest path, and the remainder refer to absent legacy/intermediate products. Do not repair them by creating placeholder files or redirecting to unrelated products. The 73 scripts without static path references need targeted dependency review before archiving. Static references to the ten empty folders are flagged as legacy/inactive and must not be treated as active inputs.

No canonical source datasets were moved or deleted. The web build created missing deployment copies and refreshed only 13 allowlisted web delivery copies after validation; no other existing web assets were overwritten.
- Same-basename collision review: all 28 groups have been interpreted; README files, CHIRPS pilot/production pairs, p05/p25 station-density variants, separate app entry points and terrain web-delivery copies are intentional role/parameter differences. No deletion candidates were approved. See `docs/SAME_BASENAME_COLLISION_REVIEW_2026-12-14.md`.
- Unresolved code-path review: 28 static references were classified: 10 missing legacy MODIS LST intermediates, 6 missing CHIRPS raster inputs, 1 missing event intermediate, 4 missing legacy NDVI trend rasters, 1 stale manifest path, and 6 scanner false positives. No scripts or source data were altered; see `docs/UNRESOLVED_CODE_PATH_REVIEW_2026-12-14.md`.
- Unified indicator dimensions: `catalog/indicator_registry.csv` establishes a first shared metadata contract for CHIRPS daily precipitation, MODIS winter NDVI and MODIS daytime/nighttime LST. It keeps seasonal semantics, units, spatial grids, QA and baseline readiness explicit; it is a verified subset, not a blanket classification of all 725 products.
- Web information architecture: all 22 existing HTML pages are mapped into seven modules in `catalog/web_page_consolidation_map.csv`. Target direction is one main map-first application with shared governorate/theme/season controls; preserve existing pages until each module is migrated and tested. No new standalone analysis pages are to be added.
- MODIS NDVI recovery progress: All 48 `VALID_COUNT` rasters are now verified against historical SHA-256 inventory; 47 were restored in this recovery and one was already present and verified in place. All 48 NDVI rasters remain unchanged. All 48 NDVI rasters remain unchanged. The recovery checkpoint is complete; see `outputs/reports/modis_codab_winter_count_recovery_progress.json`.


## Unified web explorer implementation checkpoint ? 2026-12-14

- The first map-first application is now at `web/index.html`; it replaces the previous homepage as the primary entry point. The previous file is preserved as `web/index.html.pre_unified_app_20261214.bak`. No legacy analysis page or source dataset was removed.
- Four seasonal governorate sources were joined by `adm1_pcode + season_start_year`: governorate NDVI/rainfall, integrated climate, drought/anomaly watch, and MODIS day/night LST. Each source contains the same 336 keys (14 governorates ? 24 seasons), with no missing or extra keys.
- The derived delivery dataset is `web/assets/unified/governorate_seasonal_indicators.json`; it includes the 14 ADM1 geometries, nested source records, input SHA-256 hashes, and interpretation notes. Rebuild with `python tools/audit/build_unified_governorate_dataset.py`.
- Shared controls currently support governorate, winter season, and five themes (rainfall, NDVI, rainfall z-score, daytime LST, nighttime LST); map selection and the dropdown are synchronized, with a governorate profile and seasonal chart. English/Arabic UI labels are included.
- Frontend assets: `web/assets/unified/app.js` and `app.css`. Syntax, join/geometry, mocked UI initialization/interaction, HTTP asset delivery, and `git diff --check` tests passed. Real Edge/Chromium browser visual QA passed.
- Remaining integration work: monthly events, cropland/land-cover, terrain, and rainfall-event atlas modules. Existing pages remain available as preserved source material until each module is integrated and validated.


## Unified explorer extended integration ? 2026-12-14
- Integrated monthly governorate indicators (2,352 rows; 168 calendar months from 2001-10 through 2025-04), monthly joint drought-event records, WorldCover-stratified NDVI profiles (154 rows), daily CHIRPS rainfall-event metrics (336 governorate-season rows at the t0.1 consecutive-day definition plus national metrics), and terrain sample context (6,967 cells) into `web/assets/unified/extended_indicators.json`.
- Added `web/assets/unified/extended.js` and an in-page module in `web/index.html`; it reuses the shared governorate selection and keeps calendar-month, winter-season, and static/multi-year period semantics separate. No separate HTML page was created.
- Rebuild adapter: `python tools/audit/build_unified_extended_indicators.py`. Source paths and SHA-256 values are embedded in adapter metadata. Monthly and land-cover records are governorate summaries, not map rasters; terrain records are a sample from the national terrain/LST analytical dataset.
- Restored 47 missing MODIS VALID_COUNT rasters. The 48th already existed and was verified in place. All 48 VALID_COUNT and all 48 NDVI raster SHA-256 values match the historical inventory; no NDVI file was modified.
- Browser visual QA passed: 12 OSM tiles loaded; monthly, land-cover, daily-event and terrain modules rendered; Arabic RTL and interactions worked without page/console errors.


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


## Monthly anomaly and season linkage update (2026-12-14)
The unified explorer's monthly mode now consumes the retained `governorate_monthly_anomalies.csv` output (2,251 paired-valid records). The source methodology is per-governorate/per-calendar-month climatology across all quality-screened October-April observations in 2001-2025, requiring MODIS valid-pixel share >=90% and CHIRPS valid-cell share >=99%. Monthly z-scores are exploratory full-period standardized anomalies, not a formal drought classification or an independent fixed climate-normal. The shared winter-season selector filters monthly choices to October-April of that season; month selection synchronizes the winter season. National anomaly display is an unweighted mean of governorate z-scores. No raw data were moved or changed.

Browser QA: `tools/audit/qa_monthly_anomaly_integration.py` passed seven checks in Microsoft Edge headless, including 7-month seasonal filtering, both directions of month/season synchronization, Tartous February 2024 anomaly values against the source CSV, national unweighted governorate means, Arabic labels, and preservation of seasonal rainfall-event mode. No browser page or console errors. Evidence: `outputs/reports/unified_monthly_anomaly_timeline_qa.json` and `outputs/reports/unified_monthly_anomaly_timeline_qa.png`.


## Governorate seasonal anomaly integration (2026-12-14)
The unified explorer now links winter seasonal anomaly values to the selected governorate and season. It uses `outputs/reports/governorate_winter_anomalies.csv` (336 records; 306 meet >=6 paired-valid months). Seasonal z-scores standardize each winter's mean monthly anomaly against qualifying winters within the same governorate. They are methodologically distinct from monthly calendar-month z-scores and are never averaged from monthly z-scores. National seasonal z-scores are not inferred by averaging governorate values.


## National seasonal governorate comparison (2026-12-14)
The All Syria view compares all qualifying governorates for the selected winter using separate seasonal rainfall and NDVI z-score series, a ranked table, and a map colored by rainfall z-score only. Rows require >=6 paired-valid months. No composite score or national mean of governorate z-scores is calculated.


## Two-season governorate comparison (2026-12-14)
The national rain-events view now supports paired season A/B comparisons. Deltas are B minus A for separate governorate-specific seasonal precipitation and NDVI z-scores. Each season requires >=6 paired-valid months; only governors qualifying in both seasons are compared. Map color shows rainfall delta only.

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
