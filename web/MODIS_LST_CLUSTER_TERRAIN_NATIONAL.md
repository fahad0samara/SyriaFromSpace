# Terrain context of the raw-only and LOSO-stability LST partitions

## Coverage and cloud access

Terrain was sampled for **6,967 of 6,967 clustered CHIRPS 0.05-degree cell centres**. A Copernicus DEM GLO-30 STAC search returned 48 one-degree tile items across the study bounding box (35.5–42.4°E, 32.2–37.3°N). The analysis reads the public Cloud-Optimized GeoTIFF mosaic through a remote GDAL GTI index; it does not download the full tile files.

The source mosaic was average-resampled to a 9-arcsecond grid (approximately 276.4 m north-south and 228.7 m east-west at the study-area mid-latitude). Elevation and slope were then bilinearly sampled at the 6,967 CHIRPS cell centres. Slope was derived from central differences on the resampled surface, with longitude distance adjusted by latitude.

## Cluster partitions

The raw-only model uses six cellwise raw Spearman coefficients; the LOSO-stability model uses 12 leave-one-season-out sign-persistence features. The two partitions have low agreement (ARI = 0.018). Cluster 1 in both models follows the shared post-fit label convention: the group with the more negative median raw day–night LST-difference/NDVI association. Labels are model-specific and do not define environmental classes.

## Overall terrain profiles

| model             |   cluster |   cells |   elevation_median_m |   elevation_q25_m |   elevation_q75_m |   slope_median_deg |   slope_q25_deg |   slope_q75_deg |
|:------------------|----------:|--------:|---------------------:|------------------:|------------------:|-------------------:|----------------:|----------------:|
| raw_cluster       |         1 |    2712 |               398.72 |            342.10 |            501.13 |               0.61 |            0.34 |            1.18 |
| raw_cluster       |         2 |    4255 |               514.26 |            318.87 |            698.84 |               0.54 |            0.29 |            1.15 |
| stability_cluster |         1 |    5060 |               418.83 |            334.27 |            612.07 |               0.55 |            0.30 |            1.07 |
| stability_cluster |         2 |    1907 |               543.31 |            330.45 |            744.62 |               0.65 |            0.31 |            1.50 |

## Within-macroregion and dominant-land-cover profiles

| model             | stratum_type   | stratum                  |   cluster |   cells |   elevation_median_m |   slope_median_deg |
|:------------------|:---------------|:-------------------------|----------:|--------:|---------------------:|-------------------:|
| raw_cluster       | macroregion    | North/northeast          |         1 |    1779 |               373.57 |               0.49 |
| raw_cluster       | macroregion    | North/northeast          |         2 |    1468 |               287.44 |               0.37 |
| raw_cluster       | macroregion    | South/Damascus           |         1 |     289 |               781.86 |               0.90 |
| raw_cluster       | macroregion    | South/Damascus           |         2 |    1037 |               717.26 |               0.55 |
| raw_cluster       | macroregion    | West/coastal/upland      |         1 |     644 |               447.18 |               0.99 |
| raw_cluster       | macroregion    | West/coastal/upland      |         2 |    1750 |               563.49 |               0.86 |
| raw_cluster       | dominant_class | Bare / sparse vegetation |         1 |     605 |               422.81 |               0.60 |
| raw_cluster       | dominant_class | Bare / sparse vegetation |         2 |    3294 |               535.79 |               0.49 |
| raw_cluster       | dominant_class | Cropland                 |         1 |    1558 |               383.65 |               0.51 |
| raw_cluster       | dominant_class | Cropland                 |         2 |     418 |               341.79 |               0.46 |
| raw_cluster       | dominant_class | Grassland                |         1 |     452 |               455.97 |               1.17 |
| raw_cluster       | dominant_class | Grassland                |         2 |     442 |               651.64 |               2.04 |
| raw_cluster       | dominant_class | Other (<30 cells)        |         1 |       9 |               462.07 |               0.89 |
| raw_cluster       | dominant_class | Other (<30 cells)        |         2 |      19 |               595.85 |               1.04 |
| raw_cluster       | dominant_class | Tree cover               |         1 |      88 |               268.39 |               4.68 |
| raw_cluster       | dominant_class | Tree cover               |         2 |      82 |               522.36 |               8.99 |
| stability_cluster | macroregion    | North/northeast          |         1 |    2641 |               350.56 |               0.44 |
| stability_cluster | macroregion    | North/northeast          |         2 |     606 |               294.01 |               0.37 |
| stability_cluster | macroregion    | South/Damascus           |         1 |     860 |               701.65 |               0.56 |
| stability_cluster | macroregion    | South/Damascus           |         2 |     466 |               759.04 |               0.78 |
| stability_cluster | macroregion    | West/coastal/upland      |         1 |    1559 |               499.83 |               0.85 |
| stability_cluster | macroregion    | West/coastal/upland      |         2 |     835 |               587.97 |               0.99 |
| stability_cluster | dominant_class | Bare / sparse vegetation |         1 |    2568 |               478.99 |               0.49 |
| stability_cluster | dominant_class | Bare / sparse vegetation |         2 |    1331 |               547.29 |               0.52 |
| stability_cluster | dominant_class | Cropland                 |         1 |    1756 |               379.78 |               0.49 |
| stability_cluster | dominant_class | Cropland                 |         2 |     220 |               381.16 |               0.60 |
| stability_cluster | dominant_class | Grassland                |         1 |     626 |               465.00 |               1.68 |
| stability_cluster | dominant_class | Grassland                |         2 |     268 |               750.51 |               1.58 |
| stability_cluster | dominant_class | Other (<30 cells)        |         1 |      20 |               462.22 |               0.81 |
| stability_cluster | dominant_class | Other (<30 cells)        |         2 |       8 |               691.14 |               5.13 |
| stability_cluster | dominant_class | Tree cover               |         1 |      90 |               286.93 |               4.55 |
| stability_cluster | dominant_class | Tree cover               |         2 |      80 |               464.69 |               8.36 |

## Partial rank associations after geographic and land-cover controls

Partial Spearman correlations are calculated by residualising ranked terrain and ranked cluster membership against macroregion and dominant footprint land cover. Classes with fewer than 30 cells are combined into a small “other” category. These are descriptive adjusted associations, not causal effects.

| model             | variable    |   partial_spearman_rho | controls                                                           |
|:------------------|:------------|-----------------------:|:-------------------------------------------------------------------|
| raw_cluster       | elevation_m |                 -0.108 | macroregion + dominant land-cover class; classes <30 cells grouped |
| raw_cluster       | slope_deg   |                 -0.080 | macroregion + dominant land-cover class; classes <30 cells grouped |
| stability_cluster | elevation_m |                  0.018 | macroregion + dominant land-cover class; classes <30 cells grouped |
| stability_cluster | slope_deg   |                  0.012 | macroregion + dominant land-cover class; classes <30 cells grouped |

### Macroregion-stratified spatial block bootstrap

For each block width, 500 replicates resampled spatial blocks with replacement within each macroregion. The same macroregion and land-cover controls were retained in each replicate. Intervals describe spatial resampling stability of the adjusted rank association; they do not address temporal autocorrelation in the 23-winter source series or establish causal effects.

|   block_width_deg | model             | variable    |   replicates |   median |   q025 |   q975 |   positive_share |
|------------------:|:------------------|:------------|-------------:|---------:|-------:|-------:|-----------------:|
|             0.250 | raw_cluster       | elevation_m |          500 |   -0.110 | -0.171 | -0.050 |            0.000 |
|             0.250 | raw_cluster       | slope_deg   |          500 |   -0.079 | -0.122 | -0.032 |            0.000 |
|             0.250 | stability_cluster | elevation_m |          500 |    0.017 | -0.032 |  0.068 |            0.764 |
|             0.250 | stability_cluster | slope_deg   |          500 |    0.012 | -0.029 |  0.050 |            0.700 |
|             0.500 | raw_cluster       | elevation_m |          500 |   -0.107 | -0.193 | -0.024 |            0.008 |
|             0.500 | raw_cluster       | slope_deg   |          500 |   -0.077 | -0.129 | -0.020 |            0.008 |
|             0.500 | stability_cluster | elevation_m |          500 |    0.016 | -0.072 |  0.099 |            0.662 |
|             0.500 | stability_cluster | slope_deg   |          500 |    0.010 | -0.040 |  0.067 |            0.644 |
|             1.000 | raw_cluster       | elevation_m |          500 |   -0.106 | -0.213 |  0.015 |            0.038 |
|             1.000 | raw_cluster       | slope_deg   |          500 |   -0.083 | -0.142 | -0.008 |            0.018 |
|             1.000 | stability_cluster | elevation_m |          500 |    0.014 | -0.122 |  0.117 |            0.596 |
|             1.000 | stability_cluster | slope_deg   |          500 |    0.009 | -0.060 |  0.077 |            0.586 |

## Comparison with the previously available native-resolution overlap

The earlier four-tile terrain table provides a geographically limited 674-cell overlap. It is used here only as a cross-resolution check, not as the national analysis sample.

| variable    |   overlap_cells |   spearman_rho |   cloud_median |   native_30m_median |   median_cloud_minus_native |   mean_absolute_difference |
|:------------|----------------:|---------------:|---------------:|--------------------:|----------------------------:|---------------------------:|
| elevation_m |             674 |          0.998 |        421.180 |             422.095 |                       0.138 |                      7.421 |
| slope_deg   |             674 |          0.879 |          1.974 |               3.469 |                      -1.033 |                      3.921 |

## Interpretation

The raw-only partition shows higher median elevation in cluster 2 overall, but this contrast is not consistent within macroregions: cluster 2 is lower in the north/northeast and south/Damascus, and higher in the west/coastal/upland region. Its overall median slope is slightly lower. After controlling macroregion and dominant land cover, the partial rank associations are weakly negative; the spatial block bootstrap intervals remain below zero at 0.25 and 0.5 degrees; at 1 degree the elevation interval crosses zero, while the slope interval remains narrowly below zero (upper bound -0.008).

The LOSO-stability partition shows higher overall median elevation and slope in cluster 2, but within-macroregion contrasts vary in direction. Once macroregion and dominant land cover are controlled, both adjusted associations are close to zero; all three block-width intervals cross zero. The apparent overall terrain contrast therefore does not provide evidence that terrain independently separates the stability clusters.

Neither partition should be described as a mountain/lowland classification, a climatic zone map, or a validated environmental boundary. Geographic composition, land cover, irrigation, phenology, climate gradients and spatial autocorrelation remain relevant. The analysis is exploratory and non-causal.

## Resolution validation and limitations

Copernicus DEM GLO-30 is a digital surface model (DSM), so buildings and vegetation can contribute to elevation. The 9-arcsecond average-resampled surface smooths local relief. In the 674-cell overlap with the earlier native-resolution terrain table, elevation ranks agree closely, while slope is less strongly aligned and has lower values after smoothing. The national slope values must therefore not be compared directly with native 30-m slope values as if they were the same measurement.

The underlying LST/NDVI association features use 23 complete winters and are spatially autocorrelated. The spatial block bootstrap addresses spatial resampling only; it is not a temporal confidence interval, hypothesis test, or causal estimate. The daily CHIRPS v3 RNL event timing retains the previously documented ERA5-based temporal disaggregation limitation.

## Reproducibility

Script: `src/analyze_modis_lst_cluster_terrain_national.py`. Cell-level outputs, cluster profiles, within-stratum profiles, adjusted associations, bootstrap summaries and replicate records are published under `assets/modis_lst_multivariate_patterns/terrain_national_*`. STAC collection: `cop-dem-glo-30`; GTI index: the public Digital Atlas Copernicus DEM GLO-30 index. Source DOI: [10.5270/ESA-c5d3d65](https://doi.org/10.5270/ESA-c5d3d65).
