# Full-period IMERG randomError diagnostic association

## Scope and estimand

This analysis uses all 168 CHIRPS-available October-April months from 2001-10 to 2025-04, 1788 matched native 0.1-degree IMERG cells per month and 300,384 cell-month records. IMERG randomError is an internal product estimate (mm/hr), not observed error. CHIRPS is not ground truth.

For each month separately, randomError, disagreement and precipitation-intensity variables are converted to percentile ranks across the 1,788 spatial cells. Within-month centering removes month fixed effects. The reported partial rank association residualizes the ranked randomError and disagreement variables against ranked log(1 + precipitation intensity). Three alternative intensity controls are used: IMERG, CHIRPS and the symmetric mean of both products. This is a partial Spearman-like descriptive association, not a causal or accuracy statistic.

## Full-period point estimates

| Intensity control | Disagreement metric | Raw month-adjusted rho | Partial rank rho |
|---|---|---:|---:|
| IMERG intensity | absolute difference | 0.294 | -0.001 |
| IMERG intensity | relative absolute difference | -0.148 | -0.011 |
| IMERG intensity | signed difference | -0.330 | -0.146 |
| CHIRPS intensity | absolute difference | 0.294 | 0.187 |
| CHIRPS intensity | relative absolute difference | -0.148 | -0.034 |
| CHIRPS intensity | signed difference | -0.330 | -0.553 |
| symmetric mean intensity | absolute difference | 0.294 | 0.016 |
| symmetric mean intensity | relative absolute difference | -0.148 | -0.047 |
| symmetric mean intensity | signed difference | -0.330 | -0.420 |

## Spatial-block resampling sensitivity

Two hundred geographic-block resamples per block width; entire cell time series are retained within sampled blocks. Rank transforms are held at their full-sample within-month values and block multiplicities are used as weights. These are exploratory resampling ranges conditional on those ranks, not formal confidence intervals.

| Block width | Intensity control | Metric | Point rho | Resampling range | Draws |
|---|---|---|---:|---:|---:|
| 0.5 deg | CHIRPS intensity | absolute difference | 0.187 | 0.154 to 0.220 | 200 |
| 0.5 deg | CHIRPS intensity | relative absolute difference | -0.034 | -0.071 to 0.002 | 200 |
| 0.5 deg | IMERG intensity | absolute difference | -0.001 | -0.029 to 0.028 | 200 |
| 0.5 deg | IMERG intensity | relative absolute difference | -0.011 | -0.040 to 0.015 | 200 |
| 0.5 deg | symmetric mean intensity | absolute difference | 0.016 | -0.014 to 0.050 | 200 |
| 0.5 deg | symmetric mean intensity | relative absolute difference | -0.047 | -0.079 to -0.009 | 200 |
| 1.0 deg | CHIRPS intensity | absolute difference | 0.187 | 0.128 to 0.228 | 200 |
| 1.0 deg | CHIRPS intensity | relative absolute difference | -0.034 | -0.094 to 0.013 | 200 |
| 1.0 deg | IMERG intensity | absolute difference | -0.001 | -0.041 to 0.037 | 200 |
| 1.0 deg | IMERG intensity | relative absolute difference | -0.011 | -0.059 to 0.031 | 200 |
| 1.0 deg | symmetric mean intensity | absolute difference | 0.016 | -0.033 to 0.061 | 200 |
| 1.0 deg | symmetric mean intensity | relative absolute difference | -0.047 | -0.098 to 0.002 | 200 |

## Wet-season phase sensitivity

| Phase | Months | Intensity control | Metric | Partial rank rho |
|---|---:|---|---|---:|
| early wet season | 48 | IMERG intensity | absolute difference | 0.004 |
| early wet season | 48 | IMERG intensity | relative absolute difference | -0.037 |
| early wet season | 48 | CHIRPS intensity | absolute difference | 0.263 |
| early wet season | 48 | CHIRPS intensity | relative absolute difference | 0.053 |
| early wet season | 48 | symmetric mean intensity | absolute difference | 0.034 |
| early wet season | 48 | symmetric mean intensity | relative absolute difference | -0.036 |
| core winter | 72 | IMERG intensity | absolute difference | 0.018 |
| core winter | 72 | IMERG intensity | relative absolute difference | 0.021 |
| core winter | 72 | CHIRPS intensity | absolute difference | 0.244 |
| core winter | 72 | CHIRPS intensity | relative absolute difference | 0.019 |
| core winter | 72 | symmetric mean intensity | absolute difference | 0.094 |
| core winter | 72 | symmetric mean intensity | relative absolute difference | 0.022 |
| late wet season | 48 | IMERG intensity | absolute difference | -0.027 |
| late wet season | 48 | IMERG intensity | relative absolute difference | -0.018 |
| late wet season | 48 | CHIRPS intensity | absolute difference | 0.025 |
| late wet season | 48 | CHIRPS intensity | relative absolute difference | -0.182 |
| late wet season | 48 | symmetric mean intensity | absolute difference | -0.113 |
| late wet season | 48 | symmetric mean intensity | relative absolute difference | -0.153 |

## Leave-one-season-out sensitivity

| Intensity control | Metric | Minimum rho | Median rho | Maximum rho |
|---|---|---:|---:|---:|
| CHIRPS intensity | absolute difference | 0.176 | 0.186 | 0.199 |
| CHIRPS intensity | relative absolute difference | -0.046 | -0.035 | -0.018 |
| CHIRPS intensity | signed difference | -0.558 | -0.553 | -0.547 |
| IMERG intensity | absolute difference | -0.007 | -0.001 | 0.006 |
| IMERG intensity | relative absolute difference | -0.018 | -0.010 | -0.002 |
| IMERG intensity | signed difference | -0.153 | -0.145 | -0.141 |
| symmetric mean intensity | absolute difference | 0.007 | 0.016 | 0.028 |
| symmetric mean intensity | relative absolute difference | -0.058 | -0.048 | -0.036 |
| symmetric mean intensity | signed difference | -0.426 | -0.419 | -0.415 |

## Interpretation limits

A positive association means the IMERG internal randomError diagnostic covaries spatially with product disagreement under the specified controls. It does not show that IMERG is wrong, that CHIRPS is correct, or that the diagnostic measures observed error. The intensity controls are themselves precipitation products; CHIRPS and symmetric-mean controls reduce dependence on IMERG-only intensity but do not eliminate shared retrieval, climatological or spatial confounding. The analysis is limited to the CHIRPS-available October-April months, and temporal autocorrelation remains. The spatial bootstrap conditions on full-sample ranks, while leave-one-season-out results are descriptive stability checks. No p-values, calibration factors or product-accuracy claims are made.

## Reproducibility

- `src/analyze_chirps_imerg_full_period_diagnostics.py`
- `outputs/reports/chirps_imerg_full_period_random_error_partial_rank.csv`
- `outputs/reports/chirps_imerg_full_period_random_error_spatial_bootstrap.csv`
- `outputs/reports/chirps_imerg_full_period_random_error_phase_sensitivity.csv`
- `outputs/reports/chirps_imerg_full_period_random_error_leave_one_season_out_summary.csv`
- `web/chirps-imerg-full-period-random-error.png`
- Input: `outputs/reports/chirps_imerg_full_period_native_0p1deg_panel.csv.gz` (local generated intermediate; excluded from Git).
