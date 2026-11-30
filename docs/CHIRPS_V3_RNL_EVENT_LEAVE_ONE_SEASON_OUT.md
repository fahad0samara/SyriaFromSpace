# Leave-one-season-out sensitivity of adjusted rainfall-event trends

## Purpose and method

This audit tests whether the seasonal-rainfall-adjusted trend slopes depend disproportionately on any single winter season. For each of four event definitions, five metrics, 14 governorates and the national series, the adjusted OLS model was refitted 24 times, omitting one season per fit. Each fit therefore contains 23 seasons. The model is metric ~ season midpoint year + log(1 + seasonal CHIRPS v3 RNL precipitation total); slopes are reported per decade. The full 24-season coefficient is retained as a reference. This yields 7,200 leave-one-season-out estimates and 300 series-level summaries.

The four definitions are consecutive wet days at 0.1, 1 and 5 mm/day, and 1 mm/day with exactly one intervening dry day bridged. Seasonal precipitation totals are shared across definitions. The same national series and governorate series from the previous analysis are used; the national series is not reconstructed from governorates.

## National coefficient ranges

Ranges below are the minimum and maximum adjusted slope across the 24 omissions. The full-sample coefficient is shown for comparison.

| Metric | Definition | Full slope | Leave-one-out range | Most influential omitted season |
|---|---|---:|---:|---|
| Wet-day frequency | t0p1_consecutive | +0.280 | -0.236 to +0.861 | 2007-2008 |
| Event count | t0p1_consecutive | -0.754 | -1.030 to -0.413 | 2007-2008 |
| Mean event duration | t0p1_consecutive | +0.129 | +0.093 to +0.172 | 2001-2002 |
| Longest dry spell | t0p1_consecutive | +2.118 | +1.400 to +2.761 | 2022-2023 |
| Top-event share | t0p1_consecutive | +2.342 | +1.976 to +2.639 | 2023-2024 |
| Wet-day frequency | t1_consecutive | +0.007 | -0.333 to +0.288 | 2018-2019 |
| Event count | t1_consecutive | -0.539 | -0.838 to -0.226 | 2007-2008 |
| Mean event duration | t1_consecutive | +0.048 | +0.035 to +0.062 | 2023-2024 |
| Longest dry spell | t1_consecutive | +2.330 | +1.709 to +2.980 | 2005-2006 |
| Top-event share | t1_consecutive | +2.127 | +1.812 to +2.460 | 2002-2003 |
| Wet-day frequency | t5_consecutive | -0.058 | -0.261 to +0.031 | 2018-2019 |
| Event count | t5_consecutive | -0.564 | -0.767 to -0.455 | 2018-2019 |
| Mean event duration | t5_consecutive | +0.061 | +0.050 to +0.073 | 2024-2025 |
| Longest dry spell | t5_consecutive | +3.299 | +1.871 to +4.351 | 2019-2020 |
| Top-event share | t5_consecutive | +1.870 | +1.521 to +2.239 | 2002-2003 |
| Wet-day frequency | t1_bridge1day | +0.007 | -0.333 to +0.288 | 2018-2019 |
| Event count | t1_bridge1day | -0.374 | -0.534 to -0.095 | 2007-2008 |
| Mean event duration | t1_bridge1day | +0.041 | -0.007 to +0.071 | 2023-2024 |
| Longest dry spell | t1_bridge1day | +2.330 | +1.709 to +2.980 | 2005-2006 |
| Top-event share | t1_bridge1day | +2.131 | +1.700 to +2.455 | 2023-2024 |

## Governorate sign stability

A governorate is classified as sign-stable only when all 24 leave-one-season-out coefficients have the same sign as its full 24-season coefficient. This is a sensitivity diagnostic, not a significance test.

| Metric | Definition | Sign-stable governorates | Governorates with at least one sign reversal |
|---|---|---:|---:|
| Wet-day frequency | t0p1_consecutive | 5/14 | 9/14 |
| Wet-day frequency | t1_consecutive | 5/14 | 9/14 |
| Wet-day frequency | t5_consecutive | 6/14 | 8/14 |
| Wet-day frequency | t1_bridge1day | 5/14 | 9/14 |
| Event count | t0p1_consecutive | 12/14 | 2/14 |
| Event count | t1_consecutive | 12/14 | 2/14 |
| Event count | t5_consecutive | 13/14 | 1/14 |
| Event count | t1_bridge1day | 11/14 | 3/14 |
| Mean event duration | t0p1_consecutive | 11/14 | 3/14 |
| Mean event duration | t1_consecutive | 9/14 | 5/14 |
| Mean event duration | t5_consecutive | 11/14 | 3/14 |
| Mean event duration | t1_bridge1day | 8/14 | 6/14 |
| Longest dry spell | t0p1_consecutive | 9/14 | 5/14 |
| Longest dry spell | t1_consecutive | 9/14 | 5/14 |
| Longest dry spell | t5_consecutive | 10/14 | 4/14 |
| Longest dry spell | t1_bridge1day | 9/14 | 5/14 |
| Top-event share | t0p1_consecutive | 13/14 | 1/14 |
| Top-event share | t1_consecutive | 13/14 | 1/14 |
| Top-event share | t5_consecutive | 12/14 | 2/14 |
| Top-event share | t1_bridge1day | 12/14 | 2/14 |

## Interpretation

- **Top-event share is the strongest robustness result.** The national adjusted slope remains positive under every omission and every definition; its leave-one-out ranges are +1.521 to +2.639 percentage points per decade. The full-sample national estimates range from +1.870 to +2.342. In 12?13 governorates, the sign remains unchanged across all 24 omissions.
- **Event-count decline is also robust nationally.** All national leave-one-out estimates remain negative under every definition. The sign is stable in 11?13 governorates; the one-day bridge weakens the slope magnitude, but does not reverse the national direction.
- **Wet-day-frequency trend is not robust.** The national leave-one-out range crosses zero under every definition, including the 0.1 mm threshold. Between 8 and 9 governorates have at least one omission that reverses the full-sample sign.
- **Longest dry spell remains positive nationally.** All national leave-one-out ranges remain above zero (+1.400 to +4.351 days per decade), but only 9?10 governorates retain the same sign across all omissions.
- **Mean event duration is definition-sensitive.** The national ranges remain positive for the three consecutive-day thresholds, but the one-day-bridge range crosses zero (-0.007 to +0.071 days per decade). Governorate sign stability is 8?11 of 14.

The most influential omitted seasons vary by metric and definition. For wet-day frequency, 2018?19 is the most influential season at 1 and 5 mm/day, while 2007?08 is influential at 0.1 mm/day. For event count, 2007?08 or 2018?19 is most influential. Top-event share is most sensitive to 2002?03 or 2023?24. No single winter controls all findings.

## Interpretation limits

Leave-one-season-out is an influence diagnostic; it does not address all forms of uncertainty. It does not model temporal autocorrelation, spatial dependence, multiple comparisons, measurement error or structural changes. Twenty-three seasons per refit remain a short series. All daily event metrics and seasonal precipitation totals come from the same CHIRPS v3 RNL product, so adjustment is a descriptive conditional decomposition rather than independent control or causal inference. CHIRPS v3 RNL daily timing is ERA5-driven disaggregation of pentadal CHIRPS v3 totals; daily values are not independent daily gauge observations. There is no local daily gauge validation. Season-boundary events are censored; governorate weighting uses cell-centre assignment and cosine-latitude weights.

## Reproducibility

- Analysis: `src/analyze_chirps_v3_rnl_event_leave_one_season_out.py`
- Plot: `src/plot_chirps_v3_rnl_event_leave_one_season_out.py`
- Test: `tests/test_chirps_v3_rnl_event_leave_one_season_out.py`
- All omission estimates: `outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_leave_one_season_out.csv`
- Series summaries: `outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_leave_one_season_out_summary.csv`
- Figure: `web/chirps-v3-rnl-event-leave-one-season-out.png`
