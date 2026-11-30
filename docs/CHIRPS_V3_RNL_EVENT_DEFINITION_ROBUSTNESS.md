# Robustness of daily-event trends to event definitions

## Question and design

This analysis tests whether temporal event-metric slopes conditional on seasonal rainfall totals depend on the operational wet-day/event definition. It covers 24 October–April seasons (2001–02 to 2024–25), 14 OCHA/HDX ADM1 governorates and an independently calculated national area-weighted series. Four definitions are analysed: (1) >=0.1 mm/day consecutive wet days; (2) >=1 mm/day consecutive wet days (primary); (3) >=5 mm/day consecutive wet days; and (4) >=1 mm/day with wet runs joined across exactly one sub-threshold day. In the bridged definition, the gap day remains excluded from wet-day count but is included in event duration and event precipitation.

For every geography, definition and metric, the unadjusted OLS model is metric ~ season midpoint; the adjusted model is metric ~ season midpoint + log(1 + seasonal precipitation total). Slopes are reported per decade. The seasonal precipitation covariate is identical across event definitions; this was verified for every governorate-season pair before fitting. The four definitions therefore change the event metric, not the seasonal-total control.

## Governorate and national robustness

The table reports the number of governorates with positive adjusted slopes, the median adjusted governorate slope, and the adjusted national slope. A negative slope is counted separately; exact zero slopes are not included in either count.

| Metric | Definition | Positive governorates | Median adjusted slope | National adjusted slope |
|---|---|---:|---:|---:|
| Wet-day frequency | >=0.1 mm consecutive | 10/14 | +0.169 pp/decade | +0.280 pp/decade |
| Wet-day frequency | >=1 mm consecutive | 6/14 | -0.047 pp/decade | +0.007 pp/decade |
| Wet-day frequency | >=5 mm consecutive | 5/14 | -0.048 pp/decade | -0.058 pp/decade |
| Wet-day frequency | >=1 mm, one-day bridge | 6/14 | -0.047 pp/decade | +0.007 pp/decade |
| Event count | >=0.1 mm consecutive | 4/14 | -0.753 events/cell/season/decade | -0.754 |
| Event count | >=1 mm consecutive | 3/14 | -0.771 events/cell/season/decade | -0.539 |
| Event count | >=5 mm consecutive | 1/14 | -0.691 events/cell/season/decade | -0.564 |
| Event count | >=1 mm, one-day bridge | 5/14 | -0.383 events/cell/season/decade | -0.374 |
| Mean event duration | >=0.1 mm consecutive | 10/14 | +0.130 days/decade | +0.129 |
| Mean event duration | >=1 mm consecutive | 11/14 | +0.042 days/decade | +0.048 |
| Mean event duration | >=5 mm consecutive | 9/14 | +0.067 days/decade | +0.061 |
| Mean event duration | >=1 mm, one-day bridge | 7/14 | +0.014 days/decade | +0.041 |
| Longest dry spell | >=0.1 mm consecutive | 11/14 | +0.460 days/decade | +2.118 |
| Longest dry spell | >=1 mm consecutive | 8/14 | +0.651 days/decade | +2.330 |
| Longest dry spell | >=5 mm consecutive | 11/14 | +1.740 days/decade | +3.299 |
| Longest dry spell | >=1 mm, one-day bridge | 8/14 | +0.651 days/decade | +2.330 |
| Top-event share | >=0.1 mm consecutive | 13/14 | +2.599 pp/decade | +2.342 pp/decade |
| Top-event share | >=1 mm consecutive | 12/14 | +2.306 pp/decade | +2.127 pp/decade |
| Top-event share | >=5 mm consecutive | 13/14 | +1.907 pp/decade | +1.870 pp/decade |
| Top-event share | >=1 mm, one-day bridge | 13/14 | +2.269 pp/decade | +2.131 pp/decade |

## Interpretation

- **Top-event share is the most robust signal.** Adjusted slopes are positive in 12–13 of 14 governorates under every definition, and the national adjusted slope is positive in all four cases (+1.87 to +2.34 percentage points per decade). This supports a persistent product-level association toward a greater share of seasonal precipitation occurring in the largest defined event. It does not establish increasing storm intensity or a physical climate mechanism.
- **Event-count declines are also directionally consistent.** Adjusted slopes are negative in 10–13 governorates under the four definitions; national slopes are negative in every case. The one-day bridge attenuates the magnitude, as expected when short dry gaps join otherwise separate events.
- **Wet-day-frequency trends are threshold-sensitive.** At 0.1 mm/day, the adjusted national slope is positive (+0.280 pp/decade) and 10 governorates are positive. At 1 mm/day it is near zero nationally (+0.007), while at 5 mm/day it is slightly negative (-0.058). A single countrywide statement about wet-day frequency is therefore not robust to the threshold.
- **Longest dry-spell trends are positive nationally under all definitions**, but the adjusted governorate pattern varies (8–11 positive). The national adjusted slopes range from +2.12 to +3.30 days per decade.
- Mean event duration remains weakly positive nationally (+0.04 to +0.13 days per decade), but the one-day bridge produces fewer positive governorates (7/14), indicating definition sensitivity.

## Important interpretation limits

These are descriptive conditional OLS slopes from only 24 seasons per geography. No p-values or formal significance claims are made; temporal autocorrelation, spatial dependence and multiple comparisons are not modelled. Event metrics and seasonal totals derive from the same CHIRPS v3 RNL daily series, so adjustment is a mathematical decomposition of related quantities, not an independent control or causal adjustment. CHIRPS v3 RNL daily values use ERA5 to disaggregate pentadal CHIRPS v3 totals; daily timing, duration and dry spells are not independent daily gauge observations. There is no local daily gauge validation. The thresholds and gap-bridge rule are analytical definitions, not locally calibrated hydrological thresholds. Season-boundary events/spells are censored. Governorate values use cell-centre assignment and cosine-latitude area-proxy weights.

## Reproducibility

- Analysis: `src/analyze_chirps_v3_rnl_event_definition_robustness.py`
- Plot: `src/plot_chirps_v3_rnl_event_definition_robustness.py`
- Test: `tests/test_chirps_v3_rnl_event_definition_robustness.py`
- Estimates: `outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_definition_robustness.csv`
- Governorate trajectories: `outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_definition_trajectories.csv`
- Summary: `outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_definition_summary.csv`
- Figure: `web/chirps-v3-rnl-event-definition-robustness.png`
