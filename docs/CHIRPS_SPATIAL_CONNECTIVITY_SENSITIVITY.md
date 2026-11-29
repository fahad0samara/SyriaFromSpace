# Spatial connectivity sensitivity: 4-neighbour versus 8-neighbour

Connectivity was tested using cardinal (4-neighbour) and cardinal-plus-diagonal (8-neighbour) adjacency on the same approximate 0.05-degree grid. All flagged sets below are selected from CHIRPS record and this is a descriptive sensitivity check, not validation.

| Criterion | 4-neighbour components | Largest 4-neighbour component | 8-neighbour components | Largest 8-neighbour component |
|---|---:|---:|---:|---:|
| 500_2plus | 2 | 118 | 1 | 122 |
| 500_3plus | 2 | 80 | 2 | 80 |
| 500_5plus | 2 | 40 | 2 | 40 |
| 500_once | 1 | 206 | 1 | 206 |
| 700_2plus | 4 | 3 | 4 | 3 |
| 700_once | 1 | 82 | 1 | 82 |

## Findings

- Threshold sets ?500 mm once and ?700 mm once each remain a single component under both definitions.
- The ?500 mm two-or-more-month group changes from two components (118 and 4 cells) under 4-neighbour to one component under 8-neighbour. This is a diagonal bridging effect and should be explicitly treated as connectivity-definition sensitive.
- ?500 mm 3+ months, ?500 mm 5+ months and ?700 mm 2+ months are unchanged in component counts and largest-component sizes between these adjacency definitions.
- Sparse strict recurrence clusters have very few cells; topological interpretation is fragile.

The diagonal connection sensitivity reinforces that the broad one-time threshold footprint is topologically stable, but recurrence-based topology can depend on grid adjacency convention.
