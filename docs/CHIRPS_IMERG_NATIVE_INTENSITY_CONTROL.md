# Intensity-controlled IMERG diagnostic analysis

## Question and scope

This follow-up tests whether the positive association between IMERG randomError and absolute CHIRPS-IMERG disagreement remains after comparing cells with similar IMERG monthly precipitation. It uses the same selected 15 months, 1,788 complete-support native 0.1-degree cells per month, and 26,820 cell-month records. IMERG monthly precipitation is used as the intensity stratifier because randomError is an IMERG internal diagnostic. This is a sensitivity analysis, not independent validation.

## Within-intensity strata

Cells were grouped by IMERG monthly precipitation: 0-25, 25-50, 50-100, 100-200, and >200 mm/month. Correlations are Spearman rank correlations between IMERG randomError (mm/hr) and product disagreement. The relative absolute difference is |CHIRPS-IMERG| divided by mean(CHIRPS, IMERG)+1 mm.

| IMERG amount (mm/month) | n | Metric | Spearman rho | Median randomError (mm/hr) | Median metric |
|---|---:|---|---:|---:|---:|
| 0-25 | 5717 | absolute_difference_mm | 0.145 | 0.007 | 7.529 |
| 0-25 | 5717 | relative_absolute_difference | -0.079 | 0.007 | 0.447 |
| 25-50 | 7671 | absolute_difference_mm | 0.184 | 0.013 | 11.921 |
| 25-50 | 7671 | relative_absolute_difference | 0.109 | 0.013 | 0.310 |
| 50-100 | 8259 | absolute_difference_mm | 0.146 | 0.018 | 19.771 |
| 50-100 | 8259 | relative_absolute_difference | 0.091 | 0.018 | 0.307 |
| 100-200 | 4452 | absolute_difference_mm | 0.213 | 0.025 | 46.069 |
| 100-200 | 4452 | relative_absolute_difference | 0.177 | 0.025 | 0.430 |
| 200+ | 721 | absolute_difference_mm | 0.275 | 0.034 | 77.833 |
| 200+ | 721 | relative_absolute_difference | 0.051 | 0.034 | 0.296 |

## Partial rank correlation

A pooled partial rank correlation was calculated by ranking the diagnostic and disagreement metric, then residualizing both against ranked log(1+IMERG monthly precipitation) and month fixed effects. This controls a monotonic intensity association and month-wide offsets, but not all spatial, retrieval, or storm-regime confounding.

| Metric | n | Partial Spearman rho | Controls |
|---|---:|---:|---|
| absolute_difference_mm | 26820 | 0.085 | log1p(IMERG monthly precipitation) + month fixed effects |
| relative_absolute_difference | 26820 | 0.098 | log1p(IMERG monthly precipitation) + month fixed effects |

## Spatial-block bootstrap

Geographic blocks were resampled with replacement while retaining all months for sampled cells. Intervals are sensitivity ranges; they are not causal estimates. Each setting uses 60 bootstrap draws when valid.

| Block width | Stratum / metric | Blocks | Valid draws | rho | 95% interval |
|---:|---|---:|---:|---:|---:|
| 0.5 degree | 0-25 | 94 | 60 | 0.145 | 0.071 to 0.228 |
| 0.5 degree | 25-50 | 94 | 60 | 0.184 | 0.105 to 0.265 |
| 0.5 degree | 50-100 | 94 | 60 | 0.146 | 0.064 to 0.212 |
| 0.5 degree | 100-200 | 94 | 60 | 0.213 | 0.104 to 0.301 |
| 0.5 degree | 200+ | 94 | 60 | 0.275 | 0.058 to 0.392 |
| 0.5 degree | ALL_PARTIAL_absolute_difference_mm | 94 | 60 | 0.085 | 0.029 to 0.145 |
| 0.5 degree | ALL_PARTIAL_relative_absolute_difference | 94 | 60 | 0.098 | 0.040 to 0.151 |
| 1.0 degree | 0-25 | 32 | 60 | 0.145 | 0.047 to 0.259 |
| 1.0 degree | 25-50 | 32 | 60 | 0.184 | 0.076 to 0.334 |
| 1.0 degree | 50-100 | 32 | 60 | 0.146 | 0.046 to 0.295 |
| 1.0 degree | 100-200 | 32 | 60 | 0.213 | 0.079 to 0.362 |
| 1.0 degree | 200+ | 32 | 60 | 0.275 | -0.015 to 0.345 |
| 1.0 degree | ALL_PARTIAL_absolute_difference_mm | 32 | 60 | 0.085 | -0.006 to 0.177 |
| 1.0 degree | ALL_PARTIAL_relative_absolute_difference | 32 | 60 | 0.098 | -0.001 to 0.189 |

## Interpretation

Controlling for IMERG precipitation intensity and month substantially attenuates the pooled association between randomError and absolute product disagreement compared with the unadjusted month-demeaned rank association reported in the companion diagnostic analysis. Within-intensity-stratum correlations remain positive but modest and vary across bins. This suggests that part of the raw association is associated with precipitation intensity; the residual association is weaker and should not be interpreted as a calibrated error relationship. The relative disagreement metric provides a complementary scale-normalized view.

Neither IMERG nor CHIRPS is ground truth. The IMERG randomError field is a product-internal estimate, not an observed error. Intensity stratification uses IMERG itself and therefore is not independent of the diagnostic. Month fixed effects and geographic block resampling do not remove all confounding. The 15 months were selected for prior comparison and are not climatologically representative. No causal, accuracy, or calibration conclusion is warranted.

## Reproducibility

- `src/analyze_chirps_imerg_native_intensity_control.py` - analysis and figure generation.
- `outputs/reports/chirps_imerg_native_intensity_strata.csv` - within-bin associations.
- `outputs/reports/chirps_imerg_native_intensity_partial_rank.csv` - intensity- and month-adjusted rank correlations.
- `outputs/reports/chirps_imerg_native_intensity_spatial_bootstrap.csv` - spatial-block sensitivity intervals.
- `web/chirps-imerg-native-intensity-control.png` - figure.
