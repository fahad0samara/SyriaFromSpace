# Northern Syria governorate-level robustness of IMERG randomError association

## Aim and data

This analysis tests whether the northern/northeastern macroregion association is distributed across its four governorates or dominated by one governorate. It uses the native 0.1-degree matched panel for two previously selected seven-month episodes: October 2002-April 2003 and October 2018-April 2019. December 2012 is not included.

The four governorates are Al-Hasakeh, Aleppo, Ar-Raqqa and Deir-ez-Zor. Existing governorate labels from the 0.05-degree CHIRPS grid were transferred to native IMERG cell centres by nearest-centre matching; this is not a fresh polygon overlay. Cells near governorate boundaries may be assigned differently under exact polygon intersection.

## Method

For each governorate and episode, the ranks of IMERG randomError and the disagreement metric were residualized against ranked log(1 + IMERG monthly precipitation) and month fixed effects. The correlation between residuals is the partial rank association. The analysis reports absolute and relative absolute disagreement. It also repeats the pooled northern estimate after excluding each governorate in turn. These are sensitivity analyses, not formal tests that governorates differ.

## Governorate sample sizes

| Episode | Governorate | Native cells | Cell-months | Months |
|---|---|---:|---:|---:|
| 2002-03 | Al-Hasakeh | 209 | 1,463 | 7 |
| 2002-03 | Aleppo | 191 | 1,337 | 7 |
| 2002-03 | Ar-Raqqa | 175 | 1,225 | 7 |
| 2002-03 | Deir-ez-Zor | 245 | 1,715 | 7 |
| 2018-19 | Al-Hasakeh | 209 | 1,463 | 7 |
| 2018-19 | Aleppo | 191 | 1,337 | 7 |
| 2018-19 | Ar-Raqqa | 175 | 1,225 | 7 |
| 2018-19 | Deir-ez-Zor | 245 | 1,715 | 7 |

## Governorate-specific estimates

| Episode | Governorate | Metric | Raw rho | Partial rho |
|---|---|---|---:|---:|
| 2002-03 | Al-Hasakeh | absolute_difference_mm | 0.489 | 0.053 |
| 2002-03 | Al-Hasakeh | relative_absolute_difference | 0.148 | 0.056 |
| 2002-03 | Aleppo | absolute_difference_mm | 0.486 | 0.147 |
| 2002-03 | Aleppo | relative_absolute_difference | -0.043 | 0.154 |
| 2002-03 | Ar-Raqqa | absolute_difference_mm | 0.564 | 0.123 |
| 2002-03 | Ar-Raqqa | relative_absolute_difference | 0.120 | 0.119 |
| 2002-03 | Deir-ez-Zor | absolute_difference_mm | 0.636 | 0.261 |
| 2002-03 | Deir-ez-Zor | relative_absolute_difference | 0.304 | 0.261 |
| 2018-19 | Al-Hasakeh | absolute_difference_mm | 0.368 | 0.038 |
| 2018-19 | Al-Hasakeh | relative_absolute_difference | 0.048 | 0.034 |
| 2018-19 | Aleppo | absolute_difference_mm | 0.648 | 0.237 |
| 2018-19 | Aleppo | relative_absolute_difference | 0.453 | 0.243 |
| 2018-19 | Ar-Raqqa | absolute_difference_mm | 0.681 | 0.101 |
| 2018-19 | Ar-Raqqa | relative_absolute_difference | 0.489 | 0.124 |
| 2018-19 | Deir-ez-Zor | absolute_difference_mm | 0.500 | -0.036 |
| 2018-19 | Deir-ez-Zor | relative_absolute_difference | 0.115 | -0.022 |

## Leave-one-governorate-out results

The full northern estimate is shown alongside estimates after excluding each governorate. A stable sign and similar magnitude across omissions would indicate the pooled signal is not solely driven by one governorate. Changes in magnitude or sign indicate sensitivity to regional composition.

| Episode | Metric | Excluded governorate | Cells retained | Partial rho | Change from full |
|---|---|---|---:|---:|---:|
| 2002-03 | absolute_difference_mm | NONE | 820 | 0.119 | +0.000 |
| 2002-03 | absolute_difference_mm | Al-Hasakeh | 611 | 0.170 | +0.051 |
| 2002-03 | absolute_difference_mm | Aleppo | 629 | 0.164 | +0.045 |
| 2002-03 | absolute_difference_mm | Ar-Raqqa | 645 | 0.105 | -0.014 |
| 2002-03 | absolute_difference_mm | Deir-ez-Zor | 575 | 0.009 | -0.110 |
| 2002-03 | relative_absolute_difference | NONE | 820 | 0.149 | +0.000 |
| 2002-03 | relative_absolute_difference | Al-Hasakeh | 611 | 0.197 | +0.048 |
| 2002-03 | relative_absolute_difference | Aleppo | 629 | 0.193 | +0.044 |
| 2002-03 | relative_absolute_difference | Ar-Raqqa | 645 | 0.133 | -0.016 |
| 2002-03 | relative_absolute_difference | Deir-ez-Zor | 575 | 0.023 | -0.127 |
| 2018-19 | absolute_difference_mm | NONE | 820 | 0.139 | +0.000 |
| 2018-19 | absolute_difference_mm | Al-Hasakeh | 611 | 0.177 | +0.038 |
| 2018-19 | absolute_difference_mm | Aleppo | 629 | 0.055 | -0.084 |
| 2018-19 | absolute_difference_mm | Ar-Raqqa | 645 | 0.126 | -0.013 |
| 2018-19 | absolute_difference_mm | Deir-ez-Zor | 575 | 0.196 | +0.057 |
| 2018-19 | relative_absolute_difference | NONE | 820 | 0.128 | +0.000 |
| 2018-19 | relative_absolute_difference | Al-Hasakeh | 611 | 0.144 | +0.016 |
| 2018-19 | relative_absolute_difference | Aleppo | 629 | 0.058 | -0.069 |
| 2018-19 | relative_absolute_difference | Ar-Raqqa | 645 | 0.113 | -0.015 |
| 2018-19 | relative_absolute_difference | Deir-ez-Zor | 575 | 0.202 | +0.075 |

## Interpretation and limitations

The selected episodes were chosen for prior event comparisons, not sampled randomly from the climatology. Cell-month observations are spatially and temporally dependent; no naive p-values are used. Governorate-specific estimates are descriptive and should not be interpreted as differences in product accuracy. IMERG randomError is an internal product estimate, not observed error, and CHIRPS is not ground truth. IMERG precipitation is also used as the intensity control, so residual mathematical dependence may remain. Nearest-centre label transfer can misclassify boundary cells. No causal, validation, calibration or accuracy claim follows.

## Reproducibility

- `src/analyze_chirps_imerg_north_governorate_robustness.py`
- `outputs/reports/chirps_imerg_north_governorate_summary.csv`
- `outputs/reports/chirps_imerg_north_leave_one_governorate_out.csv`
- `outputs/reports/chirps_imerg_north_governorate_counts.csv`
- `outputs/reports/chirps_imerg_north_governorate_monthly.csv`
- `web/chirps-imerg-north-governorate.png`
- `web/chirps-imerg-north-leave-one-out.png
