# Spatially co-located CHIRPS rainfall-event and MODIS NDVI analysis (2001-2025)

## Purpose and spatial support

This phase replaces governorate-only matching with a common spatial support. The daily CHIRPS v3 RNL event metrics are retained on their native 0.05-degree grid. MODIS MOD13Q1.061 winter NDVI composites (October-April median, DetailedQA screened) are aggregated from the native MODIS sinusoidal grid into the corresponding CHIRPS cell footprints. Cell boundaries are constructed from the published CHIRPS grid-centre coordinates (0.05-degree spacing), densified before transformation to the MODIS sinusoidal CRS, and rasterized by MODIS pixel centres. No rainfall data are downscaled to the MODIS 231.66 m grid.

The rasterized footprints cover 3,502,382 MODIS pixel centres across 7,428 CHIRPS cells. Across the 24 winter seasons, 3,416,462 MODIS pixels per season are valid on average (97.55% of rasterized pixels); an average of 7,383 cells per season has at least one valid MODIS NDVI pixel. The analysis retains cell-class-season means with at least 10 valid MODIS pixels. The all-pixel panel has 177,036 cell-season pairs across 7,380 cells and 24 seasons.

## Main panel association: cell and season fixed effects

For the primary `t1_consecutive` event definition (wet day >=1 mm/day), Spearman rank variables were residualized for CHIRPS cell and winter-season fixed effects using alternating projections. The resulting coefficient measures whether within-cell deviations over time and within-season deviations across cells co-vary. A second coefficient additionally residualizes the rank of the cell-season precipitation total. It is a partial rank association, not a causal or independent validation statistic.

| Cell-wide rainfall metric | Two-way fixed-effect rank association | Additionally controlling cell-season total precipitation |
|---|---:|---:|
| Wet-day frequency | +0.118 | -0.010 |
| Event count | +0.044 | -0.042 |
| Longest dry spell | -0.018 | +0.016 |
| Top-event share | +0.007 | +0.021 |
| Mean event duration | +0.091 | +0.040 |

The associations are small after accounting for both fixed effects, and are near zero after controlling for seasonal precipitation totals. This indicates that much of the apparent rainfall-event / NDVI co-variation may be shared with total seasonal rainfall. The analysis does not isolate a causal effect of event timing or distribution.

Event-definition sensitivity for the all-pixel panel (two-way fixed effects and seasonal precipitation control):

| Event definition | Wet-day frequency | Event count | Longest dry spell | Mean event duration | Top-event share |
|---|---:|---:|---:|---:|---:|
| >=0.1 mm/day consecutive | +0.035 | -0.019 | -0.004 | +0.057 | +0.017 |
| >=1 mm/day consecutive (primary) | -0.010 | -0.042 | +0.016 | +0.040 | +0.021 |
| >=5 mm/day consecutive | -0.014 | -0.007 | +0.003 | +0.026 | +0.013 |
| >=1 mm/day with one-day bridge | -0.010 | -0.032 | +0.016 | +0.012 | -0.012 |

The weak, near-zero coefficients persist across the four event definitions. Mean event duration has the largest positive residual association (0.012 to 0.057), still small in magnitude.

## Land-cover-stratified NDVI within each CHIRPS footprint

WorldCover 2021 v200 modal classes were categorically aligned to the exact MODIS national grid using nearest-neighbour resampling. For each CHIRPS footprint, MODIS NDVI was averaged separately over valid pixels belonging to each fixed land-cover class. Rainfall metrics remain the same cell-wide exposure for all classes; they are not computed separately inside each class.

Primary `t1_consecutive` partial rank associations after cell and season fixed effects and control for cell-season total precipitation:

| Land-cover stratum | Cells represented | Wet-day frequency | Event count | Longest dry spell | Mean event duration | Top-event share |
|---|---:|---:|---:|---:|---:|---:|
| Tree cover | 508 | +0.004 | +0.084 | -0.075 | -0.043 | +0.004 |
| Shrubland | 286 | +0.018 | +0.113 | -0.055 | -0.036 | -0.026 |
| Grassland | 3,954 | -0.018 | -0.052 | +0.044 | +0.037 | +0.040 |
| Cropland | 3,652 | +0.016 | -0.012 | +0.032 | +0.043 | +0.014 |
| Built-up | 1,080 | +0.027 | -0.003 | +0.012 | +0.035 | -0.021 |
| Bare / sparse vegetation | 5,254 | -0.000 | -0.038 | -0.001 | +0.041 | -0.000 |

These class-specific coefficients are generally small and mixed in sign after seasonal precipitation control. They should not be interpreted as a ranking of ecological sensitivity. Built-up pixels can contain mixed urban vegetation; WorldCover 2021 is a fixed historical stratification, not a time-varying land-cover record. Herbaceous wetland was not interpreted because it had only 10 cells meeting the 10-pixel minimum.

## Spatial heterogeneity: cellwise temporal correlations

For each CHIRPS cell, the 24-season series was correlated with its own cell-aggregated NDVI series. At least 18 paired seasons were required; 7,375 cells met this criterion.

| Cellwise metric | Median Spearman rho | Positive cells |
|---|---:|---:|
| Wet-day frequency vs NDVI | +0.272 | 83.3% |
| Longest dry spell vs NDVI | -0.236 | 13.5% |

After partial rank control for each cell's seasonal precipitation total, the median coefficients were -0.074 for wet-day frequency (63.0% negative) and -0.068 for longest dry spell (65.0% negative). The reversal/attenuation demonstrates how strongly these local associations depend on seasonal rainfall totals. Cellwise maps are descriptive: adjacent cells are spatially dependent, and 24 seasons is a short time series for local correlation estimates.

## Figures and outputs

- `web/chirps-v3-rnl-spatial-ndvi-cell-correlations.png`: cellwise temporal association maps, raw and controlling seasonal totals.
- `web/chirps-v3-rnl-spatial-ndvi-landcover-fixed-effects.png`: land-cover-stratified two-way fixed-effect partial rank coefficients.
- `spatial_cell_season_landcover_ndvi.csv`: NDVI means and valid MODIS pixel counts per CHIRPS cell, season and class.
- `spatial_rainfall_ndvi_cell_panel.csv`: merged rainfall and NDVI panel.
- `spatial_rainfall_ndvi_associations.csv`: cell/season fixed-effect associations and precipitation-control sensitivity across four event definitions.
- `spatial_cellwise_temporal_ndvi_correlations.csv`: per-cell 24-season correlations.
- `spatial_cellwise_governorate_summary.csv`: descriptive governorate summaries of cellwise correlations.
- `spatial_modis_cell_coverage.csv` and `spatial_rainfall_ndvi_metadata.json`: spatial support and provenance diagnostics.

## Limitations

1. CHIRPS v3 RNL daily values use ERA5 daily precipitation to partition pentadal CHIRPS v3 totals. Daily event timing, intensity, event duration, and dry-spell timing are derived temporal disaggregation, not independent daily gauge observations.
2. No comprehensive in-country daily rain-gauge network is available for independent validation. CHIRPS and MODIS are not ground truth.
3. MODIS pixels are aggregated to 0.05-degree CHIRPS footprints; the 231.66 m NDVI grid does not provide 231.66 m rainfall information.
4. The cellwise rainfall exposure is repeated for each land-cover stratum within the same CHIRPS footprint. This is not a class-specific rainfall measurement or an ecological treatment comparison.
5. WorldCover 2021 is fixed for all 24 historical seasons and does not represent historical land-cover conversion, crop rotation, irrigation change, or urban expansion.
6. MODIS NDVI is affected by phenology, irrigation, crop calendars, management, temperature, soil, clouds, and snow. These factors are not fully controlled.
7. Fixed effects and precipitation partial ranks do not remove spatial autocorrelation, serial dependence, or all confounding. No causal inference, crop yield/loss estimate, drought impact estimate, or forecast is supported.
8. Cellwise correlations use 24 seasons and are exploratory. Governorate samples are highly unequal; Damascus, Quneitra, Tartous and Lattakia have particularly few 0.05-degree cells in this panel.

## Reproducibility

Main script: `src/analyze_chirps_v3_rnl_event_spatial_ndvi.py`. Cellwise mapping script: `src/analyze_chirps_v3_rnl_event_spatial_ndvi_maps.py`.

### Current workspace reproducibility audit (2026-12-15)

The published result tables and metadata remain present, but the original intermediate inputs are not all retained in the current workspace:

- `cell_season_event_metrics.csv` is absent. It is the rainfall input required by the spatial NDVI script. The source CHIRPS daily array, dates, grid and ADM1 boundary files remain available, so this table can be re-derived, but that is a new processing run rather than recovery of an archived copy.
- `spatial_cell_season_landcover_ndvi.csv` and `spatial_rainfall_ndvi_cell_panel.csv` are absent.
- The script currently points to `data/processed/modis_national/NDVI_{season}.tif`; that folder is an empty legacy placeholder. The current MODIS source composites are 48 seasonal tile rasters (two tiles per season) under `data/processed/modis_codab_winter/`. The script's raster input must be adapted to those existing tiles before it can be rerun.
- `cell_governorate_lookup.csv` is absent but can be regenerated from the retained CHIRPS grid and ADM1 boundary. `event_catalogue.csv` is also absent (11,392,849 events in the original metadata) and is not required directly for the spatial NDVI panel.
- The current spatial outputs and this report document the previous analysis, but the original run parameters/logs were not found in the repository history. Treat the results as retained products with incomplete end-to-end reproducibility, not as a fully reproducible pipeline.

No data were regenerated during this audit.


### Safe rebuild constraint

`src/analyze_chirps_v3_rnl_daily_events.py` deletes four existing output files (`cell_season_event_metrics.csv`, `event_catalogue.csv`, `governorate_season_event_metrics.csv`, `national_season_event_metrics.csv`) at startup. Do not run it against the production output folder. Any recovery run must use an isolated output directory, compare outputs against retained products, and promote only specifically approved missing files after QA. The large event catalogue should be omitted from a minimal recovery path unless event-level records are required.


## Isolated reconstruction and spatial NDVI analysis (2026-12-15)

The missing intermediates were reconstructed in `outputs/work/chirps_v3_rnl_rebuild_20261215/`; the production report directory was not modified. The daily CHIRPS event metrics were re-derived using the original `event_runs` and `longest_run` functions, and the 7,428-cell governorate lookup was regenerated from the retained grid and ADM1 boundary. The large `event_catalogue.csv` was intentionally not generated.

The two existing MODIS tiles were mosaicked for each of the 24 winters, and WorldCover 2021 was aligned categorically to the MODIS grid. The resulting NDVI panel contains 536,381 cell-season-class records; the rainfall–NDVI panel contains 2,145,524 records across four event definitions. Boundary-normalized valid MODIS coverage (pixel centres inside both CHIRPS cell footprints and the COD-AB study boundary) ranges from 99.43% to 99.49%. The earlier 98.70–98.77% figure used the rectangular mosaic extent as denominator and included some out-of-boundary centres.

For the primary `t1_consecutive` definition, two-way cell/season fixed-effect partial-rank associations for the all-pixel panel were: wet-day frequency +0.1189 before, and -0.0103 after, controlling seasonal precipitation; event count +0.0456 / -0.0417; longest dry spell -0.0188 / +0.0149; top-event share +0.0064 / +0.0207; mean event duration +0.0912 / +0.0392. These small coefficients are descriptive, not causal. Cellwise raw wet-day-frequency/NDVI correlations were positive in 83.4% of cells (median +0.2729); after seasonal-total control, 62.9% were negative (median -0.0723).

The regenerated national aggregates match retained products to numerical precision (maximum absolute difference approximately 1.14e-13). The cellwise panel includes 7,425 cells, with 7,420 complete 24-season series. Governorate summaries are descriptive; Damascus has only five cells. The new maps are `spatial_cellwise_ndvi_association_maps.png` and `landcover_partial_association_heatmap.png`.

Important limitations remain: CHIRPS daily timing is ERA5-driven disaggregation of pentadal totals; no comprehensive local gauge validation is available; WorldCover 2021 is fixed across historical seasons; rainfall remains cell-wide when stratified by land cover; fixed effects do not remove all spatial/temporal dependence or confounding. No causal inference is supported.

Status: `ANALYSIS_COMPLETE_ISOLATED_REVIEW_PENDING`. Outputs remain under `outputs/work/`; no production promotion, original-data modification, deletion, Git commit/push, or deployment was performed.

## Final scientific and visual QA review (2026-12-15)

The isolated reconstruction was checked against the actual CSV outputs and figures:

- Key uniqueness passed: no duplicate `(cell_id, season, configuration)` keys in the 713,088-row rainfall event table; no duplicate `(cell_id, season, class_code)` keys in the 536,381-row NDVI table; and no duplicate `(configuration, season, cell_id, class_code)` keys in the 2,145,524-row joined panel.
- The primary all-pixel `t1_consecutive` panel contains 178,116 cell-season pairs across 7,425 cells and 24 seasons. This differs from the earlier retained panel (177,036 pairs / 7,380 cells); the isolated reconstruction uses both MODIS seasonal tiles and achieves 99.43–99.49% valid-pixel coverage after boundary-normalizing the denominator. The historical Natural Earth series is 99.42–99.49% on its own boundary. Treat the earlier tables as a historical run, not as the exact current reconstruction.
- Recomputed two-way fixed-effect partial-rank coefficients match the CSV. For wet-day frequency, event count, longest dry spell, top-event share and mean event duration, coefficients before / after seasonal precipitation control are respectively `+0.118903 / -0.010252`, `+0.045644 / -0.041671`, `-0.018827 / +0.014897`, `+0.006392 / +0.020689`, and `+0.091206 / +0.039162`.
- Alternating-projection residualization reached the configured `1e-9` tolerance in six iterations for the primary wet-day, event-count, longest-dry-spell and top-event-share variables and for NDVI/seasonal precipitation. Mean event duration did not cross that strict tolerance within 100 iterations; however, its raw and precipitation-controlled coefficients were unchanged to floating-point precision when independently extended to 1,000 iterations. This is recorded as a numerical convergence note, not a substantive change to the result.
- Cellwise correlations: 7,420 cells have sufficient paired seasons (at least 18); five cells have fewer than 18 and are excluded from correlation summaries. Wet-day-frequency raw median rho is `+0.272876` (83.41% positive), changing after seasonal-precipitation control to median `-0.072309` (62.87% negative). Longest-dry-spell raw median rho is `-0.234705` (86.44% negative), changing after control to `-0.067686` (64.91% negative).
- Current land-cover wet-day-frequency coefficients after precipitation control are: tree `+0.014379` (552 cells), shrub `+0.011648` (296), grass `-0.018208` (4,017), cropland `+0.016625` (3,696), built-up `+0.027181` (1,091), and bare/sparse `-0.000215` (5,272). Herbaceous wetland is not estimated (10 cells only). These small mixed-sign coefficients are not an ecological sensitivity ranking.
- Both generated figures were visually inspected. Syria/admin boundaries and the 0.05-degree cell pattern are legible, the four map panels use a consistent diverging scale, and the land-cover heatmap labels and coefficients are readable. No obvious spatial misalignment was observed.

Interpretation remains exploratory: no causal inference, no independent local gauge validation, and no correction for all spatial/serial dependence. The five sparse cellwise records and Damascus's five-cell governorate sample must not support local ranking claims. `event_catalogue.csv` remains intentionally unbuilt. Outputs remain in `outputs/work/`; no production files were promoted or altered.

Status remains `PARTIALLY_REVIEWED` for the overall group because legacy product lineage and the final production-promotion decision remain open.


### Boundary-normalized MODIS coverage audit (2026-12-15)

A pixel-centre intersection audit found that the previous rectangular-extent shares were not directly comparable across the COD-AB and Natural Earth boundaries. With the denominator restricted to MODIS pixel centres inside both the CHIRPS footprints and the relevant study boundary, current COD-AB coverage is 99.4256–99.4932%, while the historical Natural Earth series is 99.4181–99.4862%; seasonal differences are only +0.0062 to +0.0075 percentage points. The historical rasters remain unavailable for pixelwise comparison, and the cell support differs (7,425 versus 7,380). See `outputs/work/chirps_v3_rnl_rebuild_20261215/modis_two_tile_boundary_normalized_coverage.csv`.
