# Spatial topology of recurrent CHIRPS intense-rainfall cells in Syria

## Objective and definitions

Assess whether monthly precipitation cells with ?500 mm at least once during the 168-month CHIRPS period (Oct 2001?Apr 2025) form spatially connected belts or isolated clusters. Connectivity is defined on the nominal 0.05? grid using eight-neighbor adjacency. Cell area is an approximate latitude-adjusted area. This is exploratory spatial structure analysis; CHIRPS thresholding is not independent validation.

## Key results

- The 206 cells flagged at ?500 mm at least once form one connected component under eight-neighbor connectivity (and also four-neighbor connectivity).
- Approximate component area: 5,206 km? (latitude-adjusted; approximate).
- 82 cells reached ?700 mm; also one connected component, ~2,069 km?.
- 122 cells reached ?500 mm in ?2 months; one connected component, ~3,083 km?.
- ?500 mm in ?3 months: 82 cells across 2 components (80-cell main component; 2-cell secondary component).
- ?500 mm in ?5 months: 48 cells across 2 components (40-cell main component and 8-cell secondary component).
- ?700 mm in ?2 months: only 8 cells, four components; this indicates fragmented recurrence at the stricter recurrence/intensity definition.

## Results by criterion (8-neighbor components)

| Criterion | Components | Largest component (cells) | Approx. area (km?) |
|---|---:|---:|---:|
| >=500mm 2+ months | 1 | 122 | 3083 |
| >=500mm 3+ months | 2 | 80 | 2021 |
| >=500mm 5+ months | 2 | 40 | 1012 |
| >=500mm ever | 1 | 206 | 5206 |
| >=700mm 2+ months | 4 | 3 | 75 |
| >=700mm ever | 1 | 82 | 2069 |

## Interpretation

The cells flagged once form a contiguous footprint rather than scattered isolated locations, but this is partly inherent to the selected grid cells and threshold episode structure. Repeated events narrow into a dominant connected core plus smaller peripheral components as recurrence requirements increase. At ?700 mm repeated at least twice, the eight-cell sample breaks into four components, so this strict result is sparse and sensitive to definition. The connected footprint alone does not establish a meteorological mechanism or prove CHIRPS accuracy. No independent precipitation reference or inferential spatial population test is provided by this clustering.

## Method caveats

- Grid adjacency (8-neighbor) does not account for hydrological connectivity or terrain barriers.
- Approximate area calculated from nominal 0.05? grid cell dimensions and cosine latitude adjustment.
- Flagged cells were selected from CHIRPS values, so comparisons to IMERG are conditional and subject to selection effects.
- Cluster metrics do not imply the same storms occurred in different cells or that rain cells were simultaneous.
- A map depicts recurrence count for the 206 cells, not an all-grid surface.

![Cell recurrence map](../web/chirps-spatial-clusters.png)

## Outputs

- outputs/reports/chirps_extreme_spatial_cluster_metrics.csv
- outputs/reports/chirps_extreme_spatial_cluster_assignments.csv
- web/chirps-spatial-clusters.png
