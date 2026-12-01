# Macroregion-by-land-cover fixed-effect associations: rainfall events and winter NDVI

## Purpose and panel

This extension asks whether within-cell rainfall-event / winter NDVI associations vary across three existing analytical macroregions and fixed ESA WorldCover 2021 strata. It uses the primary CHIRPS daily-event definition (`t1_consecutive`) over 24 winters (2001?02 to 2024?25). The filtered panel contains 530,741 cell-season-class records before metric-specific missing-value filtering.

For each macroregion and land-cover class, Spearman ranks are residualized against CHIRPS cell and winter-season fixed effects using alternating projections. The partial version additionally controls the rank of same-season total precipitation. This is a pooled cell-season analysis within each macroregion; it is not an equal-governorate-weighted estimator.

## Critical exposure interpretation

Rainfall-event metrics are calculated for the full CHIRPS 0.05-degree cell and repeated across the land-cover strata within that cell. The analysis therefore compares cell-wide rainfall exposure with class-specific NDVI within the same cell. It does **not** measure class-specific rainfall exposure, nor does it identify a causal response of a land-cover class to rainfall. WorldCover 2021 classes are held fixed over the full historical period and do not capture land-cover change.

## Wet-day frequency associations

| Macroregion | Class | Cells | Raw two-way FE rho | Precipitation-adjusted rho |
|---|---|---:|---:|---:|
| North/northeast | All pixels | 3,418 | +0.154 | +0.013 |
| North/northeast | Tree cover | 84 | +0.166 | +0.000 |
| North/northeast | Grassland | 1,909 | +0.171 | +0.007 |
| North/northeast | Cropland | 2,379 | +0.153 | +0.004 |
| North/northeast | Built-up | 462 | +0.154 | -0.021 |
| North/northeast | Bare/sparse | 2,411 | +0.115 | +0.032 |
| West/coastal/upland | All pixels | 2,512 | +0.034 | -0.072 |
| West/coastal/upland | Tree cover | 325 | -0.025 | -0.012 |
| West/coastal/upland | Shrubland | 233 | +0.007 | +0.020 |
| West/coastal/upland | Grassland | 1,526 | +0.056 | -0.058 |
| West/coastal/upland | Cropland | 792 | +0.073 | +0.040 |
| West/coastal/upland | Built-up | 365 | +0.098 | +0.070 |
| West/coastal/upland | Bare/sparse | 1,713 | -0.001 | -0.050 |
| South/Damascus | All pixels | 1,450 | -0.011 | -0.029 |
| South/Damascus | Tree cover | 99 | -0.011 | -0.010 |
| South/Damascus | Grassland | 519 | +0.031 | +0.000 |
| South/Damascus | Cropland | 481 | +0.015 | +0.000 |
| South/Damascus | Built-up | 253 | -0.001 | +0.008 |
| South/Damascus | Bare/sparse | 1,130 | +0.031 | +0.024 |

## Longest dry-spell associations

| Macroregion | Class | Cells | Raw two-way FE rho | Precipitation-adjusted rho |
|---|---|---:|---:|---:|
| North/northeast | All pixels | 3,418 | +0.038 | +0.069 |
| North/northeast | Tree cover | 84 | +0.062 | +0.079 |
| North/northeast | Grassland | 1,909 | +0.045 | +0.076 |
| North/northeast | Cropland | 2,379 | +0.033 | +0.059 |
| North/northeast | Built-up | 462 | +0.027 | +0.051 |
| North/northeast | Bare/sparse | 2,411 | +0.057 | +0.084 |
| West/coastal/upland | All pixels | 2,512 | -0.038 | -0.007 |
| West/coastal/upland | Tree cover | 325 | -0.031 | -0.032 |
| West/coastal/upland | Shrubland | 233 | -0.037 | -0.038 |
| West/coastal/upland | Grassland | 1,526 | -0.035 | -0.002 |
| West/coastal/upland | Cropland | 792 | -0.108 | -0.094 |
| West/coastal/upland | Built-up | 365 | -0.109 | -0.097 |
| West/coastal/upland | Bare/sparse | 1,713 | -0.031 | -0.016 |
| South/Damascus | All pixels | 1,450 | -0.010 | -0.008 |
| South/Damascus | Tree cover | 99 | +0.018 | +0.018 |
| South/Damascus | Grassland | 519 | +0.024 | +0.032 |
| South/Damascus | Cropland | 481 | +0.071 | +0.075 |
| South/Damascus | Built-up | 253 | +0.097 | +0.096 |
| South/Damascus | Bare/sparse | 1,130 | -0.049 | -0.046 |

## Main patterns

- In the North/northeast, the all-pixel wet-day association decreases from +0.154 to +0.013 after controlling same-season precipitation. Grassland changes from +0.171 to +0.007; cropland from +0.153 to +0.004. This suggests that much of the raw wet-day association co-varies with seasonal precipitation totals.
- In the West/coastal/upland group, the all-pixel wet-day association changes from +0.034 to -0.072. Grassland changes from +0.056 to -0.058, while cropland remains modestly positive (+0.073 to +0.040).
- In the South/Damascus group, all-pixel associations are close to zero (wet-day -0.011 to -0.029; longest dry spell -0.010 to -0.008). Class-level values vary and several are close to zero.
- Across classes, effect sizes are generally small after controlling seasonal precipitation. Class-specific sample sizes differ substantially; some region/class combinations are not reported because they fail the minimum support rule (at least 1,000 cell-season pairs and 50 unique cells). Missing combinations are low-support, not zero associations.

## Other event metrics

The CSV includes event count, mean event duration and top-event precipitation share for every supported macroregion/class combination, with both unadjusted and precipitation-controlled two-way fixed-effect rank associations.

## Limitations

- Cell and season fixed effects do not eliminate spatial autocorrelation, serial dependence, land management, irrigation, crop calendars, phenology, temperature, soil moisture or other confounding.
- The three macroregions are analytical groupings, not official physiographic regions.
- Some land-cover classes have sparse geographic support in particular regions; the 50-cell / 1,000-pair rule is a reporting threshold, not a significance threshold.
- CHIRPS v3 RNL daily timing is disaggregated from pentadal totals using ERA5 daily precipitation; daily event timing is not independent local gauge evidence.
- No local daily rain-gauge validation, crop-yield validation or causal inference is available.
- Multiple classes and metrics are explored; no cell-level p-values or FDR-significant classes are claimed.

## Reproducibility

Script: `src/analyze_chirps_v3_rnl_spatial_ndvi_macroregion_landcover.py`  
Input: `outputs/reports/chirps_v3_rnl_daily_events/spatial_rainfall_ndvi_cell_panel.csv`  
Output: `spatial_ndvi_macroregion_landcover_fixed_effects.csv`  
Visualization: `web/chirps-v3-rnl-spatial-ndvi-macroregion-landcover.png`
