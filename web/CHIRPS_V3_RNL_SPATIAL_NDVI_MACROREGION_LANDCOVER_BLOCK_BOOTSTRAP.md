# Spatial-block bootstrap: macroregion and land-cover rainfall?NDVI associations

## Purpose

This analysis tests whether geographic patterns in cellwise temporal associations persist when neighbouring CHIRPS cells are treated as spatially clustered sampling units. It is an uncertainty/stability audit, not a causal model and not a test of local hotspots.

## Data and estimand

- Primary daily-event definition: `t1_consecutive` (at least 1 mm/day; consecutive wet days).
- Period: 24 winters, 2001?02 to 2024?25.
- Cell-level temporal associations are calculated separately for each CHIRPS cell and fixed WorldCover class, using at least 18 matched winters.
- Raw measure: Spearman correlation between the 24-winter event metric and winter mean NDVI.
- Precipitation-adjusted measure: partial rank correlation after linearly removing ranked same-season total precipitation from both ranked variables.
- Macroregions reuse the established analytical grouping; they are not official physiographic units.
- Spatial blocks are defined by longitude/latitude bins of 0.25?, 0.5? and 1.0?. Within each macroregion/class/metric, the bootstrap resamples spatial blocks with replacement and calculates the median of block-level medians.
- 1,000 bootstrap replicates per combination; seed `20261201`; percentile 2.5?97.5% intervals.

The point estimate shown in the CSV is the median across all eligible cells; the bootstrap distribution resamples block-level medians, so its centre need not equal that all-cell median exactly. These intervals quantify sensitivity to spatial sampling of the observed cellwise correlation field, not temporal uncertainty or a causal-effect confidence interval.

## All-pixel results by macroregion

### 0.25? blocks

| Macroregion | Metric | Association | Cells | Blocks | Median rho | 95% interval |
|---|---|---:|---:|---:|---:|---:|

### 0.25? blocks

| Macroregion | Metric | Association | Cells | Blocks | Median rho | 95% interval |
|---|---|---:|---:|---:|---:|---:|
| North/northeast | Wet-day frequency | Raw | 3,413 | 169 | +0.400 | [+0.381, +0.435] |
| North/northeast | Wet-day frequency | Precipitation-adjusted | 3,413 | 169 | -0.069 | [-0.090, -0.048] |
| North/northeast | Longest dry spell | Raw | 3,413 | 169 | -0.290 | [-0.309, -0.264] |
| North/northeast | Longest dry spell | Precipitation-adjusted | 3,413 | 169 | -0.061 | [-0.074, -0.028] |
| West/coastal/upland | Wet-day frequency | Raw | 2,512 | 127 | +0.173 | [+0.147, +0.226] |
| West/coastal/upland | Wet-day frequency | Precipitation-adjusted | 2,512 | 127 | -0.074 | [-0.109, -0.028] |
| West/coastal/upland | Longest dry spell | Raw | 2,512 | 127 | -0.211 | [-0.246, -0.182] |
| West/coastal/upland | Longest dry spell | Precipitation-adjusted | 2,512 | 127 | -0.093 | [-0.116, -0.044] |
| South/Damascus | Wet-day frequency | Raw | 1,450 | 75 | -0.025 | [-0.093, +0.084] |
| South/Damascus | Wet-day frequency | Precipitation-adjusted | 1,450 | 75 | -0.088 | [-0.182, +0.006] |
| South/Damascus | Longest dry spell | Raw | 1,450 | 75 | -0.060 | [-0.113, +0.022] |
| South/Damascus | Longest dry spell | Precipitation-adjusted | 1,450 | 75 | -0.031 | [-0.081, +0.080] |

### 0.5? blocks

| Macroregion | Metric | Association | Cells | Blocks | Median rho | 95% interval |
|---|---|---:|---:|---:|---:|---:|
| North/northeast | Wet-day frequency | Raw | 3,413 | 52 | +0.400 | [+0.340, +0.458] |
| North/northeast | Wet-day frequency | Precipitation-adjusted | 3,413 | 52 | -0.069 | [-0.106, -0.021] |
| North/northeast | Longest dry spell | Raw | 3,413 | 52 | -0.290 | [-0.301, -0.239] |
| North/northeast | Longest dry spell | Precipitation-adjusted | 3,413 | 52 | -0.061 | [-0.077, -0.025] |
| West/coastal/upland | Wet-day frequency | Raw | 2,512 | 39 | +0.173 | [+0.126, +0.266] |
| West/coastal/upland | Wet-day frequency | Precipitation-adjusted | 2,512 | 39 | -0.074 | [-0.130, -0.035] |
| West/coastal/upland | Longest dry spell | Raw | 2,512 | 39 | -0.211 | [-0.254, -0.162] |
| West/coastal/upland | Longest dry spell | Precipitation-adjusted | 2,512 | 39 | -0.093 | [-0.136, -0.034] |
| South/Damascus | Wet-day frequency | Raw | 1,450 | 26 | -0.025 | [-0.098, +0.199] |
| South/Damascus | Wet-day frequency | Precipitation-adjusted | 1,450 | 26 | -0.088 | [-0.210, +0.080] |
| South/Damascus | Longest dry spell | Raw | 1,450 | 26 | -0.060 | [-0.195, +0.070] |
| South/Damascus | Longest dry spell | Precipitation-adjusted | 1,450 | 26 | -0.031 | [-0.111, +0.112] |

### 1? blocks

| Macroregion | Metric | Association | Cells | Blocks | Median rho | 95% interval |
|---|---|---:|---:|---:|---:|---:|
| North/northeast | Wet-day frequency | Raw | 3,413 | 19 | +0.400 | [+0.361, +0.475] |
| North/northeast | Wet-day frequency | Precipitation-adjusted | 3,413 | 19 | -0.069 | [-0.137, -0.025] |
| North/northeast | Longest dry spell | Raw | 3,413 | 19 | -0.290 | [-0.295, -0.229] |
| North/northeast | Longest dry spell | Precipitation-adjusted | 3,413 | 19 | -0.061 | [-0.092, -0.014] |
| West/coastal/upland | Wet-day frequency | Raw | 2,512 | 16 | +0.173 | [+0.081, +0.260] |
| West/coastal/upland | Wet-day frequency | Precipitation-adjusted | 2,512 | 16 | -0.074 | [-0.170, -0.009] |
| West/coastal/upland | Longest dry spell | Raw | 2,512 | 16 | -0.211 | [-0.246, -0.077] |
| West/coastal/upland | Longest dry spell | Precipitation-adjusted | 2,512 | 16 | -0.093 | [-0.136, -0.016] |
| South/Damascus | Wet-day frequency | Raw | 1,450 | 10 | -0.025 | [-0.160, +0.334] |
| South/Damascus | Wet-day frequency | Precipitation-adjusted | 1,450 | 10 | -0.088 | [-0.229, +0.256] |
| South/Damascus | Longest dry spell | Raw | 1,450 | 10 | -0.060 | [-0.204, +0.119] |
| South/Damascus | Longest dry spell | Precipitation-adjusted | 1,450 | 10 | -0.031 | [-0.161, +0.127] |

## Land-cover stratification: 0.5? blocks

The following table reports the 0.5? block bootstrap for each supported class. Intervals are not interpreted where fewer than 10 blocks are available; the figure masks those combinations.

| Region | Class | Metric | Association | Cells | Blocks | Median rho | 95% interval |
|---|---|---|---|---:|---:|---:|---:|
| North/northeast | All pixels | Wet-day frequency | Raw | 3,413 | 52 | +0.400 | [+0.340, +0.458] |
| North/northeast | All pixels | Wet-day frequency | Precipitation-adjusted | 3,413 | 52 | -0.069 | [-0.106, -0.021] |
| North/northeast | All pixels | Longest dry spell | Raw | 3,413 | 52 | -0.290 | [-0.301, -0.239] |
| North/northeast | All pixels | Longest dry spell | Precipitation-adjusted | 3,413 | 52 | -0.061 | [-0.077, -0.025] |
| North/northeast | Grassland | Wet-day frequency | Raw | 1,909 | 49 | +0.408 | [+0.308, +0.448] |
| North/northeast | Grassland | Wet-day frequency | Precipitation-adjusted | 1,909 | 49 | -0.088 | [-0.137, -0.035] |
| North/northeast | Grassland | Longest dry spell | Raw | 1,909 | 49 | -0.323 | [-0.323, -0.262] |
| North/northeast | Grassland | Longest dry spell | Precipitation-adjusted | 1,909 | 49 | -0.076 | [-0.108, -0.045] |
| North/northeast | Cropland | Wet-day frequency | Raw | 2,378 | 45 | +0.440 | [+0.381, +0.476] |
| North/northeast | Cropland | Wet-day frequency | Precipitation-adjusted | 2,378 | 45 | -0.062 | [-0.097, -0.007] |
| North/northeast | Cropland | Longest dry spell | Raw | 2,378 | 45 | -0.307 | [-0.321, -0.242] |
| North/northeast | Cropland | Longest dry spell | Precipitation-adjusted | 2,378 | 45 | -0.065 | [-0.096, -0.025] |
| North/northeast | Tree cover | Wet-day frequency | Raw | 84 | 17 | +0.383 | [+0.098, +0.384] |
| North/northeast | Tree cover | Wet-day frequency | Precipitation-adjusted | 84 | 17 | -0.005 | [-0.162, +0.051] |
| North/northeast | Tree cover | Longest dry spell | Raw | 84 | 17 | -0.246 | [-0.297, -0.071] |
| North/northeast | Tree cover | Longest dry spell | Precipitation-adjusted | 84 | 17 | -0.022 | [-0.173, +0.000] |
| North/northeast | Built-up | Wet-day frequency | Raw | 461 | 39 | +0.469 | [+0.423, +0.494] |
| North/northeast | Built-up | Wet-day frequency | Precipitation-adjusted | 461 | 39 | +0.029 | [-0.076, +0.068] |
| North/northeast | Built-up | Longest dry spell | Raw | 461 | 39 | -0.341 | [-0.380, -0.308] |
| North/northeast | Built-up | Longest dry spell | Precipitation-adjusted | 461 | 39 | -0.086 | [-0.117, -0.046] |
| North/northeast | Bare/sparse | Wet-day frequency | Raw | 2,409 | 47 | +0.359 | [+0.335, +0.436] |
| North/northeast | Bare/sparse | Wet-day frequency | Precipitation-adjusted | 2,409 | 47 | -0.084 | [-0.119, -0.028] |
| North/northeast | Bare/sparse | Longest dry spell | Raw | 2,409 | 47 | -0.268 | [-0.334, -0.236] |
| North/northeast | Bare/sparse | Longest dry spell | Precipitation-adjusted | 2,409 | 47 | -0.058 | [-0.069, -0.029] |
| North/northeast | Shrubland | Wet-day frequency | Raw | 27 | 5 | +0.526 | not reported (<10 blocks) |
| North/northeast | Shrubland | Wet-day frequency | Precipitation-adjusted | 27 | 5 | +0.023 | not reported (<10 blocks) |
| North/northeast | Shrubland | Longest dry spell | Raw | 27 | 5 | -0.293 | not reported (<10 blocks) |
| North/northeast | Shrubland | Longest dry spell | Precipitation-adjusted | 27 | 5 | +0.032 | not reported (<10 blocks) |
| West/coastal/upland | All pixels | Wet-day frequency | Raw | 2,512 | 39 | +0.173 | [+0.126, +0.266] |
| West/coastal/upland | All pixels | Wet-day frequency | Precipitation-adjusted | 2,512 | 39 | -0.074 | [-0.130, -0.035] |
| West/coastal/upland | All pixels | Longest dry spell | Raw | 2,512 | 39 | -0.211 | [-0.254, -0.162] |
| West/coastal/upland | All pixels | Longest dry spell | Precipitation-adjusted | 2,512 | 39 | -0.093 | [-0.136, -0.034] |
| West/coastal/upland | Tree cover | Wet-day frequency | Raw | 325 | 14 | +0.229 | [+0.224, +0.374] |
| West/coastal/upland | Tree cover | Wet-day frequency | Precipitation-adjusted | 325 | 14 | +0.039 | [-0.030, +0.135] |
| West/coastal/upland | Tree cover | Longest dry spell | Raw | 325 | 14 | -0.148 | [-0.280, -0.147] |
| West/coastal/upland | Tree cover | Longest dry spell | Precipitation-adjusted | 325 | 14 | -0.064 | [-0.211, -0.020] |
| West/coastal/upland | Grassland | Wet-day frequency | Raw | 1,526 | 35 | +0.214 | [+0.155, +0.297] |
| West/coastal/upland | Grassland | Wet-day frequency | Precipitation-adjusted | 1,526 | 35 | -0.006 | [-0.126, +0.001] |
| West/coastal/upland | Grassland | Longest dry spell | Raw | 1,526 | 35 | -0.233 | [-0.287, -0.159] |
| West/coastal/upland | Grassland | Longest dry spell | Precipitation-adjusted | 1,526 | 35 | -0.112 | [-0.131, -0.037] |
| West/coastal/upland | Cropland | Wet-day frequency | Raw | 792 | 25 | +0.309 | [+0.216, +0.350] |
| West/coastal/upland | Cropland | Wet-day frequency | Precipitation-adjusted | 792 | 25 | +0.054 | [-0.062, +0.087] |
| West/coastal/upland | Cropland | Longest dry spell | Raw | 792 | 25 | -0.284 | [-0.377, -0.224] |
| West/coastal/upland | Cropland | Longest dry spell | Precipitation-adjusted | 792 | 25 | -0.140 | [-0.216, -0.073] |
| West/coastal/upland | Built-up | Wet-day frequency | Raw | 365 | 19 | +0.365 | [+0.284, +0.408] |
| West/coastal/upland | Built-up | Wet-day frequency | Precipitation-adjusted | 365 | 19 | +0.103 | [+0.033, +0.235] |
| West/coastal/upland | Built-up | Longest dry spell | Raw | 365 | 19 | -0.287 | [-0.356, -0.237] |
| West/coastal/upland | Built-up | Longest dry spell | Precipitation-adjusted | 365 | 19 | -0.132 | [-0.240, -0.049] |
| West/coastal/upland | Bare/sparse | Wet-day frequency | Raw | 1,713 | 33 | +0.130 | [+0.095, +0.218] |
| West/coastal/upland | Bare/sparse | Wet-day frequency | Precipitation-adjusted | 1,713 | 33 | -0.134 | [-0.150, -0.041] |
| West/coastal/upland | Bare/sparse | Longest dry spell | Raw | 1,713 | 33 | -0.198 | [-0.258, -0.161] |
| West/coastal/upland | Bare/sparse | Longest dry spell | Precipitation-adjusted | 1,713 | 33 | -0.091 | [-0.112, -0.023] |
| West/coastal/upland | Shrubland | Wet-day frequency | Raw | 233 | 14 | +0.210 | [+0.178, +0.418] |
| West/coastal/upland | Shrubland | Wet-day frequency | Precipitation-adjusted | 233 | 14 | +0.032 | [-0.016, +0.118] |
| West/coastal/upland | Shrubland | Longest dry spell | Raw | 233 | 14 | -0.125 | [-0.338, -0.119] |
| West/coastal/upland | Shrubland | Longest dry spell | Precipitation-adjusted | 233 | 14 | -0.054 | [-0.206, -0.026] |
| South/Damascus | All pixels | Wet-day frequency | Raw | 1,450 | 26 | -0.025 | [-0.098, +0.199] |
| South/Damascus | All pixels | Wet-day frequency | Precipitation-adjusted | 1,450 | 26 | -0.088 | [-0.210, +0.080] |
| South/Damascus | All pixels | Longest dry spell | Raw | 1,450 | 26 | -0.060 | [-0.195, +0.070] |
| South/Damascus | All pixels | Longest dry spell | Precipitation-adjusted | 1,450 | 26 | -0.031 | [-0.111, +0.112] |
| South/Damascus | Grassland | Wet-day frequency | Raw | 518 | 20 | +0.284 | [-0.098, +0.253] |
| South/Damascus | Grassland | Wet-day frequency | Precipitation-adjusted | 518 | 20 | +0.182 | [-0.089, +0.212] |
| South/Damascus | Grassland | Longest dry spell | Raw | 518 | 20 | -0.235 | [-0.226, +0.042] |
| South/Damascus | Grassland | Longest dry spell | Precipitation-adjusted | 518 | 20 | -0.194 | [-0.190, +0.092] |
| South/Damascus | Bare/sparse | Wet-day frequency | Raw | 1,130 | 24 | -0.088 | [-0.121, +0.186] |
| South/Damascus | Bare/sparse | Wet-day frequency | Precipitation-adjusted | 1,130 | 24 | -0.160 | [-0.237, -0.033] |
| South/Damascus | Bare/sparse | Longest dry spell | Raw | 1,130 | 24 | +0.006 | [-0.235, +0.086] |
| South/Damascus | Bare/sparse | Longest dry spell | Precipitation-adjusted | 1,130 | 24 | +0.025 | [-0.109, +0.113] |
| South/Damascus | Built-up | Wet-day frequency | Raw | 253 | 11 | +0.332 | [+0.164, +0.394] |
| South/Damascus | Built-up | Wet-day frequency | Precipitation-adjusted | 253 | 11 | +0.186 | [+0.060, +0.310] |
| South/Damascus | Built-up | Longest dry spell | Raw | 253 | 11 | -0.239 | [-0.293, -0.156] |
| South/Damascus | Built-up | Longest dry spell | Precipitation-adjusted | 253 | 11 | -0.200 | [-0.265, -0.097] |
| South/Damascus | Cropland | Wet-day frequency | Raw | 480 | 16 | +0.299 | [+0.027, +0.378] |
| South/Damascus | Cropland | Wet-day frequency | Precipitation-adjusted | 480 | 16 | +0.129 | [+0.043, +0.223] |
| South/Damascus | Cropland | Longest dry spell | Raw | 480 | 16 | -0.168 | [-0.218, -0.012] |
| South/Damascus | Cropland | Longest dry spell | Precipitation-adjusted | 480 | 16 | -0.100 | [-0.150, -0.033] |
| South/Damascus | Tree cover | Wet-day frequency | Raw | 99 | 8 | +0.270 | not reported (<10 blocks) |
| South/Damascus | Tree cover | Wet-day frequency | Precipitation-adjusted | 99 | 8 | +0.150 | not reported (<10 blocks) |
| South/Damascus | Tree cover | Longest dry spell | Raw | 99 | 8 | -0.179 | not reported (<10 blocks) |
| South/Damascus | Tree cover | Longest dry spell | Precipitation-adjusted | 99 | 8 | -0.148 | not reported (<10 blocks) |
| South/Damascus | Shrubland | Wet-day frequency | Raw | 26 | 5 | +0.192 | not reported (<10 blocks) |
| South/Damascus | Shrubland | Wet-day frequency | Precipitation-adjusted | 26 | 5 | +0.160 | not reported (<10 blocks) |
| South/Damascus | Shrubland | Longest dry spell | Raw | 26 | 5 | -0.209 | not reported (<10 blocks) |
| South/Damascus | Shrubland | Longest dry spell | Precipitation-adjusted | 26 | 5 | -0.200 | not reported (<10 blocks) |

## Interpretation

- The raw wet-day frequency association is positive in the North/northeast and West/coastal/upland groups, with 0.5? block-bootstrap intervals above zero. The corresponding raw longest-dry-spell association is negative in both groups, also with intervals below zero. These directions persist across the 0.25?, 0.5? and 1.0? block widths.
- In the South/Damascus group, all-pixel intervals include zero for both raw metrics at all three block widths. Its point estimates are close to zero and spatially less stable.
- Precipitation-adjusted all-pixel associations are weak in magnitude. In the North and West groups, their 0.5? intervals remain below zero, but they should not be read as evidence of an independent vegetation response: the cellwise partial correlations are small, and the adjustment is only for same-season total precipitation. In the South, intervals include zero.
- Land-cover results vary in support. Shrubland in the North and South has fewer than 10 blocks at 0.5?, so no interval is interpreted for those combinations. Larger blocks further reduce the number of independent spatial units.
- Block widths change the uncertainty intervals but not the all-pixel qualitative contrast between North/West and South.

## Limitations

- The 24-winter series is short and temporally dependent; the spatial bootstrap does not address temporal autocorrelation or leave-one-season-out uncertainty.
- Each cellwise correlation is an estimated statistic from at most 24 winters; the bootstrap resamples its spatial distribution and does not propagate all temporal estimation uncertainty.
- Spatial blocks are rectangular longitude/latitude bins, not equal-area projected blocks.
- WorldCover 2021 is fixed over the full record; class histories and land-cover change are not represented.
- Rainfall event metrics are cell-wide and repeated across land-cover strata; no class-specific rainfall exposure is measured.
- CHIRPS v3 RNL daily timing is disaggregated from pentadal totals using ERA5 daily precipitation. Event timing is not independent local daily gauge evidence.
- No causal inference, local significance, FDR-adjusted hotspot claim, or crop-yield validation is made.

## Reproducibility

Script: `src/analyze_chirps_v3_rnl_spatial_ndvi_macroregion_landcover_block_bootstrap.py`  
Cellwise results (local output): `spatial_ndvi_macroregion_landcover_cellwise_correlations.csv`  
Summary: `spatial_ndvi_macroregion_landcover_block_bootstrap.csv`  
Published summary: `web/assets/chirps_v3_rnl_daily_events/spatial_ndvi_macroregion_landcover_block_bootstrap.csv`  
Seed: `20261201`; 1,000 replicates per estimate.
