# CHIRPS?IMERG terrain-stratified comparison: DEM-covered western Syria subset

## Scope and coverage

This analysis links the 15-month matched CHIRPS?IMERG panel (October 2002?April 2003, December 2012, and October 2018?April 2019) to existing Copernicus DEM GLO-30 terrain samples. The precipitation panel contains 7,428 Syria grid cells, but terrain attributes are available for only 712 matching cells (9.59%). The matched terrain footprint is limited to approximately 35.775?36.975?E and 34.025?35.975?N in western Syria. It is not a national terrain sample and does not support countrywide inference.

The matched subset contains 10,680 cell-month records (712 cells ? 15 selected months). Elevation spans 0.9?2,415.5 m and slope 0?47.97?. Terrain values come from the existing `chirps_terrain_all_grid_cells.csv` Copernicus-derived sample; this phase does not fetch or interpolate new DEM coverage. Copernicus GLO-30 is a digital surface model, so slope/elevation can reflect surface features as well as bare-earth terrain.

## Cell-level comparison

For each matched cell, maximum monthly CHIRPS and IMERG values were calculated across the same 15 selected months. The median across the 712 cells was 31.1 mm for the difference (CHIRPS maximum minus IMERG maximum); median cell maximum ratio was 1.107. These summaries are conditional on the selected months and western DEM footprint.

| Threshold applied to each cell's 15-month maximum | CHIRPS cells | IMERG cells | Shared | Union | Jaccard |
|---:|---:|---:|---:|---:|---:|
| 200 mm | 526 | 627 | 526 | 627 | 0.839 |
| 250 mm | 444 | 476 | 437 | 483 | 0.905 |
| 300 mm | 375 | 322 | 319 | 378 | 0.844 |
| 350 mm | 333 | 169 | 169 | 333 | 0.508 |
| 400 mm | 293 | 54 | 54 | 293 | 0.184 |

At 250 mm, 7 cells were CHIRPS-only and 39 IMERG-only. At 400 mm, all 54 IMERG threshold cells were also CHIRPS threshold cells, while 239 additional cells crossed the threshold only in CHIRPS. Jaccard overlap describes spatial membership, not precipitation amount agreement.

## Terrain stratification

Cells were assigned to five equal-count quantile groups separately for elevation and slope. Elevation quintiles contained 142?143 cells each. The median cell maximum difference shifted from +135.2 mm in the lowest-elevation quintile (median elevation 171.5 m) to ?89.2 mm in the highest quintile (median elevation 1,015.5 m). Median maximum ratios shifted from 1.364 to 0.486. This is a pronounced descriptive gradient, not evidence that elevation causes product disagreement.

Slope stratification also showed a marked pattern: median maximum difference was ?15.9 mm in the middle slope quintile (median slope 3.26?), +102.0 mm in quintile 4 (8.00?), and +284.9 mm in quintile 5 (20.73?). The high-slope group also has higher median elevation and different rainfall exposure, so unadjusted slope associations are confounded.

Unadjusted cell-level Spearman correlations between slope and the cell maximum difference/ratio were +0.425/+0.418; elevation correlations were ?0.325/?0.314. These values are descriptive only. After residualising ranked slope and each ranked outcome against ranked elevation, longitude, and latitude, the partial rank associations were much smaller: +0.112 for maximum difference, +0.088 for maximum ratio, ?0.014 for median monthly difference, and ?0.038 for median monthly ratio. This attenuation indicates that the apparent bivariate slope pattern is largely shared with broad spatial/elevation gradients. It does not establish the absence of finer-scale terrain effects.

No cell-level nominal p-values are interpreted. Spatial dependence is substantial, and this phase did not estimate a spatial-block confidence interval. Block-bootstrap inference is therefore an explicit remaining limitation rather than something inferred from the nominal rank-test output.

## Interpretation and limitations

1. The terrain sample covers 9.6% of the Syria comparison grid and is geographically concentrated in western Syria. It cannot characterize the north-east, central steppe, or southern Syria terrain relationships.
2. The precipitation comparison uses 15 selected months, not the complete IMERG period. The selected months include previously identified high-rainfall episodes, so the panel is selection-conditioned.
3. CHIRPS and IMERG have different native spatial resolutions and retrieval systems. Resampling/interpolation choices do not create independent observations at the finer grid scale.
4. A DEM-derived slope/elevation association is not proof of orographic enhancement, retrieval error, or causal terrain control. Rainfall climatology, spatial position, product resolution, and sample selection may all contribute.
5. Copernicus GLO-30 is a DSM; it is not a bare-earth terrain model. This analysis inherits the existing DEM sampling method and does not add a full-coverage DEM audit.
6. IMERG is not ground truth, and no local gauge validation is available here. Neither product is declared more accurate based on this comparison.

## Reproducibility

Run:

```powershell
$env:MPLBACKEND='Agg'
.\.venv\Scripts\python.exe src\analyze_chirps_imerg_terrain_stratification.py
```

Primary outputs:

- `outputs/reports/chirps_imerg_terrain_cell_metrics.csv`
- `outputs/reports/chirps_imerg_terrain_quintile_summary.csv`
- `outputs/reports/chirps_imerg_terrain_threshold_overlap.csv`
- `outputs/reports/chirps_imerg_terrain_rank_associations.csv`
- `outputs/reports/chirps_imerg_terrain_partial_rank_associations.csv`
- `outputs/reports/chirps_imerg_terrain_quintile_edges.csv`
- `web/chirps-imerg-terrain-stratification.png`

The figure and tables are descriptive summaries of the 712-cell subset only.
