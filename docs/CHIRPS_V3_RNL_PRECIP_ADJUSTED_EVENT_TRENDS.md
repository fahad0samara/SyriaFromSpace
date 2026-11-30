# Are daily rainfall-event trends independent of seasonal rainfall totals?

## Question and scope

This analysis asks whether trends in daily event metrics remain after statistically controlling for the total precipitation in each October–April season. It uses the same CHIRPS v3.0 daily RNL final dataset and the primary event definition used in the governorate event study: wet day >=1 mm/day; events are consecutive wet-day runs. The panel covers 24 seasons (2001–02 through 2024–25), 14 OCHA/HDX Syria ADM1 governorates, and one independently calculated national area-weighted series.

## Model

For each geography and each metric, two ordinary least squares (OLS) models are fitted to the 24 seasonal observations:

1. Unadjusted: metric = intercept + season midpoint year.
2. Adjusted: metric = intercept + season midpoint year + log(1 + seasonal precipitation total in mm).

The year coefficient is multiplied by ten and reported as a per-decade slope. The adjusted coefficient is a conditional temporal association at a fixed seasonal total; it is not a causal effect. Seasonal precipitation is taken from the same CHIRPS v3 RNL-derived seasonal summary, not an independent gauge record. VIF for year/log-precipitation collinearity is reported. Theil–Sen estimates from the preceding study remain useful as robust unadjusted descriptive slopes, but they are not directly comparable to the adjusted OLS coefficients; this report compares OLS with OLS for a consistent model contrast.

## National results

National seasonal precipitation has an OLS trend of -21.75 mm/decade. The correlation between season year and log seasonal precipitation is -0.272 (VIF 1.08), so collinearity between these two predictors is modest in this national 24-season series.

| Metric | Unadjusted OLS slope/decade | Adjusted OLS slope/decade |
|---|---:|---:|
| Wet-day frequency | -1.55 percentage points | +0.01 percentage points |
| Event count | -1.93 events/cell/season | -0.54 events/cell/season |
| Mean event duration | +0.01 days | +0.05 days |
| Longest dry spell | +4.86 days | +2.33 days |
| Top-event share | +3.08 percentage points | +2.13 percentage points |

The wet-day-frequency trend is almost entirely attenuated in the national adjusted model. Event-count decline is reduced but remains negative. The positive adjusted slopes for longest dry spell and top-event share remain appreciable, although smaller than their unadjusted counterparts. Mean event duration remains near-flat.

## Governorate results

The seasonal-total-adjusted OLS trend directions across the 14 governorates are:

- Wet-day frequency: 8 negative, 6 positive (unadjusted: 14 negative).
- Event count: 11 negative, 3 positive (unadjusted: 12 negative).
- Longest dry spell: 8 positive, 6 negative (unadjusted: 12 positive).
- Top-event share: 12 positive, 2 negative (unadjusted: 13 positive).

The strongest positive adjusted longest-dry-spell slopes occur in Deir-ez-Zor (+6.32 days/decade), Ar-Raqqa (+5.04), Homs (+4.70), Damascus (+2.61) and Rural Damascus (+2.34). Aleppo (-2.33) and Idleb (-2.23) switch to negative adjusted slopes, illustrating that their raw positive dry-spell trends covary with falling seasonal totals.

For adjusted top-event share, the strongest positive slopes occur in Deir-ez-Zor (+4.78 percentage points/decade), Lattakia (+3.35), Homs (+3.20), Idleb (+2.74) and Hama (+2.63). Only As-Sweida (-1.30) and Dar'a (-0.15) have negative adjusted slopes.

All 14 governorates have negative OLS trends in seasonal precipitation totals. The year/log-total VIF ranges from approximately 1.00 to 1.31, indicating modest linear collinearity in these two predictors within each 24-season series. It does not remove other sources of dependence or confounding.

## Interpretation

The analysis separates two aspects of the signal, cautiously:

1. Fewer wet days are strongly associated with lower seasonal rainfall totals in this product. Once the total is held constant in the simple linear model, a coherent national decline in wet-day frequency is no longer evident.
2. A shift toward greater concentration of seasonal precipitation in the single largest event remains in 12 of 14 governorates after adjustment, and the national adjusted slope remains positive. This is a more persistent descriptive feature than the raw wet-day-frequency trend.
3. Longer maximum dry spells also retain a positive adjusted national slope, but the governorate pattern is less geographically uniform (8 positive, 6 negative). It is therefore not appropriate to claim a uniform countrywide increase after accounting for seasonal totals.
4. Event-count decline remains in 11 of 14 governorates, although it is weaker than the unadjusted pattern.

These are conditional associations, not proof of a change in storm physics or climate attribution. Because event metrics and seasonal totals are derived from the same daily product, adjustment is partly a mathematical decomposition of related quantities, not independent validation.

## Limitations

- CHIRPS v3 RNL daily values are ERA5-driven disaggregation of pentadal CHIRPS v3 totals. Daily timing, event duration, event count and dry spells are derived, not independent daily gauge observations; local daily gauge validation is unavailable.
- CHIRPS is not ground truth. The analysis describes the product's representation, not necessarily observed local daily rainfall.
- Seasonal precipitation and event metrics share the same source and are mathematically coupled. Conditioning on seasonal total may remove a meaningful part of the climate signal; it must not be interpreted as causal adjustment or an independent test.
- Only 24 seasons are available per geography. OLS slopes are sensitive to model specification and individual seasons; no p-values or formal significance claims are made. Temporal autocorrelation, spatial dependence and multiple comparisons are not modelled.
- The 1 mm/day wet-day threshold is an analytical choice. Season boundaries censor events and dry spells.
- Governorate summaries use cell-centre assignment and cosine-latitude cell-area proxy weights, not exact fractional pixel/polygon overlap. Administrative boundaries are not homogeneous climate zones.
- No inference about agricultural impacts, runoff, reservoir inflow, groundwater or flood risk is made.

## Reproducibility

- Analysis: `src/analyze_chirps_v3_rnl_precip_adjusted_event_trends.py`
- Figure: `src/plot_chirps_v3_rnl_precip_adjusted_event_trends.py`
- Inputs: `outputs/reports/chirps_v3_rnl_daily_events/governorate_season_event_metrics.csv` and `national_season_event_metrics.csv`
- Adjusted estimates: `outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_trends.csv`
- Seasonal panel: `outputs/reports/chirps_v3_rnl_daily_events/seasonal_total_adjusted_event_trajectories.csv`
- Figure: `web/chirps-v3-rnl-precip-adjusted-event-trends.png`
