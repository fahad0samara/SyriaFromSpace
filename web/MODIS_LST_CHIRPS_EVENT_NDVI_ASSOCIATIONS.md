# MODIS land-surface temperature, CHIRPS daily rainfall events and winter NDVI

## Research question

Do within-governorate changes in daytime/nighttime land-surface temperature co-vary with winter vegetation greenness and the structure of daily rainfall events? This is a descriptive multi-dataset association analysis, not a causal attribution study.

## Data and matching

- MODIS Terra MOD11A2.061, 8-day 1 km daytime and nighttime LST, aggregated to 14 COD-AB governorates using the existing pixel-centre zonal series.
- CHIRPS v3 RNL daily event metrics, primary definition `t1_consecutive` (at least 1 mm/day; consecutive wet days).
- MODIS NDVI winter means from the established governorate seasonal panel.
- Common panel: 336 governorate-season rows, 14 governorates and 24 winters (2001?02 through 2024?25).
- One MODIS composite date is missing in winter 2022?23; all 14 governorate rows for that winter are flagged `INCOMPLETE`. Primary analysis uses the balanced complete-case panel: 322 rows, 14 governorates and 23 winters. A sensitivity analysis includes all 24 winters.
- The strict MODIS QA means are the primary LST values. Detailed-review QA is retained only as a sensitivity check.
- NDVI and rainfall are joined by governorate and winter. Rainfall totals used for adjustment are CHIRPS daily seasonal precipitation (area-weighted governorate mean), not a different gridded rainfall product.

## Estimand and inference

For each variable, values are converted to ranks. Governorate and winter-season means are removed (two-way fixed effects), then Pearson correlation is calculated between the residualised ranks. The precipitation-adjusted estimate additionally residualises both ranked variables against ranked same-season total precipitation after the same two-way demeaning. This is a partial rank association, not a causal effect.

For seven focal pairings, 1,000 governorate-cluster bootstrap replicates resample the 14 governorate series (all 23 winters retained within each sampled governorate). Percentile intervals are descriptive cluster-resampling intervals. Fourteen clusters are few, so interval precision is limited; these are not local tests or independent-cell confidence intervals.

## Main findings

### NDVI and LST

| Pair | Within-governorate + season rho | Also adjusted for seasonal precipitation | Cluster bootstrap 95% interval, raw / adjusted |
|---|---:|---:|---|
| Day?night LST range ? NDVI | -0.526 | -0.441 | [-0.651, -0.298] / [-0.546, -0.249] |
| Nighttime LST ? NDVI | +0.298 | +0.290 | [+0.006, +0.392] / [-0.004, +0.391] |
| Daytime LST ? NDVI | -0.364 | -0.275 | [-0.544, -0.092] / [-0.432, -0.050] |

Daytime LST is negatively associated with winter NDVI after removing governorate and winter fixed effects. Nighttime LST is positively associated, but its precipitation-adjusted cluster interval narrowly includes zero. The day?night LST difference has the strongest negative association with NDVI among these measures, and its cluster intervals remain below zero after precipitation adjustment. These are seasonal covariation patterns; they do not establish that vegetation cools surfaces or that temperature controls vegetation.

### Rainfall-event structure and daytime LST

| Pair | Within-governorate + season rho | Also adjusted for seasonal precipitation | Cluster bootstrap 95% interval, raw / adjusted |
|---|---:|---:|---|
| Mean event duration ? daytime LST | -0.115 | -0.003 | [-0.264, +0.036] / [-0.110, +0.113] |
| Event count ? daytime LST | -0.241 | -0.121 | [-0.328, -0.129] / [-0.239, -0.034] |
| Longest dry spell ? daytime LST | +0.105 | +0.020 | [+0.025, +0.198] / [-0.056, +0.151] |
| Wet-day frequency ? daytime LST | -0.306 | -0.133 | [-0.453, -0.114] / [-0.273, +0.010] |

Wet-day frequency and event count have negative associations with daytime LST in the two-way within-panel comparison. After adjustment for total seasonal precipitation, the wet-day frequency interval crosses zero, whereas the event-count association remains negative in this 14-cluster bootstrap. Longest dry spell and mean event duration show weak/uncertain associations with daytime LST.

## QA and missing-date sensitivity

| LST series | Coverage | Daytime LST?NDVI rho | Nighttime LST?NDVI rho | Day?night difference?NDVI rho |
|---|---|---:|---:|---:|
| Strict QA ? 23 complete winters | 322 governorate-seasons | -0.364 | +0.298 | -0.526 |
| Strict QA ? all 24 winters | 336 governorate-seasons | -0.375 | +0.316 | -0.537 |
| Detailed-review QA ? 23 complete winters | 322 governorate-seasons | -0.381 | +0.307 | -0.538 |

The signs and broad magnitudes of the NDVI?LST associations are similar when the single incomplete winter is included and when detailed-review QA replaces strict QA (daytime -0.381, nighttime +0.307, day?night difference -0.538). After seasonal-precipitation adjustment, the corresponding detailed-review correlations are -0.287, +0.311 and -0.453. This supports measurement/coverage sensitivity, but does not resolve temporal dependence or unmeasured confounding.

## Data quality

- Among complete governorate-season rows, strict-QA valid dates vary: minimum 18 of 27 daytime composites and 21 of 27 nighttime composites. Source-date completeness does not mean every composite has valid strict-QA observations.
- MODIS LST is land-surface skin temperature, not 2-m air temperature. Clear-sky sampling and QA filtering can create seasonal selection effects.
- NDVI minimum valid months in the complete panel is 2 of 7. Seasonal NDVI availability varies; the NDVI source is not a continuous daily vegetation measurement.
- The 14 governorates are administrative reporting units, not independent climate experiments. Two-way fixed effects remove time-invariant governorate differences and common winter shocks, but not all local time-varying confounders.
- Cluster bootstrap resamples only 14 governorates; intervals should be read cautiously.
- CHIRPS v3 RNL daily timing is disaggregated from pentadal totals using ERA5 daily precipitation. Event timing is not independent local daily gauge evidence.
- No in-situ temperature or NDVI validation, crop-yield validation, causal inference, or drought impact attribution is claimed.

## Conclusion

The strongest robust descriptive pattern is a negative within-governorate association between winter NDVI and daytime-minus-nighttime LST contrast. Daytime LST is negatively associated with NDVI, while nighttime LST is positively associated but less certain after precipitation adjustment. Rainfall-event frequency/count covary with daytime LST, but part of the wet-day association is attenuated when total seasonal precipitation is controlled. These results motivate finer spatial and phenological work; they are not causal conclusions.

## Reproducibility

- Script: `src/analyze_modis_lst_chirps_event_ndvi.py`
- Joined panel: `outputs/reports/modis_lst_chirps_event_ndvi_joined.csv`
- Association table: `outputs/reports/modis_lst_chirps_event_ndvi_associations.csv`
- Governorate-cluster bootstrap: `outputs/reports/modis_lst_chirps_event_ndvi_governorate_bootstrap.csv`
- QA/missing-season sensitivity: `outputs/reports/modis_lst_chirps_event_ndvi_sensitivity.csv`
- Seed: `20261201`; 1,000 governorate-cluster bootstrap replicates.
