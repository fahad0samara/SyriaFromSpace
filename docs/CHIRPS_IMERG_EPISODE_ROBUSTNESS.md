# Episode-specific robustness of IMERG randomError association

## Scope and design

This analysis separates the two seven-month selected wet-season episodes (October 2002–April 2003 and October 2018–April 2019) and excludes December 2012 from both episode estimates. It uses the same native 0.1° matched-support panel, 1,788 cells per month. Within each episode, partial rank correlations relate IMERG randomError to absolute or relative absolute CHIRPS–IMERG disagreement, adjusting for ranked log(1 + IMERG precipitation) and month fixed effects. These are descriptive, selected-episode analyses, not independent validation.

## Episode estimates

| Episode | Months | Cell-months | Metric | Raw rho | Partial rho |
|---|---:|---:|---|---:|---:|
| 2002-03 | 7 | 12,516 | absolute_difference_mm | 0.582 | 0.070 |
| 2002-03 | 7 | 12,516 | relative_absolute_difference | 0.095 | 0.090 |
| 2018-19 | 7 | 12,516 | absolute_difference_mm | 0.474 | 0.057 |
| 2018-19 | 7 | 12,516 | relative_absolute_difference | 0.067 | 0.070 |

## Spatial-block resampling sensitivity

Geographic blocks were resampled 100 times within each episode, retaining all monthly observations for selected blocks. The intervals below are resampling sensitivity summaries, not formal confidence intervals; block counts are limited.

| Episode | Block width | Metric | Blocks | Valid draws | Partial rho | 95% resampling interval |
|---|---:|---|---:|---:|---:|---:|
| 2002-03 | 0.5° | absolute_difference_mm | 94 | 100 | 0.070 | -0.035 to 0.162 |
| 2002-03 | 0.5° | relative_absolute_difference | 94 | 100 | 0.090 | -0.034 to 0.185 |
| 2002-03 | 1.0° | absolute_difference_mm | 32 | 100 | 0.070 | -0.066 to 0.174 |
| 2002-03 | 1.0° | relative_absolute_difference | 32 | 100 | 0.090 | -0.065 to 0.214 |
| 2018-19 | 0.5° | absolute_difference_mm | 94 | 100 | 0.057 | 0.001 to 0.115 |
| 2018-19 | 0.5° | relative_absolute_difference | 94 | 100 | 0.070 | 0.017 to 0.130 |
| 2018-19 | 1.0° | absolute_difference_mm | 32 | 100 | 0.057 | -0.006 to 0.129 |
| 2018-19 | 1.0° | relative_absolute_difference | 32 | 100 | 0.070 | 0.006 to 0.132 |

## Leave-one-month-out sensitivity

Each episode was re-estimated seven times, omitting one month per run. This checks whether an episode-level result is dominated by a single selected month; it does not make the remaining months independent. The full results are in outputs/reports/chirps_imerg_native_episode_leave_one_month_out.csv.

| Episode | Metric | Omitted month | Remaining months | Partial rho |
|---|---|---|---:|---:|
| 2002-03 | absolute difference | 2002-10 | 6 | 0.115 |
| 2002-03 | absolute difference | 2002-11 | 6 | 0.051 |
| 2002-03 | absolute difference | 2002-12 | 6 | 0.025 |
| 2002-03 | absolute difference | 2003-01 | 6 | 0.016 |
| 2002-03 | absolute difference | 2003-02 | 6 | 0.039 |
| 2002-03 | absolute difference | 2003-03 | 6 | 0.112 |
| 2002-03 | absolute difference | 2003-04 | 6 | 0.101 |
| 2018-19 | absolute difference | 2018-10 | 6 | 0.037 |
| 2018-19 | absolute difference | 2018-11 | 6 | 0.084 |
| 2018-19 | absolute difference | 2018-12 | 6 | 0.045 |
| 2018-19 | absolute difference | 2019-01 | 6 | 0.061 |
| 2018-19 | absolute difference | 2019-02 | 6 | 0.058 |
| 2018-19 | absolute difference | 2019-03 | 6 | 0.075 |
| 2018-19 | absolute difference | 2019-04 | 6 | 0.038 |

## Month-specific raw associations

The month-specific coefficients are provided in outputs/reports/chirps_imerg_native_episode_monthly.csv. They are spatial cross-sections, not independent temporal replications.

## Interpretation and limitations

The episode split tests repeatability across two selected episodes, not general seasonal reproducibility. The original 15 months were selected for earlier event/extreme analyses, so both seven-month episodes are selection-conditioned and cannot represent all winters. The adjustment uses IMERG precipitation amount, which is part of the same product as randomError; residual mathematical dependence and unmeasured confounding remain possible. CHIRPS is not ground truth, and IMERG randomError is an internal estimate rather than observed error. No product validation, calibration, causal inference, or accuracy conclusion follows.

December 2012 is excluded from the episode estimates by design; the two episodes are 2002–03 and 2018–19 only. Spatial blocks and month fixed effects do not eliminate all spatial or temporal dependence.

## Reproducibility

- src/analyze_chirps_imerg_native_episode_robustness.py
- outputs/reports/chirps_imerg_native_episode_summary.csv
- outputs/reports/chirps_imerg_native_episode_spatial_bootstrap.csv
- outputs/reports/chirps_imerg_native_episode_leave_one_month_out.csv
- outputs/reports/chirps_imerg_native_episode_monthly.csv
- web/chirps-imerg-native-episode-sensitivity.png
- web/chirps-imerg-native-episode-leave-one-out.png
