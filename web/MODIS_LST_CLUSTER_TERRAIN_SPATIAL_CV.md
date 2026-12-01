# Spatially blocked predictive test of terrain contribution to LST partitions

## Question and design

This audit asks whether elevation and slope add out-of-sample information about the two exploratory cell partitions after macroregion and dominant footprint land cover are already known. It does not test whether terrain causes the LST/NDVI patterns.

For each target partition (raw-only and LOSO-stability), two ridge-regularised logistic models were compared: (1) macroregion + dominant land-cover class; and (2) the same predictors plus elevation and slope. Performance was estimated using five-fold spatially blocked cross-validation, with all cells in the same geographic block held out together. Block widths of 0.5° and 1.0° were examined. Continuous terrain variables were standardised using each training fold only. Metrics were computed from out-of-fold predictions pooled across all cells.

A 500-replicate macroregion-stratified spatial block bootstrap resampled the out-of-fold prediction records to describe the sampling variability of the change in ROC AUC and Brier score. It does not refit the models in each bootstrap replicate and therefore is not a full model-training uncertainty interval. AUC assesses ranking and the Brier score assesses probabilistic prediction error. The ridge penalty is L2=1.0; folds are greedily balanced on block-level class counts with seed 20261201.

## Results

| partition         |   block_width_deg |   n_cells |   n_folds |   baseline_auc |   terrain_auc |   delta_auc_terrain_minus_base |   baseline_brier |   terrain_brier |   delta_brier_terrain_minus_base |   bootstrap_delta_auc_q025 |   bootstrap_delta_auc_q975 |   bootstrap_delta_auc_median |   bootstrap_delta_brier_q025 |   bootstrap_delta_brier_q975 |   bootstrap_replicates |
|:------------------|------------------:|----------:|----------:|---------------:|--------------:|-------------------------------:|-----------------:|----------------:|---------------------------------:|---------------------------:|---------------------------:|-----------------------------:|-----------------------------:|-----------------------------:|-----------------------:|
| raw_cluster       |            0.5000 |      6967 |         5 |         0.8295 |        0.8355 |                         0.0060 |           0.1559 |          0.1579 |                           0.0020 |                    -0.0003 |                     0.0127 |                       0.0058 |                       0.0001 |                       0.0041 |                    500 |
| raw_cluster       |            1.0000 |      6967 |         5 |         0.8223 |        0.8272 |                         0.0050 |           0.1609 |          0.1623 |                           0.0014 |                    -0.0035 |                     0.0166 |                       0.0046 |                      -0.0004 |                       0.0037 |                    500 |
| stability_cluster |            0.5000 |      6967 |         5 |         0.6381 |        0.6512 |                         0.0131 |           0.1881 |          0.1872 |                          -0.0008 |                     0.0014 |                     0.0255 |                       0.0126 |                      -0.0020 |                       0.0004 |                    500 |
| stability_cluster |            1.0000 |      6967 |         5 |         0.6190 |        0.6187 |                        -0.0002 |           0.1939 |          0.1938 |                          -0.0001 |                    -0.0142 |                     0.0121 |                      -0.0006 |                      -0.0016 |                       0.0015 |                    500 |

![Change in spatially blocked out-of-fold AUC after adding elevation and slope](modis-lst-cluster-terrain-spatial-cv.png)

## Interpretation and limitations

For the raw-only partition, adding terrain changes pooled out-of-fold AUC by +0.006 at 0.5-degree blocks and +0.005 at 1-degree blocks; both block-bootstrap intervals include zero. For the LOSO-stability partition, the 0.5-degree AUC gain is +0.013 (interval +0.0014 to +0.0255), but at 1-degree blocks the gain is effectively zero (-0.0002; interval -0.0142 to +0.0121). The small 0.5-degree stability gain is therefore not retained at the coarser block width. Brier score worsens slightly for the raw-only model at 0.5 degrees (delta +0.0020; interval +0.0001 to +0.0041); the other three Brier intervals include zero. Overall, terrain adds no consistent predictive improvement across both partitions and spatial scales. This is not evidence that terrain defines the clusters.

A small or inconsistent change in out-of-fold performance means that terrain adds little demonstrated predictive information beyond macroregion and dominant land cover for these particular exploratory labels. It does not prove that terrain is irrelevant to climate, vegetation, or hydrology. The labels themselves were derived from the same LST/NDVI association features studied in the preceding phases; this is a diagnostic of label separability, not an independent validation of physical zones.

The folds are spatially grouped, but residual spatial dependence can remain across neighbouring blocks. Only two block widths and a linear additive terrain effect were tested. Logistic regression may miss nonlinear or interaction effects. Dominant land cover is a single fixed footprint label, not a complete land-use history. The bootstrap quantifies resampling of held-out spatial blocks conditional on fitted cross-validation predictions, not uncertainty from repeated model fitting. The source association features use 23 complete winters and have documented temporal and spatial limitations.

Do not interpret the clusters as validated environmental regions or use this test for causal claims. Copernicus DEM GLO-30 is a DSM; elevation and slope are sampled from the 9-arcsecond average-resampled surface.

## Reproducibility

Script: `src/analyze_modis_lst_cluster_terrain_spatial_cv.py`. Inputs: `terrain_national_cell_assignments.csv`; outputs include summary, fold-level metrics, out-of-fold cell predictions, block-bootstrap replicates and a method manifest under `assets/modis_lst_multivariate_patterns/terrain_national_spatial_cv_*`.
