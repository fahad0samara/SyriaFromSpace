# Full-grid CHIRPS–IMERG terrain-stratified comparison

## Scope and design

This analysis links 7,428 unique 0.05° CHIRPS grid-cell centres across Syria to Copernicus DEM GLO-30 terrain metrics and to the matched CHIRPS–IMERG Final V07B panel for 15 selected months (111,420 cell-month pairs). The selected months are Oct 2002–Apr 2003, Dec 2012, and Oct 2018–Apr 2019. They were selected for the prior extreme-event comparison and are not a random or climatologically representative sample.

Terrain was sampled at each CHIRPS cell centre from Copernicus DEM GLO-30. The source is a digital surface model (DSM), referenced to EGM2008; elevations can therefore include vegetation/building surfaces and should not be interpreted as bare-earth elevations. Metrics include nearest-native-pixel elevation, Horn 3×3 slope, Riley 8-neighbour TRI, 3×3 local elevation standard deviation, and centre-minus-neighbour-mean TPI. Terrain derivatives describe the DEM neighbourhood, not the full 0.05° rainfall cell.

For each cell, product maxima were calculated independently across the 15 months. Their difference is CHIRPS maximum minus IMERG maximum; it is not necessarily a same-month difference. Median monthly differences and ratios are also retained. Terrain quintiles are computed across the full 7,428-cell Syria grid. Associations use Spearman rank correlation; partial rank associations residualise ranked slope and response against ranked elevation, longitude and latitude. Spatial sensitivity resamples geographic blocks (0.25°, 0.5°, 1°) with replacement (250 replicates; seed 20261129).

## Coverage and terrain range

All 7,428 cells were sampled across 34 DEM tiles. There were no duplicate coordinates or missing values in elevation, slope, TRI, local roughness or TPI. Elevation ranged from -21.13 to 2,408.48 m; Horn slope ranged from 0 to 41.65° (median 1.01°). These ranges are sample-grid values and inherit the DSM/vertical-datum caveats above.

## Main findings

The slope association with cell-maximum CHIRPS-minus-IMERG difference was very small (Spearman rho = -0.0159); after rank adjustment for elevation and geographic coordinates it was +0.0082. For the cell-maximum ratio, the corresponding values were -0.0155 and -0.0069. Across 0.25°, 0.5° and 1° block bootstrap analyses, all reported 95% intervals for both unadjusted and adjusted slope associations crossed zero. This does not support a strong monotonic terrain-gradient explanation for the mapped product disagreement in this selected-month panel.

The elevation-quintile median cell-maximum differences were -29.4, -32.7, -24.7, -17.1 and -25.8 mm from lowest to highest elevation quintile. Slope-quintile medians were -23.1, -26.0, -27.8, -29.8 and -27.4 mm. The pattern is not a simple monotonic increase in CHIRPS excess with elevation or slope. The highest slope quintile contains markedly higher median product maxima for both products, but the median difference remains similar to other quintiles.

## Threshold overlap

| Threshold | CHIRPS cells | IMERG cells | Shared | Union | Jaccard |
|---:|---:|---:|---:|---:|---:|
| 200 mm | 951 | 1,176 | 853 | 1,274 | 0.670 |
| 250 mm | 666 | 604 | 563 | 707 | 0.796 |
| 300 mm | 483 | 338 | 335 | 486 | 0.689 |
| 350 mm | 384 | 169 | 169 | 384 | 0.440 |
| 400 mm | 304 | 54 | 54 | 304 | 0.178 |
| 500 mm | 206 | 0 | 0 | 206 | 0.000 |

Thresholds apply to each cell's maximum over these 15 selected months. The absence of IMERG cells at 500 mm is not a general product limit and must not be extrapolated beyond this panel.

## Interpretation and limitations

This is a spatially complete terrain join for the defined CHIRPS grid, not an independent validation of either precipitation product. The selected months are event-oriented; maximum-over-time comparisons are selection-conditioned and may compare different months between products. IMERG's native spatial support is coarser than the CHIRPS grid; regridding/interpolation does not create independent fine-scale IMERG observations. Spatial autocorrelation remains, and block bootstrap intervals are sensitivity summaries rather than proof of independence. DEM GLO-30 is a DSM, and slope/TRI/TPI are calculated from a small 3×3 neighbourhood. No causal orographic inference, gauge validation, or statement about true rainfall accuracy is warranted.

## Reproducibility outputs

- src/sample_copernicus_dem_chirps_grid.py
- src/analyze_chirps_imerg_fullgrid_terrain.py
- outputs/reports/chirps_syria_grid_copernicus_terrain.csv
- outputs/reports/chirps_imerg_fullgrid_terrain_cell_metrics.csv
- outputs/reports/chirps_imerg_fullgrid_terrain_quintile_summary.csv
- outputs/reports/chirps_imerg_fullgrid_terrain_threshold_overlap.csv
- outputs/reports/chirps_imerg_fullgrid_terrain_associations.csv
- outputs/reports/chirps_imerg_fullgrid_terrain_spatial_block_bootstrap.csv
- web/chirps-imerg-fullgrid-terrain.png

