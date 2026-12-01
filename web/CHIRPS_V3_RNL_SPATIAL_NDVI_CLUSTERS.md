# Spatial clustering of rainfall-event / winter NDVI associations

## Purpose and spatial unit

This audit asks whether cellwise 24-winter Spearman associations form contiguous spatial patterns on the native CHIRPS 0.05-degree grid. It uses 7,375 matched cells and rook adjacency (shared grid edge), yielding 14,454 undirected neighbour pairs. The four association fields are raw wet-day frequency, wet-day partial rank controlling seasonal precipitation, raw longest dry spell, and its precipitation-controlled partial rank. Each cell has 24 matched winters.

## Global spatial autocorrelation

| Metric | Field | Moran I | Permutation p | Null 95% interval |
|---|---|---:|---:|---:|
| wetday | full_spearman | 0.899 | 0.001 | -0.016 to 0.017 |
| wetday | full_partial | 0.723 | 0.001 | -0.016 to 0.016 |
| dryspell | full_spearman | 0.789 | 0.001 | -0.017 to 0.015 |
| dryspell | full_partial | 0.684 | 0.001 | -0.016 to 0.016 |

Moran?s I was calculated on the rook-neighbour graph. The two-sided permutation test used 999 random permutations of cell values, preserving the observed coefficient distribution but breaking its spatial arrangement (seed 20261201). The minimum attainable p-value is 0.001. These tests indicate strong positive spatial autocorrelation in all four fields; they are global tests, not local hotspot tests. The permutation null assumes exchangeability of cell values and does not model all forms of spatial nonstationarity or irregular boundary effects.

## Contiguous sign-stable components

A cell was classified by its full-series coefficient sign and whether that sign persisted under all 24 leave-one-winter-out omissions. Components use rook connectivity. Component-size permutation tests shuffle the binary class labels across the fixed set of Syria cells (999 permutations), preserving prevalence and the grid mask. They test whether the largest connected component is unusually large under spatially random label placement.

| Metric | Class | Cells (%) | Components | Largest component | Null 95th percentile | Permutation p |
|---|---|---:|---:|---:|---:|---:|
| wetday | raw_positive_stable | 5450 (73.9%) | 53 | 4857 | 5396 | 1.000 |
| wetday | raw_negative_stable | 727 (9.9%) | 62 | 552 | 7 | 0.001 |
| wetday | partial_negative_stable | 3004 (40.7%) | 255 | 1180 | 86 | 0.001 |
| wetday | partial_positive_stable | 1332 (18.1%) | 235 | 192 | 14 | 0.001 |
| dryspell | raw_positive_stable | 558 (7.6%) | 94 | 359 | 6 | 0.001 |
| dryspell | raw_negative_stable | 5690 (77.2%) | 70 | 5469 | 5660 | 1.000 |
| dryspell | partial_negative_stable | 2990 (40.5%) | 285 | 1521 | 84 | 0.001 |
| dryspell | partial_positive_stable | 1216 (16.5%) | 296 | 299 | 13 | 0.001 |

The broad majority-sign classes (raw positive wet-day and raw negative dry-spell) cover most of the domain; their largest components are not larger than the random-label null at this resolution (p=1.000). In contrast, the smaller opposite-sign raw classes and the precipitation-controlled stable-sign classes have largest components exceeding their random-label null (p=0.001). This is evidence of spatially organized coefficient patterns, not evidence that the underlying vegetation response is causal or locally statistically significant. The partial-rank signs are weak in median magnitude and only 57?59% of cells retain their partial sign under all omissions.

## Interpretation and limitations

- The raw cellwise correlations are spatially autocorrelated, so 7,375 cells must not be treated as independent replicates.
- Component tests are exploratory, global maximum-component tests; no cell-level local p-values or FDR-significant hotspots are claimed.
- The partial-rank coefficients control only same-season total precipitation; they do not control irrigation, crop calendars, land management, temperature, soil moisture, phenology or other confounders.
- The NDVI series spans only 24 winters. Temporal autocorrelation and multiple analytical choices remain relevant.
- CHIRPS v3 RNL daily values are disaggregated from pentadal totals using ERA5 daily precipitation; daily wet-day/event timing is not independent local gauge evidence.
- Rook adjacency is a transparent grid-topology choice. Results may differ under queen or distance-band weights.
- A sign stable under leave-one-season-out is not equivalent to a narrow uncertainty interval or statistical significance.

## Reproducibility

Script: `src/analyze_chirps_v3_rnl_event_spatial_ndvi_clusters.py`  
Outputs: `spatial_ndvi_rook_moran.csv`, `spatial_ndvi_rook_components.csv`  
Figure: `web/chirps-v3-rnl-spatial-ndvi-clusters.png`  
Permutations: 999; random seed: 20261201.
