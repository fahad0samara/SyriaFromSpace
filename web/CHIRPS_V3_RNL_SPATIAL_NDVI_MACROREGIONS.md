# Geographic heterogeneity in cellwise rainfall-event / winter NDVI associations

## Study design

This analysis summarizes the 24-winter (2001?02 to 2024?25) cellwise Spearman correlations between CHIRPS v3 RNL daily-event metrics and MODIS winter NDVI. Each of 7,380 matched CHIRPS cells is assigned to a governorate using the existing cell-centre lookup. For each governorate and metric, the median across cells is calculated first. Macroregional summaries then use the median of governorate medians, giving each governorate equal weight rather than allowing large governorates to dominate.

The three macroregions reuse the project?s existing analytical grouping: North/northeast (4 governorates), West/coastal/upland (5), and South/Damascus (5). They are descriptive groupings, not official physiographic or climate regions.

Four fields are summarized: raw wet-day frequency correlation; wet-day partial rank correlation controlling same-season total precipitation; raw longest-dry-spell correlation; and its precipitation-controlled partial rank correlation. The partial rank values are not multivariable causal estimates.

## Macroregional results

| Macroregion | Metric | Governorates | Equal-governorate median rho | Governorate range | 95% bootstrap interval | Governors positive / negative |
|---|---|---:|---:|---:|---:|---:|
| North/northeast | Wet-day frequency ? raw | 4 | +0.399 | +0.323 to +0.484 | +0.323 to +0.484 | 4 / 0 |
| North/northeast | Wet-day frequency ? precipitation-adjusted | 4 | -0.072 | -0.085 to -0.027 | -0.085 to -0.027 | 0 / 4 |
| North/northeast | Longest dry spell ? raw | 4 | -0.277 | -0.386 to -0.236 | -0.386 to -0.236 | 0 / 4 |
| North/northeast | Longest dry spell ? precipitation-adjusted | 4 | -0.061 | -0.087 to -0.031 | -0.087 to -0.031 | 0 / 4 |
| South/Damascus | Wet-day frequency ? raw | 5 | +0.289 | -0.096 to +0.388 | -0.096 to +0.388 | 4 / 1 |
| South/Damascus | Wet-day frequency ? precipitation-adjusted | 5 | +0.100 | -0.161 to +0.303 | -0.161 to +0.303 | 4 / 1 |
| South/Damascus | Longest dry spell ? raw | 5 | -0.174 | -0.413 to +0.017 | -0.413 to +0.017 | 1 / 4 |
| South/Damascus | Longest dry spell ? precipitation-adjusted | 5 | -0.087 | -0.272 to +0.022 | -0.272 to +0.022 | 1 / 4 |
| West/coastal/upland | Wet-day frequency ? raw | 5 | +0.178 | +0.146 to +0.406 | +0.146 to +0.406 | 5 / 0 |
| West/coastal/upland | Wet-day frequency ? precipitation-adjusted | 5 | -0.052 | -0.129 to +0.070 | -0.129 to +0.070 | 2 / 3 |
| West/coastal/upland | Longest dry spell ? raw | 5 | -0.205 | -0.329 to -0.064 | -0.329 to -0.064 | 0 / 5 |
| West/coastal/upland | Longest dry spell ? precipitation-adjusted | 5 | -0.040 | -0.130 to +0.021 | -0.130 to +0.021 | 1 / 4 |

The raw wet-day/NDVI median is positive in every northern/northeastern and western/coastal/upland governorate, while the southern/Damascus grouping is more heterogeneous. Raw longest-dry-spell/NDVI medians are negative in all four northern/northeastern and all five western/coastal/upland governorates. The southern grouping has a negative median but includes a positive governorate-level median.

In the North/northeast, both precipitation-controlled median associations are negative across all four governorates (wet-day: -0.072; dry-spell: -0.061). In the West/coastal/upland grouping, adjusted medians are also negative but cross-governorate signs are mixed for wet-day frequency and mostly negative for dry spells. In the South/Damascus grouping, adjusted wet-day median is positive (+0.100) and adjusted dry-spell median negative (-0.087), but both have broad governorate ranges.

## Small-governorate sensitivity

The primary macroregional calculation includes all 14 governorates represented by matched cells. Damascus has only 5 matched cells and Quneitra 29, so a sensitivity analysis excludes governorates with fewer than 30 cells. This leaves 4 northern/northeastern, 5 western/coastal/upland and 3 southern/Damascus governorates. The northern and western raw-sign patterns are unchanged. In the south, the wet-day median remains positive (+0.260) and dry-spell median negative (-0.153), but the bootstrap intervals cross zero. The southern results therefore warrant particular caution and should not be read as a stable regional contrast.

| Macroregion | Metric | n governors | Median rho (min 30 cells) | 95% bootstrap interval |
|---|---|---:|---:|---:|
| North/northeast | Wet-day frequency ? raw | 4 | +0.399 | +0.323 to +0.484 |
| North/northeast | Wet-day frequency ? precipitation-adjusted | 4 | -0.072 | -0.085 to -0.027 |
| North/northeast | Longest dry spell ? raw | 4 | -0.277 | -0.386 to -0.236 |
| North/northeast | Longest dry spell ? precipitation-adjusted | 4 | -0.061 | -0.087 to -0.031 |
| South/Damascus | Wet-day frequency ? raw | 3 | +0.260 | -0.096 to +0.313 |
| South/Damascus | Wet-day frequency ? precipitation-adjusted | 3 | +0.083 | -0.161 to +0.123 |
| South/Damascus | Longest dry spell ? raw | 3 | -0.153 | -0.174 to +0.017 |
| South/Damascus | Longest dry spell ? precipitation-adjusted | 3 | -0.087 | -0.094 to +0.022 |
| West/coastal/upland | Wet-day frequency ? raw | 5 | +0.178 | +0.146 to +0.406 |
| West/coastal/upland | Wet-day frequency ? precipitation-adjusted | 5 | -0.052 | -0.129 to +0.070 |
| West/coastal/upland | Longest dry spell ? raw | 5 | -0.205 | -0.329 to -0.064 |
| West/coastal/upland | Longest dry spell ? precipitation-adjusted | 5 | -0.040 | -0.130 to +0.021 |

## Bootstrap and interpretation limits

Percentile intervals use 5,000 bootstrap resamples of governorates within each macroregion (seed 20261201). The governorate, not the grid cell, is the resampling unit. With only 3?5 governorates per macroregion, these intervals are coarse and should be treated as descriptive uncertainty summaries, not precise population confidence intervals. No formal between-macroregion hypothesis test is claimed.

- The cellwise temporal correlations each use 24 winters; temporal autocorrelation, phenology, irrigation, crop calendars, land management, temperature and soil moisture remain potential confounders.
- Spatial dependence among grid cells is why macroregional resampling is performed at governorate level. This does not fully remove dependence between adjacent governorates or all spatial nonstationarity.
- CHIRPS v3 RNL daily timing is disaggregated from pentadal totals using ERA5 daily precipitation; daily event timing is not independent local gauge evidence.
- Cell assignment uses the project?s existing governorate cell-centre lookup, not fractional polygon overlap.
- WorldCover 2021 and Copernicus DEM GLO-30 are not used in this analysis; land-cover and elevation-specific mechanisms are not inferred here.
- Correlation and partial rank association do not establish causal vegetation response to rainfall events.

## Reproducibility

Script: `src/analyze_chirps_v3_rnl_spatial_ndvi_macroregion_heterogeneity.py`  
Governorate table: `spatial_ndvi_governorate_heterogeneity.csv`  
Macroregion table: `spatial_ndvi_macroregion_heterogeneity.csv`  
Sensitivity table: `spatial_ndvi_macroregion_heterogeneity_min30cells.csv`  
Bootstrap replicates: 5,000; seed: 20261201.
