# Rainfall-event and MODIS NDVI associations by land-cover stratum

## Question and design

This exploratory extension asks whether the seasonal co-variation between rainfall-event structure and winter NDVI differs across fixed land-cover strata. It combines the existing governorate-season NDVI summaries by 2021 ESA WorldCover class with governorate-wide CHIRPS v3 RNL event metrics. The land-cover strata are fixed 2021 classes, not annual maps of historical land-cover transitions.

The analysis includes six classes with at least 100 valid MODIS pixels in a governorate-season: tree cover, shrubland, grassland, cropland, built-up, and bare/sparse vegetation. The matched panel has 1,848 class-governorate-seasons (336 tree, 240 shrub, 336 grassland, 336 cropland, 336 built-up, 264 bare/sparse). Shrubland has qualifying support in 10 governorates; bare/sparse vegetation in 11; other classes in 14. Class-season summaries are excluded when fewer than 100 valid MODIS pixels are present.

Rainfall-event metrics are governorate-wide, not computed separately inside each land-cover class. Thus the comparison is whether NDVI within each fixed class co-varies with the same governorate-wide rainfall history; it is not a class-specific rainfall exposure measurement. The primary event definition is consecutive wet days >=1 mm/day.

## Within-governorate associations

Spearman correlations after demeaning each series within governorate:

| Land-cover class | Wet-day frequency | Event count | Longest dry spell | Mean event duration | Top-event share |
|---|---:|---:|---:|---:|---:|
| Tree cover | +0.288 | +0.153 | -0.233 | +0.269 | -0.016 |
| Shrubland | +0.320 | +0.204 | -0.220 | +0.226 | -0.058 |
| Grassland | +0.383 | +0.238 | -0.355 | +0.316 | -0.088 |
| Cropland | +0.419 | +0.270 | -0.348 | +0.335 | -0.134 |
| Built-up | +0.456 | +0.302 | -0.375 | +0.347 | -0.169 |
| Bare / sparse vegetation | +0.368 | +0.277 | -0.344 | +0.256 | -0.177 |

The broad sign pattern is consistent across the six strata: more frequent wet days and longer mean events co-vary positively with NDVI; longer dry spells co-vary negatively. Top-event share correlations are weaker and negative. These coefficients should not be read as a ranking of ecological sensitivity: sample composition, pixel support, class distribution, and the shared governorate-level rainfall exposure differ. The relatively strong built-up coefficient is especially not evidence that urban surfaces respond more strongly as vegetation; it may reflect mixed pixels, parks, irrigated vegetation, and shared seasonal structure.

## Robustness and uncertainty

The output tables also include (i) within-season demeaning to remove common seasonal cross-governorate variation, (ii) a complete-MODIS-only sensitivity, and (iii) first-difference rank associations controlling for changes in same-season governorate rainfall totals. A cluster bootstrap resamples whole governorate time-series (500 repetitions, seed 20261130) for within-governorate coefficients. These intervals do not account for serial autocorrelation or spatial dependence and are not formal significance tests.

## Important limitations

1. CHIRPS v3 RNL daily values use ERA5 daily precipitation to partition pentadal CHIRPS v3 totals. Daily event timing and spell metrics are temporally disaggregated, not independent daily gauge observations.
2. No comprehensive in-country gauge network validates these daily event metrics. CHIRPS and MODIS are not ground truth.
3. Rainfall metrics are governorate-wide, not class-specific or pixel-matched. The analysis cannot attribute an NDVI response to rain falling on a particular land-cover class.
4. WorldCover 2021 is a fixed stratification applied to the historical MODIS record. It does not account for land-cover conversion, crop rotation, irrigation change, or urban expansion over 2001-2025.
5. Built-up NDVI includes mixed pixels and urban vegetation; it is a contextual stratum, not a natural vegetation type. Shrubland and bare/sparse classes have incomplete governorate coverage under the 100-pixel minimum.
6. NDVI is influenced by phenology, crop calendars, irrigation, management, temperature, soil, clouds, and snow. These factors are not fully controlled.
7. Correlations are descriptive, no causal inference, crop yield/loss assessment, drought impact estimate, or forecast is supported.

## Reproducibility

Script: `src/analyze_chirps_v3_rnl_event_landcover_stratified.py`. Figure: `web/chirps-v3-rnl-landcover-event-ndvi-heatmap.png`. CSV outputs: `landcover_stratified_event_ndvi_panel.csv`, `landcover_stratified_event_ndvi_associations.csv`, and `landcover_stratified_event_ndvi_bootstrap.csv` in `outputs/reports/chirps_v3_rnl_daily_events/`.
