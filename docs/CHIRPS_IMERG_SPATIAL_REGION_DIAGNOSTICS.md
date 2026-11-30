# Spatial concentration of the IMERG randomError?disagreement association

## Question and data

This analysis asks whether the weak episode-level association between IMERG randomError and absolute CHIRPS?IMERG disagreement is spatially concentrated in broad Syrian macroregions. It uses the native 0.1? matched panel (1,788 cells per month) and the two previously selected seven-month episodes: October 2002?April 2003 and October 2018?April 2019. December 2012 is excluded.

## Spatial assignment

Macroregion and governorate labels were transferred from the existing 0.05? CHIRPS-cell assignment table to each 0.1? native IMERG cell centre using the nearest 0.05? centre. The native centres are offset from the 0.05? centres by approximately 0.03535? (median and maximum; diagonal half-cell offset). This is a nearest-centre label transfer, not a new polygon-intersection calculation. Boundary-adjacent cells may therefore inherit the nearest source-cell label. The three macroregions are analytical groupings, not official physiographic zones.

| Macroregion | Native cells |

|---|---:|
| Northern and northeastern interior | 820 |
| Southern highlands and Damascus basin | 349 |
| Western coastal and upland belt | 619 |

## Regional episode estimates

Within each region and episode, ranks of randomError and the disagreement metric were residualized against ranked log(1 + IMERG monthly precipitation) and month fixed effects. The resulting residual correlation is a partial rank association. Each episode has seven selected months; cell-months are spatially and temporally dependent.

| Macroregion | Episode | Cells | Cell-months | Metric | Raw rho | Partial rho |
|---|---|---:|---:|---|---:|---:|
| Northern and northeastern interior | 2002-03 | 820 | 5,740 | absolute_difference_mm | 0.550 | 0.119 |
| Northern and northeastern interior | 2002-03 | 820 | 5,740 | relative_absolute_difference | 0.139 | 0.149 |
| Northern and northeastern interior | 2018-19 | 820 | 5,740 | absolute_difference_mm | 0.540 | 0.139 |
| Northern and northeastern interior | 2018-19 | 820 | 5,740 | relative_absolute_difference | 0.278 | 0.128 |
| Western coastal and upland belt | 2002-03 | 619 | 4,333 | absolute_difference_mm | 0.657 | 0.058 |
| Western coastal and upland belt | 2002-03 | 619 | 4,333 | relative_absolute_difference | 0.078 | 0.053 |
| Western coastal and upland belt | 2018-19 | 619 | 4,333 | absolute_difference_mm | 0.512 | 0.040 |
| Western coastal and upland belt | 2018-19 | 619 | 4,333 | relative_absolute_difference | 0.127 | 0.042 |
| Southern highlands and Damascus basin | 2002-03 | 349 | 2,443 | absolute_difference_mm | 0.550 | -0.095 |
| Southern highlands and Damascus basin | 2002-03 | 349 | 2,443 | relative_absolute_difference | 0.094 | -0.050 |
| Southern highlands and Damascus basin | 2018-19 | 349 | 2,443 | absolute_difference_mm | 0.286 | 0.014 |
| Southern highlands and Damascus basin | 2018-19 | 349 | 2,443 | relative_absolute_difference | -0.090 | 0.020 |

## Spatial-block resampling sensitivity

Geographic blocks were resampled within each macroregion and episode (60 draws per setting when valid). Intervals are exploratory resampling sensitivity summaries, not formal confidence intervals. One-degree blocks can leave few effective blocks in smaller regions.

| Macroregion | Episode | Block width | Metric | Blocks | Valid draws | Partial rho | 95% resampling interval |
|---|---|---:|---|---:|---:|---:|---:|
| Northern and northeastern interior | 2002-03 | 0.5? | absolute_difference_mm | 50 | 60 | 0.119 | 0.018 to 0.199 |
| Northern and northeastern interior | 2002-03 | 1.0? | absolute_difference_mm | 19 | 60 | 0.119 | -0.038 to 0.220 |
| Northern and northeastern interior | 2002-03 | 0.5? | relative_absolute_difference | 50 | 60 | 0.149 | 0.029 to 0.239 |
| Northern and northeastern interior | 2002-03 | 1.0? | relative_absolute_difference | 19 | 60 | 0.149 | -0.036 to 0.265 |
| Northern and northeastern interior | 2018-19 | 0.5? | absolute_difference_mm | 50 | 60 | 0.139 | 0.047 to 0.221 |
| Northern and northeastern interior | 2018-19 | 1.0? | absolute_difference_mm | 19 | 60 | 0.139 | 0.008 to 0.264 |
| Northern and northeastern interior | 2018-19 | 0.5? | relative_absolute_difference | 50 | 60 | 0.128 | 0.043 to 0.204 |
| Northern and northeastern interior | 2018-19 | 1.0? | relative_absolute_difference | 19 | 60 | 0.128 | 0.013 to 0.255 |
| Western coastal and upland belt | 2002-03 | 0.5? | absolute_difference_mm | 37 | 60 | 0.058 | -0.003 to 0.114 |
| Western coastal and upland belt | 2002-03 | 1.0? | absolute_difference_mm | 15 | 60 | 0.058 | -0.016 to 0.176 |
| Western coastal and upland belt | 2002-03 | 0.5? | relative_absolute_difference | 37 | 60 | 0.053 | -0.022 to 0.104 |
| Western coastal and upland belt | 2002-03 | 1.0? | relative_absolute_difference | 15 | 60 | 0.053 | -0.032 to 0.167 |
| Western coastal and upland belt | 2018-19 | 0.5? | absolute_difference_mm | 37 | 60 | 0.040 | -0.075 to 0.123 |
| Western coastal and upland belt | 2018-19 | 1.0? | absolute_difference_mm | 15 | 60 | 0.040 | -0.036 to 0.116 |
| Western coastal and upland belt | 2018-19 | 0.5? | relative_absolute_difference | 37 | 60 | 0.042 | -0.076 to 0.128 |
| Western coastal and upland belt | 2018-19 | 1.0? | relative_absolute_difference | 15 | 60 | 0.042 | -0.061 to 0.125 |
| Southern highlands and Damascus basin | 2002-03 | 0.5? | absolute_difference_mm | 22 | 60 | -0.095 | -0.176 to 0.010 |
| Southern highlands and Damascus basin | 2002-03 | 1.0? | absolute_difference_mm | 9 | 60 | -0.095 | -0.193 to 0.051 |
| Southern highlands and Damascus basin | 2002-03 | 0.5? | relative_absolute_difference | 22 | 60 | -0.050 | -0.150 to 0.078 |
| Southern highlands and Damascus basin | 2002-03 | 1.0? | relative_absolute_difference | 9 | 60 | -0.050 | -0.198 to 0.142 |
| Southern highlands and Damascus basin | 2018-19 | 0.5? | absolute_difference_mm | 22 | 60 | 0.014 | -0.126 to 0.132 |
| Southern highlands and Damascus basin | 2018-19 | 1.0? | absolute_difference_mm | 9 | 60 | 0.014 | -0.077 to 0.192 |
| Southern highlands and Damascus basin | 2018-19 | 0.5? | relative_absolute_difference | 22 | 60 | 0.020 | -0.070 to 0.093 |
| Southern highlands and Damascus basin | 2018-19 | 1.0? | relative_absolute_difference | 9 | 60 | 0.020 | -0.049 to 0.198 |

## Interpretation and limitations

Regional estimates are descriptive and should not be ranked as product accuracy. A regional coefficient can change with the selected months, precipitation-intensity adjustment, spatial grouping, and block width. Month-specific raw coefficients are supplied in the companion CSV and visualized separately; they are not independent temporal replications. The analysis does not establish a physical cause or a regional retrieval mechanism.

The original months were selected for prior extreme-event comparisons, not sampled randomly from the climatology. IMERG randomError is an internal product estimate, not observed error; CHIRPS is not ground truth. Residual mathematical dependence remains because IMERG precipitation is used as the intensity control. No validation, calibration, causal or accuracy claim follows.

## Reproducibility

- `src/analyze_chirps_imerg_native_spatial_regions.py`
- `outputs/reports/chirps_imerg_native_region_episode_summary.csv`
- `outputs/reports/chirps_imerg_native_region_episode_spatial_bootstrap.csv`
- `outputs/reports/chirps_imerg_native_region_episode_monthly.csv`
- `outputs/reports/chirps_imerg_native_region_cell_counts.csv`
- `web/chirps-imerg-native-region-episode.png`
- `web/chirps-imerg-native-region-monthly.png`
