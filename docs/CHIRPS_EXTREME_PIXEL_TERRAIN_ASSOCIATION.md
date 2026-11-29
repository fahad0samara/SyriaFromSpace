# Terrain association of CHIRPS monthly extreme pixels

A focused terrain analysis sampled Copernicus DEM GLO-30 (public 30 m DSM tiles) at the location of CHIRPS cells that crossed 500 mm monthly precipitation in the 168-month series. Four 1-degree tiles were downloaded (N34/N35 x E035/E036), with SHA-256 manifest; raw tiles remain local and are not committed. This expanded coverage to all 206 threshold-crossing cells.

All 206 CHIRPS cells crossing 500 mm were matched to the sampled DEM tile coverage. The full matched set had mean elevation 494.8 m and mean calculated slope 15.0 degrees. By recurrence:

| Months crossing 500 mm | Matched cells | Mean elevation (m) | Median elevation (m) | Mean slope (degrees) |
|---|---:|---:|---:|---:|
| 1 | 84 | 311.9 | 223.7 | 10.5 |
| 2-4 | 74 | 437.2 | 397.8 | 17.5 |
| 5â€“8 | 37 | 717.6 | 743.9 | 19.8 |
| 9â€“16 | 11 | 1,090.4 | 1,136.4 | 15.1 |

Spearman rank correlation across all 206 matched cells: recurrence vs elevation **0.566**, recurrence vs slope **0.379**. These are descriptive associations for selected threshold-crossing pixels only, not a test across all basin cells or independent validation. All 206 threshold cells are represented in terrain summaries.

This pattern is consistent with the high-value cells clustering in mountainous/coastal terrain, but does not determine whether the high precipitation estimates are accurate, biased, or caused by orographic effects. Copernicus GLO-30 is a DSM (canopy/buildings may affect heights), and slope calculations here are an approximate local derivative of the 30 m elevation grid; sampled slopes were not reprojected to a metric CRS. Use the association as a diagnostic and avoid causal or validation claims.

Figure: `outputs/figures/chirps_extreme_pixels_terrain_overlay.png`. Data: `chirps_extreme_pixel_dem_samples.csv`, `chirps_extreme_pixel_top30_dem.csv`, `copernicus_dem_extreme_pixel_tile_manifest.csv`. Script: `src/analyze_chirps_extreme_pixel_dem.py`. Source tile data retained locally under `data/external/copernicus_dem_glo30_extremes/` and excluded from repository.

Copernicus DEM documentation: https://doi.org/10.5270/esa-c5d3d65. Product is a digital surface model and GLO-30 public tile access is free under Copernicus terms.

## Local grid-cell context and a necessary qualification

To avoid interpreting only the 206 threshold-crossing cells, the analysis was expanded to every CHIRPS grid cell that could be sampled inside the four downloaded Copernicus tiles. This yielded 712 cells: 206 with at least one month >=500 mm and 506 without such a month. This is a local tile-coverage comparison, not a countrywide or basinwide sample.

| Group | Cells | Mean elevation (m) | Median elevation (m) | Mean slope (degrees) | Median slope (degrees) |
|---|---:|---:|---:|---:|---:|
| At least one month >=500 mm | 206 | 471.3 | 414.0 | 14.9 | 12.7 |
| No month >=500 mm | 506 | 551.4 | 445.0 | 4.1 | 2.1 |

Within this restricted sample, the high-rainfall group had a lower mean elevation but substantially higher slope. Unadjusted two-sided Mann-Whitney tests gave p=0.0053 for elevation and p=7.26e-39 for slope. These p-values are descriptive only: nearby raster cells are spatially autocorrelated, the four-tile window is geographically restricted, and no spatially blocked inference or multiple-testing adjustment was performed.

A key distinction emerged: across all 712 sampled cells, the maximum monthly CHIRPS value was negatively associated with elevation (Spearman rho=-0.354), while among the 206 cells already crossing 500 mm, recurrence frequency was positively associated with elevation (rho=0.566). Thus the data do not support a simplistic statement that higher elevation uniformly produces higher extreme monthly totals. Instead, the threshold-crossing cells are markedly steeper on average, and the subset with repeated threshold crossings tends to occur at higher elevations. Neither relationship establishes physical causation or product accuracy.

The grid context table is `outputs/reports/chirps_terrain_all_grid_cells.csv`; the plot is `outputs/figures/chirps_terrain_grid_context.png`; script: `src/analyze_chirps_terrain_grid_context.py`.

## Exploratory nearby-control matching

A further local comparison paired each high-rainfall cell with a distinct non-threshold cell within 15 km and within 250 m elevation difference. A greedy nearest-candidate procedure produced 59 unique pairs from the 206 high-rainfall cells; the median pair separation was 4.58 km (maximum 14.82 km), and median absolute elevation difference was 83.7 m. This is a constrained exploratory subset, not a representative matched sample of all 206 events.

| Paired metric | High-rainfall cell median | Nearby control median | Median paired difference | Paired Wilcoxon p-value |
|---|---:|---:|---:|---:|
| Slope (degrees) | 7.47 | 4.32 | +0.93 | 0.0226 |
| Maximum monthly CHIRPS (mm) | 538.2 | 463.6 | +78.2 | 2.39e-11 |

The slope difference persists in this limited nearby/elevation-constrained subset, but the effect is smaller than the unadjusted all-cell comparison. The CHIRPS maximum remains higher in the event cells, as expected from how the groups were defined. The matching is greedy rather than globally optimal, only 59 of 206 event cells found a distinct control under both constraints, and spatial dependence remains. P-values should therefore be read as descriptive, not as spatially independent inferential evidence. A separate nearest-neighbour sensitivity allowing control reuse (206 pairs) is retained in `chirps_extreme_nearest_controls_with_replacement.csv`; because controls can repeat and median separation is 11.1 km, it is not treated as independent confirmation.

Outputs: `chirps_extreme_spatial_matched_controls.csv` and `chirps_extreme_nearest_controls_with_replacement.csv`. Scripts: `src/analyze_chirps_spatial_matched_controls.py` and `src/analyze_chirps_nearest_controls_sensitivity.py`.


