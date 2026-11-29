# Spatial morphology of threshold-defined CHIRPS extreme rainfall cells

## Scope and method

Morphology metrics were calculated for thresholded cell sets in the 168-month Syria CHIRPS record (October 2001?April 2025), using eight-neighbour connectivity on the nominal 0.05-degree grid. Area and exposed-edge perimeter were approximated with latitude-scaled grid-cell dimensions. Compactness is 4?A/P?. PCA elongation is the square root of the major/minor covariance eigenvalue ratio in approximate local coordinates; singleton components lack a meaningful PCA elongation. These are descriptive metrics, not hydrological connectivity, storm trajectories or independent precipitation validation.

## Results

| Criterion | Components | Largest (cells) | Total area (km?) | Main component compactness | PCA elongation |
|---|---:|---:|---:|---:|---:|
| ?500 mm at least once | 1 | 206 | 5206 | 0.236 | 2.78 |
| ?700 mm at least once | 1 | 82 | 2069 | 0.224 | 4.73 |
| ?500 mm in 2+ months | 1 | 122 | 3083 | 0.180 | 3.76 |
| ?500 mm in 3+ months | 2 | 80 | 2072 | 0.158 | 5.09 |
| ?500 mm in 5+ months | 2 | 40 | 1213 | 0.359 | 3.36 |
| ?700 mm in 2+ months | 4 | 3 | 202 | 0.583 | 1.81 |

## Key morphology observations

- ?500 mm once: 206 cells form one connected component (~5,206 km?). Compactness ~0.236; PCA elongation ~2.78.
- ?700 mm once: 82 cells, one component (~2,069 km?), compactness ~0.224 and elongation ~4.73.
- ?500 mm in at least two months: 122 cells, one component (~3,083 km?); compactness ~0.180 and elongation ~3.76.
- ?500 mm in at least three months: 80-cell main component plus a two-cell secondary component; total ~2,072 km?.
- ?500 mm in at least five months: main component 40 cells and secondary component 8 cells; total ~1,213 km?.
- ?700 mm in at least two months: 8 cells in four components; a small and definition-sensitive footprint.

## Interpretation and limitations

Tighter intensity or recurrence filters reshape and fragment the footprint. The ?700 mm once footprint has greater PCA elongation than the ?500 mm footprint in this selected set, but the shape metrics are sensitive to thresholds, raster geometry and grid discretization. These observations do not demonstrate an orographic process, storm paths, or CHIRPS accuracy. Cells are selected from CHIRPS itself, spatial dependence is present, and no inferential or validation claim is made.

## Files

- outputs/reports/chirps_spatial_cluster_morphology.csv
- web/chirps-spatial-clusters.png
- web/spatial-clusters.html
