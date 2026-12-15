# Precipitation cross-product group review — 2026-12-15

## Group identity

`precipitation_cross_product_validation` compares CHIRPS with GPM IMERG Final V07B and NASA POWER/MERRA-2. CHIRPS source ownership remains in `rainfall_chirps_v3_daily_rnl`; this group records only its comparator role.

## Files and entities

- CHIRPS: Syria 0.05-degree grid, 7,428 cells; source is registered in the CHIRPS group.
- IMERG: native 0.1-degree grid; manifest describes 15 monthly HDF5 granules. All 15 expected files are absent locally. The source folder currently contains only README.md.
- NASA POWER/MERRA-2: 76 monthly point-response JSON files, underlying MERRA-2 PRECTOTCORR, mm/day, 2001–2025 API header coverage. This is not a complete native grid and not station observations.
- Outputs: 180 files under outputs/ (reports and figures), total 119,513,223 bytes. Related code: 50 candidate scripts; tests: 25 files.

## Analysis already present

### IMERG native grid

- 15 months, 26,820 matched cell-months, 1,788 native cells.
- Median monthly Pearson r = 0.8059; Spearman rho = 0.7748.
- Median monthly CHIRPS/IMERG ratio = 0.8552; median difference = -5.986 mm.
- Monthly mean rate conversion uses exact calendar-month hours; CHIRPS 0.05-degree cells are aggregated to native IMERG 0.1-degree cells with an explicit support rule.

### Event agreement (native 0.1-degree grid)

|   threshold_mm | episode   |   n_cells |   chirps_event_cells |   imerg_event_cells |   shared_event_cells |   event_cell_jaccard |   event_presence_agreement |   event_month_jaccard |   peak_month_match_among_shared |   onset_month_match_among_shared |   median_duration_chirps_event_cells |   median_duration_imerg_event_cells |
|---------------:|:----------|----------:|---------------------:|--------------------:|---------------------:|---------------------:|---------------------------:|----------------------:|--------------------------------:|---------------------------------:|-------------------------------------:|------------------------------------:|
|             50 | 2002-03   |      1788 |                 1075 |                1517 |                 1055 |             0.686402 |                   0.730425 |              0.54335  |                        0.322275 |                         0.47109  |                                    2 |                                   3 |
|             50 | 2018-19   |      1788 |                 1626 |                1644 |                 1585 |             0.940653 |                   0.944072 |              0.655022 |                        0.27571  |                         0.596215 |                                    4 |                                   4 |
|            100 | 2002-03   |      1788 |                  331 |                 710 |                  329 |             0.462079 |                   0.785794 |              0.451482 |                        0.717325 |                         0.559271 |                                    2 |                                   2 |
|            100 | 2018-19   |      1788 |                  446 |                1190 |                  417 |             0.342084 |                   0.551454 |              0.353945 |                        0.390887 |                         0.441247 |                                    3 |                                   2 |
|            150 | 2002-03   |      1788 |                  194 |                 360 |                  189 |             0.517808 |                   0.901566 |              0.532086 |                        0.820106 |                         0.772487 |                                    2 |                                   1 |
|            150 | 2018-19   |      1788 |                  178 |                 463 |                  170 |             0.360934 |                   0.831655 |              0.432139 |                        0.458824 |                         0.752941 |                                    3 |                                   1 |
|            200 | 2002-03   |      1788 |                  108 |                 155 |                  102 |             0.63354  |                   0.967002 |              0.474138 |                        0.823529 |                         0.568627 |                                    3 |                                   1 |
|            200 | 2018-19   |      1788 |                  125 |                 194 |                   99 |             0.45     |                   0.932327 |              0.373272 |                        0.575758 |                         0.919192 |                                    2 |                                   1 |

These are two selected wet seasons, not a long-term climatology. Agreement depends strongly on threshold and season; peak-month agreement is much weaker than event-presence overlap.

### Three-product and MERRA-2 analyses

- Three-product point panel: 76 locations × 15 selected months (1,140 rows). Pair summaries and interpolation sensitivity are present.
- MERRA-2 seasonal table: 24 seasons; point temporal table: 76 locations. The wider MERRA-2 comparison includes 24 October–April seasons at 76 locations.
- The outputs include spatial-block bootstrap, interpolation, event threshold, terrain and regional sensitivity products.

## Critical gaps and interpretation

1. The 15 IMERG HDF5 files listed in `outputs/reports/imerg_v07b_download_manifest.json` are absent from their expected paths. Their recorded SHA-256 values cannot be verified against local bytes. No HDF5/NetCDF IMERG granules were found in data/ or outputs/.
2. Consequently, the existing IMERG-derived CSV/figures are retained products, but their raw-input lineage cannot currently be independently reproduced. Do not describe the results as freshly verified from source granules.
3. The 76 NASA POWER responses exist, but exact API request parameters, acquisition manifest, and complete license/attribution note remain to be formalized.
4. Spatial support differs: CHIRPS 0.05°, IMERG 0.1°, MERRA-2/NASA POWER sampled at 76 points. Time windows also differ. Comparisons must state the exact sample and aggregation.
5. IMERG Final is a satellite–gauge merged estimate, not ground truth. NASA POWER/MERRA-2 is a gridded/model-derived reference, not local station observations. No independent local gauge validation is established here.
6. Static script links are candidate producers/consumers, not proof of unique file writers.

## Test status

The 24 targeted IMERG-related test modules were executed with pytest plugin autoload disabled because the environment's optional `langsmith` pytest plugin fails to import `requests_toolbelt.adapters.ssl`. Result: **93 passed, 1 third-party deprecation warning**.

## Decision

Overall group status: `PARTIALLY_REVIEWED`. Preserve current files; do not delete, move, overwrite, promote, or publish anything. Next action: restore only the 15 IMERG HDF5 granules using the manifest URLs and verify every SHA-256, then test a small isolated reproduction before any broader rerun. Document NASA POWER request parameters in parallel.
