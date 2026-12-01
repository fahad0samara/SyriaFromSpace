# Cellwise MODIS LST–CHIRPS event–NDVI spatial associations

## Scope and method
Strict-QA MOD11A2 day/night LST composites were aggregated to CHIRPS 0.05-degree cell footprints. Within each season, date-level cell means were equally weighted. Analysis uses 23 complete October–April seasons (2001–02 through 2024–25; 2022–23 omitted due to one missing composite), the primary CHIRPS event definition (wet day >=1 mm, consecutive days), and cell-matched MODIS winter NDVI.

Six relationships: day–night LST difference, daytime LST, nighttime LST versus NDVI; wet-day frequency, longest dry spell, event count versus daytime LST. Cellwise Spearman correlations require at least 18 seasons. Partial rank associations control same-cell seasonal CHIRPS total and linear season-year trend. Leave-one-season-out (LOSO) same-sign proportions assess sensitivity, not inferential significance.

## Results
| relationship                     |   cells |   median_raw |   median_adjusted |   raw_sign_robust |   adjusted_sign_robust |
|:---------------------------------|--------:|-------------:|------------------:|------------------:|-----------------------:|
| Day-night LST difference -> NDVI |    6967 |   -0.582016  |        -0.524494  |          0.99067  |               0.976748 |
| Daytime LST -> NDVI              |    7018 |   -0.259881  |        -0.297173  |          0.803648 |               0.802793 |
| Event count -> daytime LST       |    7018 |   -0.0913961 |        -0.0153648 |          0.546737 |               0.511257 |
| Longest dry spell -> daytime LST |    7018 |    0.0529179 |        -0.0242628 |          0.616842 |               0.565546 |
| Nighttime LST -> NDVI            |    7000 |    0.371542  |         0.272308  |          0.934571 |               0.847    |
| Wet-day frequency -> daytime LST |    7018 |   -0.0593766 |         0.0114924 |          0.546594 |               0.520946 |
## Macroregion and dominant land-cover bootstrap
Spatial block bootstrap summaries use 0.5-degree blocks, 500 replicates, and intervals only where at least 10 blocks are available. These estimate spatial sampling stability of the cellwise coefficient field, not temporal uncertainty or causal confidence intervals. Dominant land-cover labels represent the class with the greatest cumulative valid NDVI pixel count within each CHIRPS footprint across the analysis period; LST is footprint-wide, not class-specific.

## Limitations
MODIS LST is land-surface skin temperature, not 2-m air temperature. Aggregation to CHIRPS footprints reduces scale mismatch but does not produce independent observations or resolve within-cell land-cover contrasts. Partial-rank control for seasonal precipitation and linear time does not address irrigation, elevation, land-cover change, soil moisture, phenology, or other confounders. Daily CHIRPS v3 RNL event timing is partitioned using ERA5 daily precipitation and is not independently validated by local daily gauges. Spatial bootstrap is not temporal uncertainty estimation. Results are descriptive and non-causal.


## Geographic visualization

A six-panel map of the raw cellwise temporal Spearman coefficient fields is available as modis-lst-chirps-cellwise-association-maps.png. These are descriptive coefficient maps; they are not local significance maps and do not show independent observations.


Additional map products: modis-lst-ndvi-spatial-patterns.png maps the three LST–NDVI coefficients; modis-lst-ndvi-loso-stability-maps.png maps their raw coefficient sign-persistence percentages across leave-one-winter-out reruns. Persistence maps do not imply significance.


## Macroregion and dominant land-cover strata

The regional-strata figure summarizes partial rank correlations controlling same-cell seasonal precipitation and linear year, across three macroregions and dominant land-cover classes (cropland, grassland, bare/sparse vegetation). 0.5-degree spatial-block bootstrap intervals are displayed only for strata with at least 10 spatial blocks (500 replicates). Cells/classes are not independent; intervals characterize spatial-block resampling of coefficient fields, not causal effects or temporal sampling uncertainty.
