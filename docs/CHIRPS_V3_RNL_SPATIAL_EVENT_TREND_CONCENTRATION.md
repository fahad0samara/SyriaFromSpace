# Spatial concentration of seasonal-rainfall-adjusted daily event trends

## Objective

This analysis tests whether adjusted trends are geographically concentrated in Syria rather than uniform across all governorates. It estimates governorate-specific OLS slopes for five daily event metrics, four event definitions, and 24 October?April seasons (2001?02 to 2024?25). The model is metric ~ season midpoint year + log(1 + seasonal CHIRPS v3 RNL precipitation total); slopes are reported per decade.

The three analytical macroregions reuse the previously defined non-official groupings: West/coastal/upland (Lattakia, Tartous, Idleb, Hama, Homs); North/northeast (Aleppo, Al-Hasakeh, Ar-Raqqa, Deir-ez-Zor); South/Damascus (As-Sweida, Dar'a, Quneitra, Damascus, Rural Damascus). These are descriptive groupings, not official physiographic regions. Macroregion summaries are medians and counts of governorate slopes, not pooled regional regressions.

## Main result: primary 1 mm/day definition

All values are adjusted slopes per decade. Positive/negative counts indicate governorates with positive/negative point estimates; they are not significance counts.

| Macroregion | Metric | Median slope | Positive governorates | Total | Range across governorates |
|---|---|---:|---:|---:|---:|
| North/northeast | Event count | -0.904 | 0 | 4 | -1.783 to -0.621 |
| South/Damascus | Event count | +0.017 | 3 | 5 | -1.746 to +1.557 |
| West/coastal/upland | Event count | -0.952 | 0 | 5 | -1.582 to -0.479 |
| North/northeast | Longest dry spell | +3.272 | 3 | 4 | -2.325 to +6.323 |
| South/Damascus | Longest dry spell | -0.180 | 2 | 5 | -1.235 to +2.609 |
| West/coastal/upland | Longest dry spell | +0.566 | 3 | 5 | -2.234 to +4.701 |
| North/northeast | Mean event duration | +0.112 | 4 | 4 | +0.015 to +0.118 |
| South/Damascus | Mean event duration | -0.022 | 2 | 5 | -0.084 to +0.030 |
| West/coastal/upland | Mean event duration | +0.055 | 5 | 5 | +0.031 to +0.137 |
| North/northeast | Top-event share | +2.230 | 4 | 4 | +0.938 to +4.782 |
| South/Damascus | Top-event share | +0.585 | 3 | 5 | -1.304 to +2.569 |
| West/coastal/upland | Top-event share | +2.741 | 5 | 5 | +2.088 to +3.354 |
| North/northeast | Wet-day frequency | -0.151 | 2 | 4 | -0.701 to +0.704 |
| South/Damascus | Wet-day frequency | +0.044 | 3 | 5 | -0.955 to +0.472 |
| West/coastal/upland | Wet-day frequency | -0.100 | 1 | 5 | -0.677 to +0.226 |

## Geographic pattern

- **Top-event share:** positive slopes occur in all five West/coastal/upland governorates (median +2.741 percentage points/decade), all four North/northeast governorates (median +2.230), and three of five South/Damascus governorates (median +0.585). The strongest individual slope is Deir-ez-Zor (+4.782), followed by Lattakia (+3.354), Homs (+3.199), Idleb (+2.741), and Hama (+2.626). This is broad rather than exclusively north-eastern or southern concentration, with stronger median slopes in the west and north.
- **Event count:** all four North/northeast governorates and all five West/coastal/upland governorates have negative slopes (regional medians -0.904 and -0.952 events/cell/season/decade). The South/Damascus group is mixed (median +0.017; three positive, two negative). This suggests the decline is concentrated more clearly in the north and west than in the south.
- **Longest dry spell:** the North/northeast median is +3.272 days/decade, with three of four governorates positive; the west median is +0.566 (three of five positive), while the South/Damascus median is -0.180 (two of five positive). The largest increases are Deir-ez-Zor (+6.323), Ar-Raqqa (+5.039), and Homs (+4.701), but Aleppo and Idleb have negative slopes. This is a geographically uneven pattern, not a nationwide uniform increase.
- **Mean event duration:** all four northern and all five western governorates have positive slopes; the south is mixed. Values are small (north median +0.112 days/decade; west +0.055), and event duration is sensitive to event definition.
- **Wet-day frequency:** regional medians are small and signs are mixed; this metric was already found to be sensitive to individual seasons in the leave-one-season-out analysis. Avoid strong geographic interpretation.

## Robustness across event definitions

The complete output includes all 4 definitions and 5 metrics for all 14 governorates (280 slopes) and macroregion summaries (60 rows). The strongest spatially broad result, positive top-event-share slopes across all five western and all four northern governorates, is retained in the primary definition; the other definitions should be checked in the accompanying CSV rather than assumed identical.

## Interpretation limits

These are governorate-specific conditional trend coefficients, not causal effects. Seasonal precipitation totals and event metrics derive from the same CHIRPS v3 RNL daily series; adjustment is descriptive decomposition, not independent control or gauge validation. Daily RNL timing is ERA5-driven disaggregation of pentadal CHIRPS v3 totals. No independent daily gauge validation is available. The analysis uses 24 seasons, does not model temporal autocorrelation, spatial dependence, multiple comparisons or measurement uncertainty. Macroregion medians give each governorate equal weight and are not pooled area-weighted estimates. Governorate aggregation in the underlying dataset uses cell-centre assignment and cosine-latitude weights.

## Reproducibility

- Analysis: `src/analyze_chirps_v3_rnl_spatial_event_trend_concentration.py`
- Plot: `src/plot_chirps_v3_rnl_spatial_event_trend_concentration.py`
- Tests: `tests/test_chirps_v3_rnl_spatial_event_trend_concentration.py`
- Governorate slopes: `outputs/reports/chirps_v3_rnl_daily_events/governorate_spatial_event_trend_concentration.csv`
- Macroregion summaries: `outputs/reports/chirps_v3_rnl_daily_events/macroregion_spatial_event_trend_concentration.csv`
- Figure: `web/chirps-v3-rnl-spatial-event-trend-concentration.png`
