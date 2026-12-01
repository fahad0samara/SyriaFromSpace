# Exploratory multivariate spatial pattern clusters: MODIS LST, NDVI and CHIRPS rainfall events

## Scope and method

Cellwise temporal association features were assembled for 6,967 CHIRPS grid cells with complete values across six relationships. Each relationship contributed four features: raw Spearman association, partial-rank association controlling same-cell seasonal precipitation and linear year, raw leave-one-season-out (LOSO) same-sign percentage, and adjusted LOSO same-sign percentage. Features were robust-standardized using the median and interquartile range, with values clipped at five IQR units. SciPy k-means (k=2–6; deterministic seed 20261201) was evaluated using mean silhouette on a reproducible 1,600-cell sample. The selected k was the highest mean silhouette.

## Cluster-number selection

|   k |   sample_n |   silhouette_mean |   minimum_cluster_n |
|----:|-----------:|------------------:|--------------------:|
|   2 |       1600 |          0.259895 |                1897 |
|   3 |       1600 |          0.148887 |                 966 |
|   4 |       1600 |          0.176004 |                 790 |
|   5 |       1600 |          0.130369 |                 727 |
|   6 |       1600 |          0.140513 |                 430 |

**Selected k = 2**, mean sampled silhouette 0.260. This is a modest separation score, so the two groups are exploratory profiles, not objectively distinct climatic regimes.

## Cluster sizes and profiles

|   pattern_cluster |   cells |   Day-night LST difference -> NDVI|raw_spearman |   Day-night LST difference -> NDVI|partial_rank_precip_year |   Daytime LST -> NDVI|raw_spearman |   Daytime LST -> NDVI|partial_rank_precip_year |   Nighttime LST -> NDVI|raw_spearman |   Nighttime LST -> NDVI|partial_rank_precip_year |   Wet-day frequency -> daytime LST|raw_spearman |   Wet-day frequency -> daytime LST|partial_rank_precip_year |   Longest dry spell -> daytime LST|raw_spearman |   Longest dry spell -> daytime LST|partial_rank_precip_year |   Event count -> daytime LST|raw_spearman |   Event count -> daytime LST|partial_rank_precip_year |
|------------------:|--------:|------------------------------------------------:|------------------------------------------------------------:|-----------------------------------:|-----------------------------------------------:|-------------------------------------:|-------------------------------------------------:|------------------------------------------------:|------------------------------------------------------------:|------------------------------------------------:|------------------------------------------------------------:|------------------------------------------:|------------------------------------------------------:|
|                 1 |    5070 |                                       -0.631423 |                                                   -0.567538 |                         -0.357708  |                                     -0.367914  |                             0.360672 |                                         0.254043 |                                     -0.0909765  |                                                  0.019903   |                                      0.0752477  |                                                  -0.0130269 |                                -0.102628  |                                            0.00480689 |
|                 2 |    1897 |                                       -0.440711 |                                                   -0.388446 |                         -0.0543478 |                                     -0.0934236 |                             0.40415  |                                         0.329992 |                                     -0.00098937 |                                                 -0.00747997 |                                      0.00049481 |                                                  -0.0522346 |                                -0.0661873 |                                           -0.0668083  |

The strongest separation is in the LST–NDVI relationship fields. Cluster 1 has a more negative median day–night LST difference association with NDVI (raw and adjusted) than cluster 2. Nighttime LST–NDVI is positive in both clusters; rainfall-event metrics versus daytime LST have weak median associations in both.

## Geographic and land-cover composition

### Macroregion shares

|   pattern_cluster |   North/northeast |   South/Damascus |   West/coastal/upland |
|------------------:|------------------:|-----------------:|----------------------:|
|                 1 |          0.522485 |         0.17002  |              0.307495 |
|                 2 |          0.315235 |         0.244597 |              0.440169 |

### Dominant land-cover shares

|   pattern_cluster |   Bare / sparse vegetation |   Built-up |   Cropland |   Grassland |   Shrubland |   Tree cover |
|------------------:|---------------------------:|-----------:|-----------:|------------:|------------:|-------------:|
|                 1 |                   0.506609 | 0.00276189 |   0.348195 |    0.123693 | 0.000986388 |    0.017755  |
|                 2 |                   0.702375 | 0.00105541 |   0.111346 |    0.140897 | 0.00211082  |    0.0422164 |

### Rook-connected components

|   pattern_cluster |   cells |   rook_components |   largest_component_cells |   largest_component_share |   components_ge_10_cells |
|------------------:|--------:|------------------:|--------------------------:|--------------------------:|-------------------------:|
|                 1 |    5070 |               122 |                      4659 |                  0.918935 |                       11 |
|                 2 |    1897 |               251 |                       381 |                  0.200843 |                       27 |

Spatial components quantify connected cells in the same cluster on the native grid. A cluster can still be geographically fragmented; cluster IDs are algorithmic labels, not named regions.

## Limitations

- Clustering is descriptive and exploratory; silhouette separation is modest and the chosen k is not a validated number of natural regimes.
- All cells have equal feature weight; land-cover dominance is based on the largest cumulative valid NDVI footprint class, and both clusters are heavily represented by bare/sparse vegetation.
- Features are cellwise temporal correlations over 23 winters; the time series is short and subject to temporal autocorrelation, phenology, irrigation, terrain, and unmeasured confounding.
- Partial rank adjustment is not causal control. LOSO sign persistence is not a confidence interval or significance test.
- Spatial autocorrelation is strong in these fields; ordinary k-means does not enforce contiguous spatial clusters. Rook component statistics expose, rather than remove, this limitation.
- The map plots CHIRPS cell centres; no administrative boundary overlay or sub-grid interpolation is implied.
