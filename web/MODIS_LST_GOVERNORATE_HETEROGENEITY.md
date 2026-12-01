# Governorate-scale heterogeneity in MODIS LST, CHIRPS rainfall events and winter NDVI

## Objective

Assess whether the temperature?vegetation and rainfall-event?temperature relationships previously observed in the national governorate panel are geographically consistent across Syria, or vary by governorate and broad analytical macroregion.

## Spatial support and source data

- Analysis unit: 14 COD-AB v02 administrative level-1 governorates; no 0.05-degree cell or 1-km MODIS pixel-level LST values are inferred.
- Temporal support: 23 complete winters from 2001?02 to 2024?25. The 2022?23 winter is excluded because one MOD11A2 composite date is missing across the governorate panel.
- Sample: 322 governorate-winter records (14 ? 23), using the existing joined and QA-screened MOD11A2.061 seasonal summary, CHIRPS v3 RNL daily-event indicators, and winter MODIS NDVI.
- Primary rainfall event definition: `t1_consecutive`, wet day at least 1 mm/day, with consecutive wet days forming an event.
- LST values are land-surface skin temperatures, not 2-m air temperatures.

## Estimand

For each governorate and each relationship, calculate (1) Spearman correlation across its 23 winter observations and (2) a partial rank correlation after linearly residualising both ranked variables against ranked same-season total precipitation and ranked season year. The latter controls a monotonic time-position term and same-season precipitation, but not all confounders.

Leave-one-winter-out (LOSO) stability is the percentage of 23 single-winter omissions that retain the full-series coefficient sign. This is a directional sensitivity diagnostic, not a significance test or a confidence interval. It does not remove temporal autocorrelation.

Macroregions are analytical groupings, not official physiographic regions: North/northeast (4 governorates), West/coastal/upland (5), and South/Damascus (5). Macroregional summaries are equal-governorate medians, not area-weighted estimates.

## Main geographic findings

### NDVI and land-surface temperature

| Relationship | Median raw governorate rho | Median partial rank coefficient | Governorates with same partial sign | Median LOSO sign retention, partial |
|---|---:|---:|---:|---:|
| Day?night LST difference ? NDVI | -0.671 | -0.573 | 14 negative / 0 positive | 100.0% |
| Daytime LST ? NDVI | -0.261 | -0.267 | 14 negative / 0 positive | 100.0% |
| Nighttime LST ? NDVI | +0.432 | +0.333 | 1 negative / 13 positive | 100.0% |

The day?night LST difference has a negative precipitation- and time-adjusted association with NDVI in all 14 governorates; its median partial rank coefficient is about ?0.57. The daytime LST?NDVI partial association is also negative in all 14, but is weaker (median about ?0.27). Nighttime LST?NDVI is positive in 13 governorates and slightly negative in Damascus; the median partial coefficient is positive but more heterogeneous.

The NDVI ?5-valid-month sensitivity retains the same broad signs. It has fewer seasons in some governorates (minimum 13); it is a coverage sensitivity, not a separate independent dataset.

### Rainfall-event structure and daytime LST

| Relationship | Median raw governorate rho | Median partial rank coefficient | Positive / negative partial governorates | Median LOSO sign retention, partial |
|---|---:|---:|---:|---:|
| Wet-day frequency ? daytime LST | -0.284 | -0.194 | 2 / 12 | 100.0% |
| Event count ? daytime LST | -0.243 | -0.099 | 5 / 9 | 93.5% |
| Longest dry spell ? daytime LST | +0.223 | +0.067 | 9 / 5 | 100.0% |

Wet-day frequency is negatively associated with daytime LST in most governorates, but the adjusted direction is positive in Deir-ez-Zor and As-Sweida. Event count is negative in 9 and positive in 5 governorates after adjustment, with a near-zero median. Longest dry spell shows mixed directions and a positive median, but the association is weak and spatially heterogeneous. These differences argue against one nationwide temperature response to rainfall-event structure.

## Macroregion comparison

| Macroregion | Relationship | Governorates | Median raw rho | Median partial rank coefficient | Partial signs (+/?) |
|---|---|---:|---:|---:|---:|
| North/northeast | Day?night LST difference ? NDVI | 4 | -0.757 | -0.625 | 0 / 4 raw |
| North/northeast | Daytime LST ? NDVI | 4 | -0.399 | -0.368 | 0 / 4 raw |
| North/northeast | Nighttime LST ? NDVI | 4 | +0.432 | +0.360 | 4 / 0 raw |
| North/northeast | Wet-day frequency ? daytime LST | 4 | -0.253 | -0.140 | 0 / 4 raw |
| North/northeast | Longest dry spell ? daytime LST | 4 | +0.131 | -0.164 | 3 / 1 raw |
| North/northeast | Event count ? daytime LST | 4 | -0.247 | -0.038 | 0 / 4 raw |
| North/northeast | Day?night LST difference ? NDVI (NDVI ?5 months) | 4 | -0.757 | -0.625 | 0 / 4 raw |
| North/northeast | Daytime LST ? NDVI (NDVI ?5 months) | 4 | -0.399 | -0.368 | 0 / 4 raw |
| North/northeast | Nighttime LST ? NDVI (NDVI ?5 months) | 4 | +0.432 | +0.360 | 4 / 0 raw |
| South/Damascus | Day?night LST difference ? NDVI | 5 | -0.645 | -0.506 | 0 / 5 raw |
| South/Damascus | Daytime LST ? NDVI | 5 | -0.251 | -0.167 | 0 / 5 raw |
| South/Damascus | Nighttime LST ? NDVI | 5 | +0.375 | +0.134 | 5 / 0 raw |
| South/Damascus | Wet-day frequency ? daytime LST | 5 | -0.184 | -0.189 | 1 / 4 raw |
| South/Damascus | Longest dry spell ? daytime LST | 5 | +0.214 | +0.253 | 4 / 1 raw |
| South/Damascus | Event count ? daytime LST | 5 | -0.273 | -0.172 | 0 / 5 raw |
| South/Damascus | Day?night LST difference ? NDVI (NDVI ?5 months) | 5 | -0.645 | -0.506 | 0 / 5 raw |
| South/Damascus | Daytime LST ? NDVI (NDVI ?5 months) | 5 | -0.251 | -0.169 | 0 / 5 raw |
| South/Damascus | Nighttime LST ? NDVI (NDVI ?5 months) | 5 | +0.375 | +0.134 | 4 / 1 raw |
| West/coastal/upland | Day?night LST difference ? NDVI | 5 | -0.682 | -0.571 | 0 / 5 raw |
| West/coastal/upland | Daytime LST ? NDVI | 5 | -0.121 | -0.287 | 1 / 4 raw |
| West/coastal/upland | Nighttime LST ? NDVI | 5 | +0.501 | +0.359 | 5 / 0 raw |
| West/coastal/upland | Wet-day frequency ? daytime LST | 5 | -0.306 | -0.259 | 1 / 4 raw |
| West/coastal/upland | Longest dry spell ? daytime LST | 5 | +0.263 | +0.026 | 4 / 1 raw |
| West/coastal/upland | Event count ? daytime LST | 5 | -0.212 | -0.092 | 0 / 5 raw |
| West/coastal/upland | Day?night LST difference ? NDVI (NDVI ?5 months) | 5 | -0.684 | -0.571 | 0 / 5 raw |
| West/coastal/upland | Daytime LST ? NDVI (NDVI ?5 months) | 5 | -0.121 | -0.287 | 1 / 4 raw |
| West/coastal/upland | Nighttime LST ? NDVI (NDVI ?5 months) | 5 | +0.501 | +0.359 | 5 / 0 raw |

The day?night LST contrast/NDVI relationship is negative in each macroregion, with regional median partial coefficients roughly ?0.63 in the north/northeast, ?0.57 in the west/coastal/upland group and ?0.51 in the south/Damascus group. Nighttime LST?NDVI remains positive at the regional median in all three groups. Wet-day frequency?daytime LST is negative at the regional median in all three groups, though its strength and governorate consistency vary. With only 4?5 governorates per macroregion, these medians are descriptive rather than formal regional tests.

## Figures and data

- `modis-lst-governorate-ndvi-heterogeneity.png`: three governorate choropleths of precipitation- and time-adjusted LST?NDVI coefficients.
- `modis-lst-governorate-association-dotplot.png`: six relationship coefficients by governorate.
- `assets/modis_lst_governorate_heterogeneity/governorate_associations.csv`: 84 primary governorate/relationship estimates plus 42 NDVI-coverage sensitivity estimates.
- `assets/modis_lst_governorate_heterogeneity/macroregion_summary.csv`: equal-governorate macroregion summaries.

## Limitations

- Only 14 administrative units are mapped; these are not independent experimental replicates. The 23-season within-governorate series are short and temporally dependent. LOSO sign retention does not quantify uncertainty or test statistical significance.
- Two-way fixed effects from the national pooled analysis are not the estimand here: these are separate within-governorate time-series associations. Results must not be interchanged.
- The partial rank control adjusts same-season total precipitation and a linear time-position term only. It does not control irrigation, crop calendars, land-cover change, elevation, soil moisture, cloud sampling, phenology, or local management.
- NDVI seasonal coverage varies; sensitivity requiring at least five valid months reduces some governorate series to 13 seasons.
- MODIS LST strict QA is clear-sky conditioned and represents surface skin temperature.
- CHIRPS v3 RNL daily timing is disaggregated from pentadal totals using ERA5 daily precipitation; event timing is not independent local daily gauge evidence.
- No pixel-level LST/land-cover association is claimed. The current LST source processing retained governorate-season summaries, not a complete cell-aligned 1-km time series. A true spatially co-located LST analysis requires processing the MOD11A2 granules onto the established CHIRPS cell footprints.
- No causal inference or crop-impact attribution is claimed.

## Reproducibility

- Script: `src/analyze_modis_lst_governorate_heterogeneity.py`
- Input: `outputs/reports/modis_lst_chirps_event_ndvi_joined.csv`
- Sample: 322 complete governorate-season rows; 14 governorates ? 23 winters.
- Primary QA: strict MOD11A2 QA; primary event threshold 1 mm/day; seed metadata retained in source script.
