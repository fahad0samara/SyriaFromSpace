# Sensitivity to the definition of precipitation intensity

## Purpose and data

This analysis tests whether the weak residual association between IMERG randomError and absolute CHIRPS–IMERG disagreement depends on using IMERG itself to define precipitation intensity. It uses the same native 0.1° matched panel: 1,788 complete-support cells in each of 15 previously selected months (26,820 cell-month records).

Three intensity controls are compared: IMERG monthly precipitation; CHIRPS monthly precipitation; and the arithmetic mean of CHIRPS and IMERG monthly precipitation. The two-product mean is a symmetric descriptive control, not an independent reference. Neither precipitation product is ground truth.

## Partial rank correlations

Both the randomError diagnostic and disagreement metric are ranked. Their ranks are residualized against ranked log(1 + monthly precipitation under the stated intensity definition) and month fixed effects; the correlation between residuals is reported. Relative absolute difference is |CHIRPS−IMERG| divided by the two-product mean plus 1 mm.

| Intensity definition | Metric | n | Partial rank correlation |
|---|---|---:|---:|
| IMERG | absolute_difference_mm | 26,820 | 0.085 |
| IMERG | relative_absolute_difference | 26,820 | 0.098 |
| CHIRPS | absolute_difference_mm | 26,820 | 0.354 |
| CHIRPS | relative_absolute_difference | 26,820 | 0.195 |
| Two-product mean | absolute_difference_mm | 26,820 | 0.203 |
| Two-product mean | relative_absolute_difference | 26,820 | 0.185 |

## Within-stratum associations

All three intensity definitions use common bins (0–25, 25–50, 50–100, 100–200, >200 mm/month). Bin membership changes with the intensity definition. These are descriptive pooled cell-month correlations, not independent samples.

| Intensity definition | Bin (mm/month) | n | Metric | Spearman rho |
|---|---|---:|---|---:|
| IMERG | 0-25 | 5,717 | absolute_difference_mm | 0.145 |
| IMERG | 0-25 | 5,717 | relative_absolute_difference | -0.079 |
| IMERG | 25-50 | 7,671 | absolute_difference_mm | 0.184 |
| IMERG | 25-50 | 7,671 | relative_absolute_difference | 0.109 |
| IMERG | 50-100 | 8,259 | absolute_difference_mm | 0.146 |
| IMERG | 50-100 | 8,259 | relative_absolute_difference | 0.091 |
| IMERG | 100-200 | 4,452 | absolute_difference_mm | 0.213 |
| IMERG | 100-200 | 4,452 | relative_absolute_difference | 0.177 |
| IMERG | >200 | 721 | absolute_difference_mm | 0.275 |
| IMERG | >200 | 721 | relative_absolute_difference | 0.051 |
| CHIRPS | 0-25 | 8,248 | absolute_difference_mm | 0.767 |
| CHIRPS | 0-25 | 8,248 | relative_absolute_difference | 0.563 |
| CHIRPS | 25-50 | 8,566 | absolute_difference_mm | 0.411 |
| CHIRPS | 25-50 | 8,566 | relative_absolute_difference | 0.251 |
| CHIRPS | 50-100 | 7,356 | absolute_difference_mm | 0.360 |
| CHIRPS | 50-100 | 7,356 | relative_absolute_difference | 0.228 |
| CHIRPS | 100-200 | 1,868 | absolute_difference_mm | 0.028 |
| CHIRPS | 100-200 | 1,868 | relative_absolute_difference | -0.131 |
| CHIRPS | >200 | 782 | absolute_difference_mm | 0.134 |
| CHIRPS | >200 | 782 | relative_absolute_difference | -0.108 |
| Two-product mean | 0-25 | 6,460 | absolute_difference_mm | 0.468 |
| Two-product mean | 0-25 | 6,460 | relative_absolute_difference | 0.321 |
| Two-product mean | 25-50 | 8,317 | absolute_difference_mm | 0.320 |
| Two-product mean | 25-50 | 8,317 | relative_absolute_difference | 0.256 |
| Two-product mean | 50-100 | 8,667 | absolute_difference_mm | 0.372 |
| Two-product mean | 50-100 | 8,667 | relative_absolute_difference | 0.310 |
| Two-product mean | 100-200 | 2,646 | absolute_difference_mm | 0.279 |
| Two-product mean | 100-200 | 2,646 | relative_absolute_difference | 0.226 |
| Two-product mean | >200 | 730 | absolute_difference_mm | 0.131 |
| Two-product mean | >200 | 730 | relative_absolute_difference | -0.067 |

## Spatial-block sensitivity

Geographic blocks were resampled with replacement while retaining monthly records for each sampled cell. Each estimate uses 60 bootstrap draws when valid. Intervals are exploratory spatial sensitivity ranges, not formal inferential confidence intervals; block counts are limited, especially at 1°.

| Block width | Intensity definition | Metric | Blocks | Valid draws | Partial rho | 95% resampling interval |
|---:|---|---|---:|---:|---:|---:|
| 0.5° | IMERG | absolute_difference_mm | 94 | 60 | 0.085 | 0.016 to 0.147 |
| 0.5° | IMERG | relative_absolute_difference | 94 | 60 | 0.098 | 0.038 to 0.164 |
| 0.5° | CHIRPS | absolute_difference_mm | 94 | 60 | 0.354 | 0.299 to 0.403 |
| 0.5° | CHIRPS | relative_absolute_difference | 94 | 60 | 0.195 | 0.128 to 0.244 |
| 0.5° | Two-product mean | absolute_difference_mm | 94 | 60 | 0.203 | 0.154 to 0.258 |
| 0.5° | Two-product mean | relative_absolute_difference | 94 | 60 | 0.185 | 0.115 to 0.234 |
| 1.0° | IMERG | absolute_difference_mm | 32 | 60 | 0.085 | 0.015 to 0.182 |
| 1.0° | IMERG | relative_absolute_difference | 32 | 60 | 0.098 | 0.013 to 0.206 |
| 1.0° | CHIRPS | absolute_difference_mm | 32 | 60 | 0.354 | 0.246 to 0.414 |
| 1.0° | CHIRPS | relative_absolute_difference | 32 | 60 | 0.195 | 0.117 to 0.258 |
| 1.0° | Two-product mean | absolute_difference_mm | 32 | 60 | 0.203 | 0.123 to 0.286 |
| 1.0° | Two-product mean | relative_absolute_difference | 32 | 60 | 0.185 | 0.102 to 0.264 |

## Interpretation and limitations

The CHIRPS-only control avoids using the same IMERG precipitation field for both randomError and intensity adjustment, but CHIRPS is itself one side of the disagreement outcome and is not statistically independent. The arithmetic mean is symmetric but includes both products and is likewise not independent.

These controls do not remove storm-regime, retrieval, spatial, or other confounding. IMERG randomError is an internal product estimate, not observed error; it is not an accuracy score. The 15 months were selected for prior event/extreme analyses and are not a representative climatological sample. Cell-month records are spatially and temporally dependent. No causal, calibration, or product-accuracy inference is warranted.

## Reproducibility

- src/analyze_chirps_imerg_intensity_definition_sensitivity.py
- outputs/reports/chirps_imerg_intensity_definition_partial_rank.csv
- outputs/reports/chirps_imerg_intensity_definition_strata.csv
- outputs/reports/chirps_imerg_intensity_definition_spatial_bootstrap.csv
- web/chirps-imerg-intensity-definition-sensitivity.png
