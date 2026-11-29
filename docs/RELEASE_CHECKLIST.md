# Syria From Space — release 1.0 checklist

## Data governance and provenance
- [x] Open-data-only policy and source documentation exist.
- [x] Initial filesystem inventory and SHA-256 manifest generated.
- [ ] Product/version/DOI/access date/license/attribution complete for every input family.
- [ ] Each published table and map traceable to input files, processing script, and parameters.
- [ ] Confirm raw-data redistribution restrictions and keep restricted source files out of Git.

## Data quality and scientific validity
- [x] Core CHIRPS/MODIS processing has documented QA and missing-data rules.
- [x] Governorate seasonal anomaly z-score centering corrected and regression-tested.
- [x] MODIS monthly temporal-weight correction verified: 336/336 rasters, maximum 31.0 days, zero over-month pixels.
- [x] CHIRPS extreme-pixel source COG check, targeted CERRA/ERA5/MERRA-2/ECMWF IFS/GPM IMERG Final V07B comparisons, and CHC monthly station-use/density diagnostics documented with explicit unit and spatial matching; no values were clipped or replaced, and the discrepancy remains unresolved pending independent local gauge validation.
- [ ] Raster CRS/grid/nodata/scale/offset/coverage audit complete.
- [ ] Tabular schema, key, null, duplicate, units, and physical-range audit complete.
- [ ] Independent comparison and uncertainty/sensitivity results documented.
- [ ] Field validation status stated accurately; no unsupported accuracy claims.
- [ ] NDVI, LST, precipitation, drought-screening, and hydrological limitations visible to users.

## Software and platform
- [x] Current unittest suite passes (47 tests on 2026-11-29).
- [x] Python dependency check clean.
- [x] Anomaly, monthly-event, and Drought Watch local browser QA passed in tested scenarios, including mobile-width overflow checks.
- [x] Refreshed monthly-analysis browser QA passed: 14 governorates, 24 seasons, 14 lag rows, Plotly chart and maps loaded, no JavaScript errors, and no overflow at 390 px / 768 px.
- [x] Deployment assembly reference audit after the monthly asset refresh: 11 pages, 137 local references, zero missing files.
- [ ] Full cross-page regression suite completed.
- [ ] Mobile, accessibility, keyboard, contrast, and export checks completed.
- [ ] Clean-environment reproduction completed.

## Release artifacts
- [ ] README, status, roadmap, methods, and site content reconciled.
- [ ] Final atlas/report and data tables regenerated from frozen inputs.
- [ ] Release manifest and changelog generated.
- [ ] Git diff reviewed; only intended files staged and committed.
- [ ] Version tag created and verified.
- [x] Corrected monthly-analysis page deployed and publicly verified (HTTP 200) after commit 01cfc70; final release-1.0 deployment remains pending.

## Release decision
- [ ] All mandatory gates passed or remaining limitations explicitly accepted.
- [ ] Version 1.0 declared and cited.
