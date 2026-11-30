# Spatially co-located CHIRPS rainfall-event and MODIS NDVI analysis (2001-2025)

## Purpose and spatial support

This phase replaces governorate-only matching with a common spatial support. The daily CHIRPS v3 RNL event metrics are retained on their native 0.05-degree grid. MODIS MOD13Q1.061 winter NDVI composites (October-April median, DetailedQA screened) are aggregated from the native MODIS sinusoidal grid into the corresponding CHIRPS cell footprints. Cell boundaries are constructed from the published CHIRPS grid-centre coordinates (0.05-degree spacing), densified before transformation to the MODIS sinusoidal CRS, and rasterized by MODIS pixel centres. No rainfall data are downscaled to the MODIS 231.66 m grid.

The rasterized footprints cover 3,502,382 MODIS pixel centres across 7,428 CHIRPS cells. Across the 24 winter seasons, 3,416,462 MODIS pixels per season are valid on average (97.55% of rasterized pixels); an average of 7,383 cells per season has at least one valid MODIS NDVI pixel. The analysis retains cell-class-season means with at least 10 valid MODIS pixels. The all-pixel panel has 177,036 cell-season pairs across 7,380 cells and 24 seasons.

## Main panel association: cell and season fixed effects

For the primary `t1_consecutive` event definition (wet day >=1 mm/day), Spearman rank variables were residualized for CHIRPS cell and winter-season fixed effects using alternating projections. The resulting coefficient measures whether within-cell deviations over time and within-season deviations across cells co-vary. A second coefficient additionally residualizes the rank of the cell-season precipitation total. It is a partial rank association, not a causal or independent validation statistic.

| Cell-wide rainfall metric | Two-way fixed-effect rank association | Additionally controlling cell-season total precipitation |
|---|---:|---:|
| Wet-day frequency | +0.118 | -0.010 |
| Event count | +0.044 | -0.042 |
| Longest dry spell | -0.018 | +0.016 |
| Top-event share | +0.007 | +0.021 |
| Mean event duration | +0.091 | +0.040 |

The associations are small after accounting for both fixed effects, and are near zero after controlling for seasonal precipitation totals. This indicates that much of the apparent rainfall-event / NDVI co-variation may be shared with total seasonal rainfall. The analysis does not isolate a causal effect of event timing or distribution.

Event-definition sensitivity for the all-pixel panel (two-way fixed effects and seasonal precipitation control):

| Event definition | Wet-day frequency | Event count | Longest dry spell | Mean event duration | Top-event share |
|---|---:|---:|---:|---:|---:|
| >=0.1 mm/day consecutive | +0.035 | -0.019 | -0.004 | +0.057 | +0.017 |
| >=1 mm/day consecutive (primary) | -0.010 | -0.042 | +0.016 | +0.040 | +0.021 |
| >=5 mm/day consecutive | -0.014 | -0.007 | +0.003 | +0.026 | +0.013 |
| >=1 mm/day with one-day bridge | -0.010 | -0.032 | +0.016 | +0.012 | -0.012 |

The weak, near-zero coefficients persist across the four event definitions. Mean event duration has the largest positive residual association (0.012 to 0.057), still small in magnitude.

## Land-cover-stratified NDVI within each CHIRPS footprint

WorldCover 2021 v200 modal classes were categorically aligned to the exact MODIS national grid using nearest-neighbour resampling. For each CHIRPS footprint, MODIS NDVI was averaged separately over valid pixels belonging to each fixed land-cover class. Rainfall metrics remain the same cell-wide exposure for all classes; they are not computed separately inside each class.

Primary `t1_consecutive` partial rank associations after cell and season fixed effects and control for cell-season total precipitation:

| Land-cover stratum | Cells represented | Wet-day frequency | Event count | Longest dry spell | Mean event duration | Top-event share |
|---|---:|---:|---:|---:|---:|---:|
| Tree cover | 508 | +0.004 | +0.084 | -0.075 | -0.043 | +0.004 |
| Shrubland | 286 | +0.018 | +0.113 | -0.055 | -0.036 | -0.026 |
| Grassland | 3,954 | -0.018 | -0.052 | +0.044 | +0.037 | +0.040 |
| Cropland | 3,652 | +0.016 | -0.012 | +0.032 | +0.043 | +0.014 |
| Built-up | 1,080 | +0.027 | -0.003 | +0.012 | +0.035 | -0.021 |
| Bare / sparse vegetation | 5,254 | -0.000 | -0.038 | -0.001 | +0.041 | -0.000 |

These class-specific coefficients are generally small and mixed in sign after seasonal precipitation control. They should not be interpreted as a ranking of ecological sensitivity. Built-up pixels can contain mixed urban vegetation; WorldCover 2021 is a fixed historical stratification, not a time-varying land-cover record. Herbaceous wetland was not interpreted because it had only 10 cells meeting the 10-pixel minimum.

## Spatial heterogeneity: cellwise temporal correlations

For each CHIRPS cell, the 24-season series was correlated with its own cell-aggregated NDVI series. At least 18 paired seasons were required; 7,375 cells met this criterion.

| Cellwise metric | Median Spearman rho | Positive cells |
|---|---:|---:|
| Wet-day frequency vs NDVI | +0.272 | 83.3% |
| Longest dry spell vs NDVI | -0.236 | 13.5% |

After partial rank control for each cell's seasonal precipitation total, the median coefficients were -0.074 for wet-day frequency (63.0% negative) and -0.068 for longest dry spell (65.0% negative). The reversal/attenuation demonstrates how strongly these local associations depend on seasonal rainfall totals. Cellwise maps are descriptive: adjacent cells are spatially dependent, and 24 seasons is a short time series for local correlation estimates.

## Figures and outputs

- `web/chirps-v3-rnl-spatial-ndvi-cell-correlations.png`: cellwise temporal association maps, raw and controlling seasonal totals.
- `web/chirps-v3-rnl-spatial-ndvi-landcover-fixed-effects.png`: land-cover-stratified two-way fixed-effect partial rank coefficients.
- `spatial_cell_season_landcover_ndvi.csv`: NDVI means and valid MODIS pixel counts per CHIRPS cell, season and class.
- `spatial_rainfall_ndvi_cell_panel.csv`: merged rainfall and NDVI panel.
- `spatial_rainfall_ndvi_associations.csv`: cell/season fixed-effect associations and precipitation-control sensitivity across four event definitions.
- `spatial_cellwise_temporal_ndvi_correlations.csv`: per-cell 24-season correlations.
- `spatial_cellwise_governorate_summary.csv`: descriptive governorate summaries of cellwise correlations.
- `spatial_modis_cell_coverage.csv` and `spatial_rainfall_ndvi_metadata.json`: spatial support and provenance diagnostics.

## Limitations

1. CHIRPS v3 RNL daily values use ERA5 daily precipitation to partition pentadal CHIRPS v3 totals. Daily event timing, intensity, event duration, and dry-spell timing are derived temporal disaggregation, not independent daily gauge observations.
2. No comprehensive in-country daily rain-gauge network is available for independent validation. CHIRPS and MODIS are not ground truth.
3. MODIS pixels are aggregated to 0.05-degree CHIRPS footprints; the 231.66 m NDVI grid does not provide 231.66 m rainfall information.
4. The cellwise rainfall exposure is repeated for each land-cover stratum within the same CHIRPS footprint. This is not a class-specific rainfall measurement or an ecological treatment comparison.
5. WorldCover 2021 is fixed for all 24 historical seasons and does not represent historical land-cover conversion, crop rotation, irrigation change, or urban expansion.
6. MODIS NDVI is affected by phenology, irrigation, crop calendars, management, temperature, soil, clouds, and snow. These factors are not fully controlled.
7. Fixed effects and precipitation partial ranks do not remove spatial autocorrelation, serial dependence, or all confounding. No causal inference, crop yield/loss estimate, drought impact estimate, or forecast is supported.
8. Cellwise correlations use 24 seasons and are exploratory. Governorate samples are highly unequal; Damascus, Quneitra, Tartous and Lattakia have particularly few 0.05-degree cells in this panel.

## Reproducibility

Main script: `src/analyze_chirps_v3_rnl_event_spatial_ndvi.py`. Cellwise mapping script: `src/analyze_chirps_v3_rnl_event_spatial_ndvi_maps.py`.
