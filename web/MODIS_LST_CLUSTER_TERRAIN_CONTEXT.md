# Terrain context of the exploratory MODIS LST spatial partitions

## Scope and spatial coverage

This is a supplementary terrain-context check, not an independent validation of the clusters. The locally available Copernicus DEM GLO-30 tiles cover four 1° tiles spanning approximately 35.0–37.0°E and 34.0–36.0°N. The terrain table contains 712 CHIRPS grid cells; matching the two cluster partitions yields 674 unique cells. These represent only a western/central Syrian subset of the 6,967 cells used in the clustering (9.7%). They do not cover the northeast, most of the east, or the southernmost parts of Syria. Results must not be extrapolated to all Syria.

Elevation and slope values were matched by rounded CHIRPS grid-cell centre (0.0001° key); no resampling, interpolation, or extrapolation was performed in this phase. The underlying Copernicus DEM is a digital surface model, so elevation can include buildings and vegetation effects. Slope is derived from the DEM source processing used in the existing terrain table. The comparison uses medians and interquartile ranges plus descriptive rank associations. Mann–Whitney p-values are written to the CSV only as diagnostics and are not treated as inferential evidence because cells are spatially dependent and the subset is geographically restricted.

## Cluster profiles in the overlap

| model             |   cluster |   cells |   elevation_median_m |   elevation_q25_m |   elevation_q75_m |   slope_median_deg |   slope_q25_deg |   slope_q75_deg |   ever_ge500_share |
|:------------------|----------:|--------:|---------------------:|------------------:|------------------:|-------------------:|----------------:|----------------:|-------------------:|
| raw_cluster       |         1 |     353 |               382.84 |            262.95 |            507.13 |               2.13 |            0.90 |            7.68 |               0.25 |
| raw_cluster       |         2 |     321 |               514.36 |            339.95 |            887.19 |               5.52 |            1.83 |           13.09 |               0.36 |
| stability_cluster |         1 |     513 |               415.74 |            304.27 |            550.12 |               2.67 |            1.06 |            7.28 |               0.20 |
| stability_cluster |         2 |     161 |               510.89 |            222.65 |            873.47 |              11.69 |            2.44 |           20.70 |               0.64 |

## Descriptive associations

| model             | terrain_or_rain_metric   |   spearman_rho_with_cluster_number |   spearman_p_unadjusted_not_inferential |   cluster1_median |   cluster2_median |   median_difference_cluster1_minus_cluster2 |   cluster1_greater_probability_mwu |   n_cells |
|:------------------|:-------------------------|-----------------------------------:|----------------------------------------:|------------------:|------------------:|--------------------------------------------:|-----------------------------------:|----------:|
| raw_cluster       | elevation_m              |                              0.285 |                                   0.000 |           382.839 |           514.360 |                                    -131.520 |                              0.335 |       674 |
| raw_cluster       | slope_deg                |                              0.228 |                                   0.000 |             2.128 |             5.516 |                                      -3.387 |                              0.368 |       674 |
| raw_cluster       | max_monthly_mm           |                              0.046 |                                   0.236 |           311.032 |           378.944 |                                     -67.911 |                              0.474 |       674 |
| raw_cluster       | months_ge500             |                              0.154 |                                   0.000 |             0.000 |             0.000 |                                       0.000 |                              0.427 |       674 |
| stability_cluster | elevation_m              |                              0.077 |                                   0.046 |           415.742 |           510.888 |                                     -95.146 |                              0.448 |       674 |
| stability_cluster | slope_deg                |                              0.295 |                                   0.000 |             2.672 |            11.690 |                                      -9.018 |                              0.300 |       674 |
| stability_cluster | max_monthly_mm           |                              0.340 |                                   0.000 |           290.038 |           595.481 |                                    -305.444 |                              0.270 |       674 |
| stability_cluster | months_ge500             |                              0.437 |                                   0.000 |             0.000 |             1.000 |                                      -1.000 |                              0.259 |       674 |

## Interpretation and limitations

In this restricted overlap, the second cluster tends to occupy higher and/or steeper terrain than cluster 1, especially under the LOSO-stability partition. This is a descriptive geographic contrast only. It does not show that terrain causes the LST–NDVI or rainfall-event associations, nor that elevation or slope independently explains the nationwide partitions. The two partitions were fitted globally, but terrain coverage is spatially incomplete; local terrain distributions can therefore reflect the particular west/central subset. Land cover, latitude, climate gradients, irrigation, phenology, and spatial autocorrelation remain potential confounders. No national terrain conclusion is justified until complete DEM coverage is processed and compared using a pre-specified spatially aware design.

## Reproducibility

Source table: `outputs/reports/chirps_terrain_all_grid_cells.csv`. Cluster input: `web/assets/modis_lst_multivariate_patterns/raw_vs_stability_cell_assignments.csv`. Script: `src/analyze_modis_lst_cluster_terrain_context.py`. Published CSVs preserve the matched cells, cluster profiles, and descriptive association metrics.
