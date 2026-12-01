# Geographic comparison: raw-correlation and LOSO-stability partitions

## Question and method

This analysis separates the two feature families implicated by the prior sensitivity audit. The raw-only model uses six cellwise raw Spearman coefficients (three LST–NDVI and three rainfall-event–daytime-LST relationships). The stability-only model uses the raw and precipitation/year-adjusted leave-one-season-out same-sign percentages for those six relationships (12 features). Both models use the same 6,967 complete CHIRPS 0.05° cells, robust median/IQR scaling with clipping at ±5 IQR, k-means++ with k=2, 150 iterations and seed 20261201. Both partitions use the same post-fit label convention: cluster 1 is the group with the more negative median raw day-night LST-difference/NDVI coefficient. This convention is for geographic comparison only; the raw coefficient is not used to fit the stability-only model. Geography is summarized by COD-AB governorate and analytical macroregion; shares are calculated within each named unit. Dominant footprint land cover is a descriptor, not a clustering feature.

## Overall comparison

- Cells: 6,967.
- Adjusted Rand index between raw-only and stability-only assignments: **0.018** (label-invariant agreement; low values indicate different partitions).
- The two models are not expected to identify identical cells because they use different information: association magnitude versus persistence of sign under omission of each winter.

### Cross-tabulation (cell counts)

|   raw_cluster |    1 |    2 |
|--------------:|-----:|-----:|
|             1 | 2436 |  276 |
|             2 | 2624 | 1631 |

### Cluster signatures (label 1 = more negative median raw day-night LST-difference/NDVI association)

| model             |   cluster |   cells |   median_daynight_raw |   median_daytime_raw |   median_nighttime_raw |   median_raw_loso_mean |   median_partial_loso_mean |   bare_sparse_share |
|:------------------|----------:|--------:|----------------------:|---------------------:|-----------------------:|-----------------------:|---------------------------:|--------------------:|
| raw_cluster       |         1 |    2712 |                -0.697 |               -0.481 |                  0.439 |                100.000 |                    100.000 |               0.223 |
| raw_cluster       |         2 |    4255 |                -0.498 |               -0.171 |                  0.328 |                 97.101 |                    100.000 |               0.774 |
| stability_cluster |         1 |    5060 |                -0.630 |               -0.357 |                  0.361 |                100.000 |                    100.000 |               0.508 |
| stability_cluster |         2 |    1907 |                -0.442 |               -0.056 |                  0.402 |                 97.101 |                     99.275 |               0.698 |

### Macroregion composition

| macroregion         |   cells |   raw_cluster1_share |   stability_cluster1_share |   same_label_share |
|:--------------------|--------:|---------------------:|---------------------------:|-------------------:|
| North/northeast     |    3247 |                0.548 |                      0.813 |              0.680 |
| South/Damascus      |    1326 |                0.218 |                      0.649 |              0.465 |
| West/coastal/upland |    2394 |                0.269 |                      0.651 |              0.518 |

### Conditional agreement within regions, land-cover classes and governorates

ARI is recalculated within each stratum after fitting both models globally. Only strata with at least 30 cells are shown; Damascus (3 cells) and Quneitra (29 cells) are excluded from the governorate comparison. These are descriptive conditional comparisons, not independent validation.
| stratum_type   | stratum                  |   cells |   adjusted_rand_index |   aligned_cell_agreement |   raw_cluster1_share |   stability_cluster1_share |
|:---------------|:-------------------------|--------:|----------------------:|-------------------------:|---------------------:|---------------------------:|
| adm1_name      | Al-Hasakeh               |     929 |                 0.028 |                    0.770 |                0.769 |                      0.984 |
| adm1_name      | Aleppo                   |     643 |                 0.114 |                    0.773 |                0.815 |                      0.862 |
| adm1_name      | Ar-Raqqa                 |     685 |                 0.221 |                    0.739 |                0.574 |                      0.797 |
| adm1_name      | As-Sweida                |     190 |                 0.005 |                    0.558 |                0.358 |                      0.611 |
| adm1_name      | Dar'a                    |     105 |                 0.028 |                    0.657 |                0.705 |                      0.819 |
| adm1_name      | Deir-ez-Zor              |     990 |                -0.037 |                    0.496 |                0.149 |                      0.633 |
| adm1_name      | Hama                     |     386 |                 0.046 |                    0.611 |                0.552 |                      0.702 |
| adm1_name      | Homs                     |    1640 |                -0.030 |                    0.476 |                0.140 |                      0.623 |
| adm1_name      | Idleb                    |     201 |                 0.025 |                    0.592 |                0.552 |                      0.920 |
| adm1_name      | Lattakia                 |      94 |                 0.093 |                    0.660 |                0.362 |                      0.532 |
| adm1_name      | Rural Damascus           |     999 |                -0.020 |                    0.422 |                0.120 |                      0.636 |
| adm1_name      | Tartous                  |      73 |                 0.028 |                    0.603 |                0.781 |                      0.438 |
| dominant_class | Bare / sparse vegetation |    3899 |                -0.046 |                    0.468 |                0.155 |                      0.659 |
| dominant_class | Cropland                 |    1976 |                 0.171 |                    0.790 |                0.788 |                      0.889 |
| dominant_class | Grassland                |     894 |                 0.065 |                    0.629 |                0.506 |                      0.700 |
| dominant_class | Tree cover               |     170 |                 0.044 |                    0.612 |                0.518 |                      0.529 |
| macroregion    | North/northeast          |    3247 |                 0.127 |                    0.680 |                0.548 |                      0.813 |
| macroregion    | South/Damascus           |    1326 |                -0.024 |                    0.465 |                0.218 |                      0.649 |
| macroregion    | West/coastal/upland      |    2394 |                -0.019 |                    0.518 |                0.269 |                      0.651 |

### Governorate composition

| governorate    |   cells |   raw_cluster1_share |   stability_cluster1_share |   same_label_share |   dominant_bare_sparse_share |
|:---------------|--------:|---------------------:|---------------------------:|-------------------:|-----------------------------:|
| Al-Hasakeh     |     929 |                0.769 |                      0.984 |              0.770 |                        0.278 |
| Aleppo         |     643 |                0.815 |                      0.862 |              0.773 |                        0.036 |
| Ar-Raqqa       |     685 |                0.574 |                      0.797 |              0.739 |                        0.517 |
| As-Sweida      |     190 |                0.358 |                      0.611 |              0.558 |                        0.511 |
| Damascus       |       3 |                0.333 |                      0.667 |              0.667 |                        0.000 |
| Dar'a          |     105 |                0.705 |                      0.819 |              0.657 |                        0.038 |
| Deir-ez-Zor    |     990 |                0.149 |                      0.633 |              0.496 |                        0.883 |
| Hama           |     386 |                0.552 |                      0.702 |              0.611 |                        0.148 |
| Homs           |    1640 |                0.140 |                      0.623 |              0.476 |                        0.843 |
| Idleb          |     201 |                0.552 |                      0.920 |              0.592 |                        0.000 |
| Lattakia       |      94 |                0.362 |                      0.532 |              0.660 |                        0.000 |
| Quneitra       |      29 |                0.897 |                      0.724 |              0.621 |                        0.000 |
| Rural Damascus |     999 |                0.120 |                      0.636 |              0.422 |                        0.851 |
| Tartous        |      73 |                0.781 |                      0.438 |              0.603 |                        0.000 |

## Interpretation

The comparison should be read as two alternative statistical partitions, not a test of which partition is true. A low ARI means the location of cells assigned to a cluster depends strongly on whether features encode raw association magnitudes or leave-one-season-out sign persistence. Differences in governorate shares can reveal geographic concentration, but administrative composition alone does not establish a physical boundary. Within-governorate variation is visible where both cluster shares are appreciable; a mixed share within a governorate indicates that the partition is not simply a governorate label. Land-cover composition is descriptive and cannot separate land-cover confounding from climate, terrain, irrigation or phenology.

## Limitations

Cellwise estimates are based on only 23 complete winters and are spatially autocorrelated. The k-means partition is not spatially constrained; adjacent cells are not independent validation units. LOSO sign persistence is not a confidence interval, hypothesis test or measure of effect size. The raw correlations are descriptive temporal associations. MODIS LST is surface skin temperature, not 2-m air temperature. CHIRPS v3 RNL daily-event timing inherits ERA5-based temporal disaggregation and is not independent daily gauge validation. Neither partition is a validated climatic/ecological zonation, causal map or forecast.

## Reproducibility

Script: `src/analyze_modis_lst_raw_vs_stability_geography.py`. Cell assignments and geographic summaries are published as CSV files under `assets/modis_lst_multivariate_patterns/`. Seed: 20261201.
