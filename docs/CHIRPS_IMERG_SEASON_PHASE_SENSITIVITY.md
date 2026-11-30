# Seasonal-phase sensitivity of IMERG randomError and product disagreement

## Purpose and sample

This analysis asks whether the association between IMERG randomError and absolute CHIRPS–IMERG disagreement differs across broad phases of the wet season. It uses the same native 0.1° complete-support panel: 1,788 cells in each of 15 previously selected months (26,820 cell-month records). The phases are early wet season (October–November), core winter (December–February), and late wet season (March–April). These are analytical calendar groupings, not independently validated climatological seasons. December 2012 remains a single selected month.

## Seasonal-phase estimates

Within each phase, ranks of randomError and the disagreement metric are residualized against ranked log(1 + IMERG monthly precipitation) and month fixed effects. The residual correlation is reported as a partial rank association. Each phase contains only 3–4 selected calendar months, so results are exploratory and should not be generalized to all winters or years.

| Phase | Months represented | Months | Cell-months | Cells | Metric | Raw rho | Partial rho |
|---|---|---:|---:|---:|---|---:|---:|
| Early wet season (Oct-Nov) | 2002-10,2002-11,2018-10,2018-11 | 4 | 7,152 | 1,788 | absolute_difference_mm | 0.501 | -0.009 |
| Early wet season (Oct-Nov) | 2002-10,2002-11,2018-10,2018-11 | 4 | 7,152 | 1,788 | relative_absolute_difference | -0.135 | -0.001 |
| Core winter (Dec-Feb) | 2002-12,2003-01,2003-02,2012-12,2018-12,2019-01,2019-02 | 7 | 12,516 | 1,788 | absolute_difference_mm | 0.497 | 0.178 |
| Core winter (Dec-Feb) | 2002-12,2003-01,2003-02,2012-12,2018-12,2019-01,2019-02 | 7 | 12,516 | 1,788 | relative_absolute_difference | -0.103 | 0.177 |
| Late wet season (Mar-Apr) | 2003-03,2003-04,2019-03,2019-04 | 4 | 7,152 | 1,788 | absolute_difference_mm | 0.384 | -0.015 |
| Late wet season (Mar-Apr) | 2003-03,2003-04,2019-03,2019-04 | 4 | 7,152 | 1,788 | relative_absolute_difference | -0.118 | 0.005 |

## Spatial-block sensitivity

Spatial blocks were resampled within each phase, retaining monthly records for each selected cell. Each setting uses 200 bootstrap draws when valid. Intervals describe resampling sensitivity, not formal inferential confidence intervals; effective spatial block counts are limited.

| Block width | Phase | Metric | Blocks | Valid draws | Partial rho | 95% resampling interval |
|---:|---|---|---:|---:|---:|---:|
| 0.5° | Early wet season (Oct-Nov) | absolute_difference_mm | 94 | 200 | -0.009 | -0.079 to 0.066 |
| 0.5° | Early wet season (Oct-Nov) | relative_absolute_difference | 94 | 200 | -0.001 | -0.072 to 0.062 |
| 0.5° | Core winter (Dec-Feb) | absolute_difference_mm | 94 | 200 | 0.178 | 0.090 to 0.270 |
| 0.5° | Core winter (Dec-Feb) | relative_absolute_difference | 94 | 200 | 0.177 | 0.066 to 0.289 |
| 0.5° | Late wet season (Mar-Apr) | absolute_difference_mm | 94 | 200 | -0.015 | -0.118 to 0.088 |
| 0.5° | Late wet season (Mar-Apr) | relative_absolute_difference | 94 | 200 | 0.005 | -0.115 to 0.115 |
| 1.0° | Early wet season (Oct-Nov) | absolute_difference_mm | 32 | 200 | -0.009 | -0.101 to 0.070 |
| 1.0° | Early wet season (Oct-Nov) | relative_absolute_difference | 32 | 200 | -0.001 | -0.088 to 0.086 |
| 1.0° | Core winter (Dec-Feb) | absolute_difference_mm | 32 | 200 | 0.178 | 0.031 to 0.300 |
| 1.0° | Core winter (Dec-Feb) | relative_absolute_difference | 32 | 200 | 0.177 | -0.009 to 0.330 |
| 1.0° | Late wet season (Mar-Apr) | absolute_difference_mm | 32 | 200 | -0.015 | -0.196 to 0.147 |
| 1.0° | Late wet season (Mar-Apr) | relative_absolute_difference | 32 | 200 | 0.005 | -0.164 to 0.168 |

## Month-level stability

Month-specific Spearman coefficients are supplied in outputs/reports/chirps_imerg_native_season_phase_monthly.csv. Each month contains one spatial cross-section of the same selected cells; months are not independent replications. Coefficient variation is descriptive, not a test of seasonal differences.

## Interpretation and limitations

Season-phase stratification does not establish that season causes diagnostic disagreement. Month fixed effects remove calendar-month offsets within each phase, while intensity adjustment controls only a monotonic association with IMERG monthly amount. This analysis cannot isolate storm type, retrieval regime, or other confounding. The same 15 months were selected for earlier event/extreme analyses; they are not a random or representative sample of the climatological wet season. Cell-month records are spatially and temporally dependent.

IMERG randomError is an internal product estimate, not observed error. CHIRPS is not ground truth either. These results do not validate either product and do not support calibration, causal or accuracy claims. Phase comparisons have different numbers of months and selected episode composition; December 2012 is only one core-winter month.

## Reproducibility

- src/analyze_chirps_imerg_native_season_phase.py
- outputs/reports/chirps_imerg_native_season_phase_summary.csv
- outputs/reports/chirps_imerg_native_season_phase_monthly.csv
- outputs/reports/chirps_imerg_native_season_phase_spatial_bootstrap.csv
- web/chirps-imerg-native-season-phase-sensitivity.png
- web/chirps-imerg-native-season-monthly-stability.png
