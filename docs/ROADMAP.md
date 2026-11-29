# Syria From Space — release roadmap

## Gate 0 — Project foundation
- [x] Isolated project workspace, charter, open-data policy, Python environment, Git repository.
- [x] Source feasibility work for CHIRPS, MODIS, Landsat, Sentinel-2, and administrative boundaries.
- [x] National and governorate analysis tracks established with explicit boundary provenance.

## Gate 1 — Core data acquisition and processing
- [x] CHIRPS v3 monthly/winter processing for the 2001–02 to 2024–25 study period.
- [x] MODIS Terra MOD13Q1.061 seasonal vegetation processing and QA workflows.
- [x] Governorate-scale monthly and winter products for 14 ADM1 units.
- [x] MODIS Terra MOD11A2.061 LST series with pixel QA and missing-date accounting.
- [x] Data and output inventory with SHA-256 checksums.
- [x] MODIS monthly temporal-weight correction: STAC end-time handling, duplicate-version deduplication, midpoint partition of overlapping year-boundary composites, and 336-raster post-rebuild audit (maximum 31 days; no over-month pixels).
- [ ] Complete product-level metadata catalog for every input family and derived release table.
- [ ] Complete systematic raster-grid, nodata, scale/offset, valid-pixel, and temporal-continuity audit.

## Gate 2 — Scientific analysis and robustness
- [x] National and governorate seasonal climate/vegetation characterization.
- [x] Monthly climate/vegetation series and calendar-month anomaly products.
- [x] Governorate anomaly screening and monthly joint-event sensitivity analysis.
- [x] Trend robustness and land-cover-stratified analysis.
- [x] Seasonal anomaly z-score centering correction and regression tests (29 Nov 2026).
- [x] Monthly rainfall–NDVI lag analysis, winter summaries, and local static-site assets regenerated from corrected MODIS monthly metrics.
- [x] Targeted CHIRPS extreme-pixel source-COG check and comparisons with CERRA/ERA5/MERRA-2/ECMWF IFS and GPM IMERG Final V07B documented with matched periods, explicit unit conversion, nearest-cell offsets, and neighborhood context; this is a discrepancy investigation, not validation or a correction.
- [x] Explicit LST quality and missing-date caveats.
- [ ] Independent cross-product comparisons with clearly matched variables, periods, grids, and units.
- [ ] Quantify uncertainty and sensitivity for key published indicators.
- [ ] Add field/station validation if suitable independent observations become available; otherwise retain the stated limitation.

## Gate 3 — Platform and cartographic quality
- [x] Public static site and GitHub Pages workflow.
- [x] Interactive climate intelligence, anomaly, drought, monthly-event, governorate, and atlas experiences.
- [x] Atlas PDFs, interactive atlas, winter story, and downloadable products.
- [x] Previous multi-page asset and responsive-layout QA.
- [x] Monthly-analysis browser regression after the MODIS correction: 14 governorates, 24 winter options, 14 refreshed lag rows, Plotly chart, maps, no JavaScript errors, and no horizontal overflow at 390 px / 768 px; deployed public page verified HTTP 200.
- [ ] Complete regression QA for all interactive filters, maps, charts, downloads, and missing-data states.
- [ ] Check keyboard accessibility, semantic labels, color contrast, and map legends.
- [ ] Reconcile every static headline/count with the current generated source tables.

## Gate 4 — Reproducibility and release packaging
- [ ] Clean-environment rebuild using only documented commands and public sources.
- [ ] Final source/license/attribution audit and per-product citation metadata.
- [ ] Freeze data inventory, scripts, outputs, and environment lock.
- [ ] Finalize README, project status, methods, limitations, and release checklist.
- [ ] Produce a release manifest and changelog with checksums.
- [ ] Create and verify a versioned 1.0 release tag and deployment.

## Gate 5 — Public communication
- [ ] Prepare a concise scientific project brief and a technical methods brief.
- [ ] Prepare publication-quality figures with source, units, coverage, and uncertainty notes.
- [ ] Prepare public launch material only after release 1.0 passes the gates above.

## Release rule

A gate is complete only when there is an auditable artifact or test result. A visually complete dashboard does not substitute for scientific validation. Where reference observations are unavailable, the limitation must remain explicit rather than being replaced by an unsupported accuracy claim.
