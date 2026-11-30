# CHIRPS v3 RNL rainfall-event characteristics and MODIS NDVI (2001-2025)

## Scope and matched panel

The primary daily-event definition is `t1_consecutive` (wet day >=1 mm/day). The balanced panel contains 14 OCHA/HDX ADM1 governorates x 24 October-April seasons = 336 governorate-seasons. All 336 have a numeric MODIS winter NDVI estimate; 322 are marked `COMPLETE` by upstream MODIS season QA and 14 `INCOMPLETE`.

Event metrics are area-proxy-weighted governorate means derived from daily CHIRPS v3 RNL. NDVI is the existing winter-season MODIS composite metric. This is a governorate-season aggregate association, not pixel-level co-location.

## Main descriptive results

Spearman correlations after demeaning each variable within governorate (season-to-season co-variation, n=336):

| Event metric | Spearman rho |
|---|---:|
| Wet-day frequency | +0.391 |
| Mean event duration | +0.309 |
| Event count | +0.261 |
| Longest dry spell | -0.345 |
| Top-event share | -0.090 |

Complete MODIS seasons only (n=322): wet-day frequency +0.421; mean event duration +0.315; event count +0.293; longest dry spell -0.391; top-event share -0.124.

Season-to-season first differences within governorate (n=322): wet-day frequency +0.555; mean event duration +0.334; event count +0.412; longest dry spell -0.456; top-event share -0.253. After partial rank residualization controlling for the change in same-season total precipitation, the corresponding rank associations are +0.265, +0.083, +0.163, -0.244, and -0.140. These are exploratory partial associations, not causal effects.

One-season-lag associations after within-governorate demeaning are near zero (rho +0.002 to +0.088 across the five event metrics). No robust delayed vegetation response is established.

A governorate-cluster bootstrap (1,000 resamples of 14 whole governorate time-series, seed 20261130) for the within-governorate Spearman coefficients: event count 0.260 (95% percentile interval 0.143 to 0.367); longest dry spell -0.344 (-0.408 to -0.271); top-event share -0.092 (-0.189 to 0.016); wet-day frequency 0.395 (0.300 to 0.479); mean event duration 0.310 (0.201 to 0.412). This resamples governorate clusters but does not model spatial dependence or serial autocorrelation; intervals are descriptive uncertainty summaries, not formal significance tests.

## Governorate pattern

The within-governorate Spearman correlation between wet-day frequency and NDVI is positive in all 14 governorates, ranging from +0.066 (Rural Damascus) to +0.636 (Aleppo). This common sign is exploratory and may reflect shared seasonal water availability; it does not prove a direct causal effect.

## Limitations

1. CHIRPS v3 RNL daily values use ERA5 daily precipitation to partition pentadal CHIRPS v3 totals. Daily event timing, intensity, event duration, and dry-spell timing are derived temporal disaggregation, not independent daily gauge observations.
2. No comprehensive in-basin daily rain-gauge network is available for independent validation. CHIRPS and MODIS are not ground truth.
3. Event and NDVI indicators are governorate-season aggregates, not pixel-matched ecological response measurements. Cell-centre governorate assignment and cosine-latitude weights are approximations.
4. Fourteen MODIS governorate-seasons are flagged incomplete upstream. Complete-only sensitivity is provided.
5. Seasonal totals are partly mathematically coupled to event metrics. Controlling for same-product seasonal totals is a descriptive conditional decomposition, not independent validation.
6. Spatial dependence, serial autocorrelation, multiple comparisons, land management, irrigation, land-cover change, and other environmental controls are not fully modelled. No causal inference, crop-loss estimate, drought impact, or forecast is supported.

## Reproducibility

Analysis: `src/analyze_chirps_v3_rnl_event_ndvi_association.py`. Class-stratified analysis: `src/analyze_chirps_v3_rnl_event_landcover_stratified.py`. Figures: `web/chirps-v3-rnl-event-ndvi-association.png`, `web/syria-governorate-wetday-ndvi-correlation-map.png`, and `web/chirps-v3-rnl-landcover-event-ndvi-heatmap.png`. CSV tables are under `outputs/reports/chirps_v3_rnl_daily_events/`.
