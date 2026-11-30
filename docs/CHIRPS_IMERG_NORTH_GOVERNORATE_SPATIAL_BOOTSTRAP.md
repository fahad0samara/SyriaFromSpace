# Spatial-block robustness of northern Syrian governorate comparisons

## Question and data

This analysis tests whether the governorate-specific IMERG randomError associations differ robustly after accounting for spatial clustering. It uses the native 0.1-degree CHIRPS-IMERG matched panel, four northern/northeastern governorates, and two previously selected seven-month episodes: October 2002-April 2003 and October 2018-April 2019. The 15 months were selected for earlier comparisons and are not a random climatological sample.

Governorate labels were transferred from the 0.05-degree CHIRPS grid to native 0.1-degree IMERG centres by nearest-centre assignment, matching the prior governorate analysis. This is not exact polygon intersection; boundary-adjacent cells may be misassigned.

## Method

For each governorate and episode, partial rank correlations were computed by ranking IMERG randomError and the disagreement metric, then residualizing both against ranked log(1 + IMERG monthly precipitation) and month fixed effects. Spatial blocks were defined by floor(longitude / width) and floor(latitude / width), with widths 0.25, 0.5 and 1.0 degrees. Blocks were resampled with replacement within each governorate, retaining all seven months for each sampled block. There were 400 draws per governorate, episode, metric and block width. Pairwise contrasts subtract independently resampled governorate coefficients; the resulting ranges are exploratory sensitivity summaries, not formal tests of between-governorate differences.

## Spatial block counts

| Episode | Governorate | 0.25 deg | 0.5 deg | 1.0 deg |
|---|---|---:|---:|---:|
| 2002-03 | Al-Hasakeh | 47 | 17 | 9 |
| 2002-03 | Aleppo | 44 | 16 | 6 |
| 2002-03 | Ar-Raqqa | 37 | 14 | 4 |
| 2002-03 | Deir-ez-Zor | 50 | 17 | 8 |
| 2018-19 | Al-Hasakeh | 47 | 17 | 9 |
| 2018-19 | Aleppo | 44 | 16 | 6 |
| 2018-19 | Ar-Raqqa | 37 | 14 | 4 |
| 2018-19 | Deir-ez-Zor | 50 | 17 | 8 |

## Governorate-specific partial correlations and spatial resampling ranges

Primary metric: absolute CHIRPS-IMERG disagreement.

| Episode | Governorate | Point rho | 0.25 deg range | 0.5 deg range | 1.0 deg range |
|---|---|---:|---:|---:|---:|
| 2002-03 | Al-Hasakeh | 0.053 | -0.020 to 0.125 | -0.021 to 0.118 | -0.000 to 0.117 |
| 2002-03 | Aleppo | 0.147 | 0.045 to 0.248 | -0.014 to 0.297 | -0.101 to 0.285 |
| 2002-03 | Ar-Raqqa | 0.123 | 0.021 to 0.200 | -0.080 to 0.222 | -0.138 to 0.138 |
| 2002-03 | Deir-ez-Zor | 0.261 | 0.126 to 0.368 | -0.044 to 0.423 | -0.226 to 0.451 |
| 2018-19 | Al-Hasakeh | 0.038 | -0.041 to 0.133 | -0.038 to 0.162 | -0.021 to 0.199 |
| 2018-19 | Aleppo | 0.237 | 0.121 to 0.337 | 0.084 to 0.371 | 0.076 to 0.435 |
| 2018-19 | Ar-Raqqa | 0.101 | -0.028 to 0.222 | -0.056 to 0.200 | -0.014 to 0.225 |
| 2018-19 | Deir-ez-Zor | -0.036 | -0.095 to 0.037 | -0.099 to 0.072 | -0.088 to 0.045 |

## Pairwise governorate contrasts

A minus B. A range crossing zero does not resolve a stable directional difference under that block design. The bootstrap share is the fraction of resampled differences above zero; it is descriptive, not a p-value.

| Episode | Block width | A | B | Point difference | 95% resampling range | Share > 0 |
|---|---:|---|---|---:|---:|---:|
| 2002-03 | 0.25 | Al-Hasakeh | Aleppo | -0.095 | -0.225 to 0.021 | 0.062 |
| 2002-03 | 0.25 | Al-Hasakeh | Ar-Raqqa | -0.070 | -0.188 to 0.049 | 0.165 |
| 2002-03 | 0.25 | Al-Hasakeh | Deir-ez-Zor | -0.208 | -0.347 to -0.069 | 0.003 |
| 2002-03 | 0.25 | Aleppo | Ar-Raqqa | +0.025 | -0.100 to 0.176 | 0.672 |
| 2002-03 | 0.25 | Aleppo | Deir-ez-Zor | -0.114 | -0.263 to 0.061 | 0.098 |
| 2002-03 | 0.25 | Ar-Raqqa | Deir-ez-Zor | -0.138 | -0.290 to 0.005 | 0.030 |
| 2002-03 | 0.50 | Al-Hasakeh | Aleppo | -0.095 | -0.260 to 0.069 | 0.175 |
| 2002-03 | 0.50 | Al-Hasakeh | Ar-Raqqa | -0.070 | -0.189 to 0.155 | 0.278 |
| 2002-03 | 0.50 | Al-Hasakeh | Deir-ez-Zor | -0.208 | -0.381 to 0.100 | 0.060 |
| 2002-03 | 0.50 | Aleppo | Ar-Raqqa | +0.025 | -0.184 to 0.265 | 0.637 |
| 2002-03 | 0.50 | Aleppo | Deir-ez-Zor | -0.114 | -0.354 to 0.209 | 0.230 |
| 2002-03 | 0.50 | Ar-Raqqa | Deir-ez-Zor | -0.138 | -0.397 to 0.163 | 0.117 |
| 2002-03 | 1.00 | Al-Hasakeh | Aleppo | -0.095 | -0.251 to 0.152 | 0.163 |
| 2002-03 | 1.00 | Al-Hasakeh | Ar-Raqqa | -0.070 | -0.119 to 0.206 | 0.275 |
| 2002-03 | 1.00 | Al-Hasakeh | Deir-ez-Zor | -0.208 | -0.408 to 0.291 | 0.215 |
| 2002-03 | 1.00 | Aleppo | Ar-Raqqa | +0.025 | -0.201 to 0.379 | 0.725 |
| 2002-03 | 1.00 | Aleppo | Deir-ez-Zor | -0.114 | -0.410 to 0.395 | 0.282 |
| 2002-03 | 1.00 | Ar-Raqqa | Deir-ez-Zor | -0.138 | -0.493 to 0.322 | 0.215 |
| 2018-19 | 0.25 | Al-Hasakeh | Aleppo | -0.199 | -0.319 to -0.060 | 0.000 |
| 2018-19 | 0.25 | Al-Hasakeh | Ar-Raqqa | -0.063 | -0.213 to 0.101 | 0.225 |
| 2018-19 | 0.25 | Al-Hasakeh | Deir-ez-Zor | +0.074 | -0.051 to 0.188 | 0.900 |
| 2018-19 | 0.25 | Aleppo | Ar-Raqqa | +0.135 | -0.037 to 0.292 | 0.950 |
| 2018-19 | 0.25 | Aleppo | Deir-ez-Zor | +0.273 | 0.137 to 0.396 | 1.000 |
| 2018-19 | 0.25 | Ar-Raqqa | Deir-ez-Zor | +0.138 | -0.019 to 0.275 | 0.963 |
| 2018-19 | 0.50 | Al-Hasakeh | Aleppo | -0.199 | -0.354 to -0.017 | 0.018 |
| 2018-19 | 0.50 | Al-Hasakeh | Ar-Raqqa | -0.063 | -0.186 to 0.129 | 0.247 |
| 2018-19 | 0.50 | Al-Hasakeh | Deir-ez-Zor | +0.074 | -0.055 to 0.200 | 0.882 |
| 2018-19 | 0.50 | Aleppo | Ar-Raqqa | +0.135 | -0.042 to 0.326 | 0.932 |
| 2018-19 | 0.50 | Aleppo | Deir-ez-Zor | +0.273 | 0.085 to 0.421 | 0.998 |
| 2018-19 | 0.50 | Ar-Raqqa | Deir-ez-Zor | +0.138 | -0.040 to 0.263 | 0.927 |
| 2018-19 | 1.00 | Al-Hasakeh | Aleppo | -0.199 | -0.401 to 0.023 | 0.058 |
| 2018-19 | 1.00 | Al-Hasakeh | Ar-Raqqa | -0.063 | -0.203 to 0.142 | 0.297 |
| 2018-19 | 1.00 | Al-Hasakeh | Deir-ez-Zor | +0.074 | -0.028 to 0.256 | 0.930 |
| 2018-19 | 1.00 | Aleppo | Ar-Raqqa | +0.135 | -0.096 to 0.375 | 0.843 |
| 2018-19 | 1.00 | Aleppo | Deir-ez-Zor | +0.273 | 0.097 to 0.466 | 0.998 |
| 2018-19 | 1.00 | Ar-Raqqa | Deir-ez-Zor | +0.138 | 0.013 to 0.278 | 0.983 |

## Interpretation

The governorate-specific point estimates and leave-one-governorate-out results indicate episode-dependent composition: Deir-ez-Zor contributes strongly to the pooled northern association in 2002-03, whereas Aleppo contributes strongly in 2018-19. The spatial-block exercise assesses how sensitive these coefficients and pairwise contrasts are to resampling geographically grouped cells. It does not create independent ground observations, eliminate spatial confounding, or establish that one governorate has systematically higher product error. At 1-degree width, some governorates contain only four to nine blocks, so coarse-block ranges are especially unstable. The two episodes are selected and limited to seven months each; results cannot be generalized to all wet seasons.

IMERG randomError is an internal product estimate, not observed error; CHIRPS is not ground truth. IMERG precipitation is used as the intensity control, so mathematical dependence may remain. No causal, accuracy, validation or calibration claim is warranted.

## Reproducibility

- `src/analyze_chirps_imerg_north_governorate_spatial_bootstrap.py`
- `outputs/reports/chirps_imerg_north_governorate_spatial_intervals.csv`
- `outputs/reports/chirps_imerg_north_governorate_pairwise_contrasts.csv`
- `outputs/reports/chirps_imerg_north_governorate_spatial_block_counts.csv`
- `outputs/reports/chirps_imerg_north_governorate_spatial_bootstrap_draws.csv`
- `outputs/reports/chirps_imerg_north_governorate_bootstrap_point_estimates.csv`
- `web/chirps-imerg-north-governorate-spatial-bootstrap.png`
- `web/chirps-imerg-north-governorate-pairwise.png`
