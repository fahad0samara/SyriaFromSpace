# IMERG internal diagnostics and CHIRPS-IMERG disagreement

## Scope and data

This exploratory analysis uses the 1,788 complete-support native 0.1-degree IMERG cells and 15 previously selected months (26,820 cell-month records). CHIRPS v3 was area-aggregated to the native IMERG grid. The retained IMERG fields are gauge-relative weighting (%), random error (mm/hr), and precipitation quality index. They are product-internal diagnostics, not independent observations or ground truth.

For each cell-month, the comparison metrics are signed CHIRPS minus IMERG difference (mm/month), its absolute value, and the log CHIRPS/IMERG ratio. To reduce confounding by month-wide shifts, pooled associations are calculated after subtracting each month's median from both variables. Monthly correlations are also reported separately.

## Within-month demeaned associations

| IMERG diagnostic | Comparison metric | Spearman rho | Pearson r |
|---|---|---:|---:|
| imerg_gauge_relative_weight_pct | difference_mm | 0.064 | 0.098 |
| imerg_gauge_relative_weight_pct | absolute_difference_mm | 0.123 | 0.148 |
| imerg_gauge_relative_weight_pct | log_ratio | 0.225 | 0.076 |
| imerg_random_error_mm_hr | difference_mm | -0.317 | 0.064 |
| imerg_random_error_mm_hr | absolute_difference_mm | 0.380 | 0.469 |
| imerg_random_error_mm_hr | log_ratio | -0.072 | 0.100 |
| imerg_quality_index | difference_mm | -0.018 | 0.053 |
| imerg_quality_index | absolute_difference_mm | 0.190 | 0.178 |
| imerg_quality_index | log_ratio | 0.191 | 0.098 |

## Monthly association summary

| Diagnostic | Metric | Median monthly Spearman rho | Range | Positive months |
|---|---|---:|---:|---:|
| imerg_gauge_relative_weight_pct | difference_mm | 0.120 | -0.214 to 0.405 | 9/15 |
| imerg_gauge_relative_weight_pct | absolute_difference_mm | 0.077 | -0.130 to 0.413 | 9/15 |
| imerg_gauge_relative_weight_pct | log_ratio | 0.238 | -0.322 to 0.673 | 10/15 |
| imerg_random_error_mm_hr | difference_mm | -0.248 | -0.700 to 0.038 | 1/15 |
| imerg_random_error_mm_hr | absolute_difference_mm | 0.428 | -0.194 to 0.589 | 12/15 |
| imerg_random_error_mm_hr | log_ratio | -0.306 | -0.710 to 0.589 | 6/15 |
| imerg_quality_index | difference_mm | 0.053 | -0.315 to 0.328 | 8/15 |
| imerg_quality_index | absolute_difference_mm | 0.161 | -0.171 to 0.490 | 13/15 |
| imerg_quality_index | log_ratio | 0.184 | -0.400 to 0.640 | 10/15 |

## Spatial-block bootstrap sensitivity

The following intervals resample geographic blocks with replacement, retaining all months for each sampled block. They are sensitivity intervals, not causal or validation intervals. The selected months and geographic cells remain a restricted, dependent sample.

| Block width | Diagnostic | Metric | Blocks | rho | 95% block-bootstrap interval |
|---:|---|---|---:|---:|---:|
| 0.5-degree | imerg_gauge_relative_weight_pct | difference_mm | 94 | 0.064 | -0.062 to 0.195 |
| 0.5-degree | imerg_gauge_relative_weight_pct | absolute_difference_mm | 94 | 0.123 | 0.055 to 0.188 |
| 0.5-degree | imerg_random_error_mm_hr | difference_mm | 94 | -0.317 | -0.427 to -0.229 |
| 0.5-degree | imerg_random_error_mm_hr | absolute_difference_mm | 94 | 0.380 | 0.328 to 0.436 |
| 0.5-degree | imerg_quality_index | absolute_difference_mm | 94 | 0.190 | 0.119 to 0.256 |
| 1.0-degree | imerg_gauge_relative_weight_pct | difference_mm | 32 | 0.064 | -0.075 to 0.230 |
| 1.0-degree | imerg_gauge_relative_weight_pct | absolute_difference_mm | 32 | 0.123 | 0.008 to 0.204 |
| 1.0-degree | imerg_random_error_mm_hr | difference_mm | 32 | -0.317 | -0.461 to -0.135 |
| 1.0-degree | imerg_random_error_mm_hr | absolute_difference_mm | 32 | 0.380 | 0.300 to 0.446 |
| 1.0-degree | imerg_quality_index | absolute_difference_mm | 32 | 0.190 | 0.079 to 0.282 |

## Interpretation

The gauge-relative-weighting diagnostic has weak and month-sensitive associations with product disagreement; it does not provide a stable simple explanation of the signed difference. The random-error diagnostic shows a more consistent positive association with the absolute disagreement in many months, while its association with the signed difference is negative in most months. This is an association between an IMERG-estimated uncertainty field and inter-product disagreement, not evidence that the random-error estimate is calibrated or that IMERG is less accurate where the field is larger. The quality index is included as a secondary diagnostic and should not be interpreted as an independent quality score against observations.

## Limitations

- Only 15 previously selected months are included; they are not a random or climatologically representative sample.
- The 1,788 cells are spatially dependent; spatial-block bootstrap intervals are sensitivity checks and depend on block width and the small number of blocks.
- The gauge-relative-weighting, random-error, and quality-index fields are internal IMERG product diagnostics, not independent gauge observations.
- CHIRPS is also not ground truth. Product disagreement does not identify which product is closer to actual precipitation.
- Associations may reflect precipitation intensity, retrieval regime, season, geography, or other shared structure; no causal attribution is attempted.
- No national correction factor, calibration, or product ranking is supported by this analysis.

## Reproducibility outputs

- `src/analyze_chirps_imerg_native_diagnostics.py` - analysis and figure generation.
- `outputs/reports/chirps_imerg_native_diagnostic_associations.csv` - month-demeaned association coefficients.
- `outputs/reports/chirps_imerg_native_diagnostic_monthly_correlations.csv` - all month-level correlations.
- `outputs/reports/chirps_imerg_native_diagnostic_monthly_summary.csv` - compact monthly summary.
- `outputs/reports/chirps_imerg_native_diagnostic_spatial_block_bootstrap.csv` - 0.5-degree and 1? block-bootstrap sensitivity.
- `web/chirps-imerg-native-diagnostics.png` - diagnostic association figure.
