# Terrain association of CHIRPS monthly extreme pixels

A focused terrain analysis sampled Copernicus DEM GLO-30 (public 30 m DSM tiles) at the location of CHIRPS cells that crossed 500 mm monthly precipitation in the 168-month series. Four 1-degree tiles were downloaded (N34/N35 x E035/E036), with SHA-256 manifest; raw tiles remain local and are not committed. This expanded coverage to all 206 threshold-crossing cells.

All 206 CHIRPS cells crossing 500 mm were matched to the sampled DEM tile coverage. The full matched set had mean elevation 494.8 m and mean calculated slope 15.0 degrees. By recurrence:

| Months crossing 500 mm | Matched cells | Mean elevation (m) | Median elevation (m) | Mean slope (degrees) |
|---|---:|---:|---:|---:|
| 1 | 84 | 311.9 | 223.7 | 10.5 |
| 2-4 | 74 | 437.2 | 397.8 | 17.5 |
| 5–8 | 37 | 717.6 | 743.9 | 19.8 |
| 9–16 | 11 | 1,090.4 | 1,136.4 | 15.1 |

Spearman rank correlation across all 206 matched cells: recurrence vs elevation **0.566**, recurrence vs slope **0.379**. These are descriptive associations for selected threshold-crossing pixels only, not a test across all basin cells or independent validation. All 206 threshold cells are represented in terrain summaries.

This pattern is consistent with the high-value cells clustering in mountainous/coastal terrain, but does not determine whether the high precipitation estimates are accurate, biased, or caused by orographic effects. Copernicus GLO-30 is a DSM (canopy/buildings may affect heights), and slope calculations here are an approximate local derivative of the 30 m elevation grid; sampled slopes were not reprojected to a metric CRS. Use the association as a diagnostic and avoid causal or validation claims.

Figure: `outputs/figures/chirps_extreme_pixels_terrain_overlay.png`. Data: `chirps_extreme_pixel_dem_samples.csv`, `chirps_extreme_pixel_top30_dem.csv`, `copernicus_dem_extreme_pixel_tile_manifest.csv`. Script: `src/analyze_chirps_extreme_pixel_dem.py`. Source tile data retained locally under `data/external/copernicus_dem_glo30_extremes/` and excluded from repository.

Copernicus DEM documentation: https://doi.org/10.5270/esa-c5d3d65. Product is a digital surface model and GLO-30 public tile access is free under Copernicus terms.
