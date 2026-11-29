# Terrain association of CHIRPS monthly extreme pixels

A focused terrain analysis sampled Copernicus DEM GLO-30 (public 30 m DSM tiles) at the location of CHIRPS cells that crossed 500 mm monthly precipitation in the 168-month series. Two 1-degree tiles were downloaded (N35 E035 and N35 E036), with SHA-256 manifest; raw tiles remain local and are not committed.

Of 206 CHIRPS cells crossing 500 mm, 165 were matched to the sampled DEM tile coverage. The matched subset had mean elevation 483.7 m (median 406.1 m) and mean calculated slope 15.1 degrees. By recurrence:

| Months crossing 500 mm | Matched cells | Mean elevation (m) | Median elevation (m) | Mean slope (degrees) |
|---|---:|---:|---:|---:|
| 1 | 64 | 280.0 | 176.7 | 10.2 |
| 2–4 | 53 | 440.4 | 393.0 | 17.7 |
| 5–8 | 37 | 717.6 | 743.9 | 19.8 |
| 9–16 | 11 | 1,090.4 | 1,136.4 | 15.1 |

Spearman rank correlation in the matched sample: recurrence vs elevation **0.655**, recurrence vs slope **0.395**. These are descriptive associations for selected threshold-crossing pixels only, not a test across all basin cells or independent validation. The 41 unmatched threshold cells are not silently discarded from the overall CHIRPS recurrence counts; they simply are not represented in terrain summaries.

This pattern is consistent with the high-value cells clustering in mountainous/coastal terrain, but does not determine whether the high precipitation estimates are accurate, biased, or caused by orographic effects. Copernicus GLO-30 is a DSM (canopy/buildings may affect heights), and slope calculations here are an approximate local derivative of the 30 m elevation grid; sampled slopes were not reprojected to a metric CRS. Use the association as a diagnostic and avoid causal or validation claims.

Figure: `outputs/figures/chirps_extreme_pixels_terrain_overlay.png`. Data: `chirps_extreme_pixel_dem_samples.csv`, `chirps_extreme_pixel_top30_dem.csv`, `copernicus_dem_extreme_pixel_tile_manifest.csv`. Script: `src/analyze_chirps_extreme_pixel_dem.py`. Source tile data retained locally under `data/external/copernicus_dem_glo30_extremes/` and excluded from repository.

Copernicus DEM documentation: https://doi.org/10.5270/esa-c5d3d65. Product is a digital surface model and GLO-30 public tile access is free under Copernicus terms.
