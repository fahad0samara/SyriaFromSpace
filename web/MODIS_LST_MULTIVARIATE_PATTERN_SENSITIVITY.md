# Sensitivity analysis of exploratory MODIS LST multivariate patterns

## Purpose and design

This audit tests whether the exploratory two-cluster solution depends on the selected feature family or on bare/sparse-dominated cells. The reference solution uses 24 robust-standardised features (six relationships ? raw/precipitation-and-year-adjusted Spearman estimates ? raw/adjusted leave-one-season-out sign persistence), 6,967 complete cells and k=2. Alternative models retain k=2 and the same robust median/IQR scaling and deterministic seed. Feature subsets are: raw correlations only, adjusted correlations only, raw plus adjusted correlations, and LOSO stability only. A separate model removes cells whose dominant footprint class is bare/sparse. The land-cover class is not a clustering feature in any model; it is only a post-clustering descriptor. Alternative k=3?6 fits are also evaluated on the full feature matrix.

## Results

| Model | Cells | Features | Silhouette | Adjusted Rand index vs reference | Label-aligned agreement | Largest component share, cluster 1 / 2 |
|---|---:|---:|---:|---:|---:|---:|
| all_24_features | 6967 | 24 | 0.269 | 1.000 | 100.0% | 91.9% / 20.1% |
| raw_correlations_only | 6967 | 6 | 0.306 | 0.019 | 58.5% | 42.5% / 86.3% |
| precip_year_adjusted_only | 6967 | 6 | 0.170 | 0.227 | 73.8% | 48.0% / 68.2% |
| raw_and_adjusted_correlations | 6967 | 12 | 0.204 | 0.092 | 65.4% | 77.7% / 77.3% |
| LOSO_stability_only | 6967 | 12 | 0.330 | 0.994 | 99.9% | 20.0% / 91.9% |
| exclude_bare_sparse_cells | 3068 | 24 | 0.209 | 0.221 | 76.4% | 13.8% / 38.5% |

### Alternative cluster counts

| k | Silhouette |
|---:|---:|
| 2 | 0.269 |
| 3 | 0.158 |
| 4 | 0.194 |
| 5 | 0.137 |
| 6 | 0.146 |

## Key sensitivity finding

The full 24-feature reference partition is reproduced exactly when the same feature set is refitted (ARI = 1.000; label-aligned agreement = 100%). The LOSO-stability-only partition is almost identical to the reference (ARI = 0.994; aligned agreement = 99.9%), whereas raw-correlation-only features yield very low agreement (ARI = 0.019). The clustering is therefore dominated by leave-one-season-out sign-persistence features, not by the raw correlation magnitudes. This is a material qualification of what the clusters represent.

Removing all cells whose dominant footprint class is bare/sparse leaves 3,068 cells (44.0% of the reference population). The refitted partition has ARI = 0.221 against the reference labels on those cells; this indicates appreciable sensitivity to the bare/sparse-dominated part of the landscape. It is not proof that land cover causes the original partition.

Among k=2?6, k=2 has the highest sampled silhouette (0.269); k=4 is next (0.194), and k=3, k=5 and k=6 are lower. This supports retaining k=2 only as the best-separating exploratory choice among the tested counts, not as evidence of a naturally discrete two-zone system.

## Interpretation and limitations

ARI and aligned agreement compare each alternative partition with the reference labels; they are not validation against an external truth. Silhouette values indicate geometric separation in the corresponding feature space and are not directly equivalent across feature subsets. Rook-neighbour components are calculated on the native 0.05? cell-centre grid; largest-component share describes spatial connectedness, not a significance test. The bare/sparse exclusion is a population sensitivity test, not a statistical control for land cover. Cluster labels are arbitrary and can swap between fits. The original k=2 solution remains exploratory: moderate/low separation, strong spatial autocorrelation, non-independent cells, only 23 winter seasons underlying cellwise time correlations, and possible land-cover, phenology, irrigation, terrain and climate confounding. Neither the clusters nor their component maps should be presented as validated climatic/ecological zones or causal mechanisms.

## Reproducibility

Script: `src/analyze_modis_lst_multivariate_sensitivity.py`. Outputs: `modis_lst_multivariate_sensitivity.csv` and `modis_lst_multivariate_sensitivity_landcover.csv`. Random seed: 20261201. K-means initialisation: k-means++, 100 iterations. Silhouette: deterministic sample up to 1,200 cells. Spatial connectivity: rook adjacency on rounded 0.05? grid.
