# Spatially blocked test using independent-product IMERG precipitation summaries

## Question and design

This analysis asks whether long-term wet-season precipitation summaries from GPM IMERG Final V07B add predictive information for the exploratory raw-only and leave-one-season-out (LOSO) stability cluster labels, beyond macroregion and dominant land cover. The comparison is conducted on the native IMERG 0.1-degree grid; IMERG precipitation is not interpolated to the 0.05-degree CHIRPS grid.

The 0.05-degree categorical label cells are mapped to their nearest native IMERG grid centre and aggregated by modal class. To limit mixed-support labels, each native cell must have at least three source labels and at least 75% modal purity for the target partition being analysed. The predictors are the 23-season mean October-April IMERG total and its interannual coefficient of variation. The incomplete 2022–23 MODIS winter is excluded to match the 23-season association labels.

The baseline contains macroregion and modal dominant land cover. Three augmented models add IMERG mean precipitation, interannual variability, or both. Five-fold spatially grouped cross-validation is repeated at 0.5-degree and 1.0-degree block widths. Numeric predictors are standardised within each training fold. A 500-replicate macroregion-stratified spatial block bootstrap resamples the fixed out-of-fold predictions and does not refit models.

## Results

| partition         |   block_width_deg | comparison             |   n_native_cells |   n_folds |   min_label_subcells |   min_cluster_purity |   baseline_auc |   model_auc |   delta_auc |   baseline_brier |   model_brier |   delta_brier |   bootstrap_delta_auc_q025 |   bootstrap_delta_auc_q975 |   bootstrap_delta_brier_q025 |   bootstrap_delta_brier_q975 |   bootstrap_replicates |
|:------------------|------------------:|:-----------------------|-----------------:|----------:|---------------------:|---------------------:|---------------:|------------:|------------:|-----------------:|--------------:|--------------:|---------------------------:|---------------------------:|-----------------------------:|-----------------------------:|-----------------------:|
| raw_cluster       |            0.5000 | plus_imerg_mean        |             1491 |         5 |                    3 |               0.7500 |         0.8714 |      0.8885 |      0.0171 |           0.1286 |        0.1267 |       -0.0019 |                    -0.0010 |                     0.0349 |                      -0.0077 |                       0.0048 |                    500 |
| raw_cluster       |            0.5000 | plus_imerg_cv          |             1491 |         5 |                    3 |               0.7500 |         0.8714 |      0.8784 |      0.0070 |           0.1286 |        0.1280 |       -0.0006 |                    -0.0037 |                     0.0183 |                      -0.0040 |                       0.0034 |                    500 |
| raw_cluster       |            0.5000 | plus_imerg_mean_and_cv |             1491 |         5 |                    3 |               0.7500 |         0.8714 |      0.8829 |      0.0115 |           0.1286 |        0.1286 |        0.0001 |                    -0.0050 |                     0.0278 |                      -0.0059 |                       0.0071 |                    500 |
| raw_cluster       |            1.0000 | plus_imerg_mean        |             1491 |         5 |                    3 |               0.7500 |         0.8628 |      0.8785 |      0.0157 |           0.1340 |        0.1334 |       -0.0006 |                    -0.0153 |                     0.0450 |                      -0.0103 |                       0.0124 |                    500 |
| raw_cluster       |            1.0000 | plus_imerg_cv          |             1491 |         5 |                    3 |               0.7500 |         0.8628 |      0.8661 |      0.0034 |           0.1340 |        0.1338 |       -0.0002 |                    -0.0209 |                     0.0220 |                      -0.0052 |                       0.0058 |                    500 |
| raw_cluster       |            1.0000 | plus_imerg_mean_and_cv |             1491 |         5 |                    3 |               0.7500 |         0.8628 |      0.8729 |      0.0101 |           0.1340 |        0.1341 |        0.0001 |                    -0.0231 |                     0.0383 |                      -0.0096 |                       0.0133 |                    500 |
| stability_cluster |            0.5000 | plus_imerg_mean        |             1405 |         5 |                    3 |               0.7500 |         0.6628 |      0.6659 |      0.0031 |           0.1638 |        0.1641 |        0.0003 |                    -0.0106 |                     0.0163 |                      -0.0020 |                       0.0025 |                    500 |
| stability_cluster |            0.5000 | plus_imerg_cv          |             1405 |         5 |                    3 |               0.7500 |         0.6628 |      0.6951 |      0.0323 |           0.1638 |        0.1612 |       -0.0026 |                     0.0070 |                     0.0589 |                      -0.0080 |                       0.0038 |                    500 |
| stability_cluster |            0.5000 | plus_imerg_mean_and_cv |             1405 |         5 |                    3 |               0.7500 |         0.6628 |      0.6938 |      0.0310 |           0.1638 |        0.1618 |       -0.0020 |                     0.0080 |                     0.0557 |                      -0.0074 |                       0.0039 |                    500 |
| stability_cluster |            1.0000 | plus_imerg_mean        |             1405 |         5 |                    3 |               0.7500 |         0.6548 |      0.6583 |      0.0035 |           0.1673 |        0.1696 |        0.0023 |                    -0.0139 |                     0.0207 |                      -0.0001 |                       0.0050 |                    500 |
| stability_cluster |            1.0000 | plus_imerg_cv          |             1405 |         5 |                    3 |               0.7500 |         0.6548 |      0.6697 |      0.0149 |           0.1673 |        0.1676 |        0.0003 |                    -0.0088 |                     0.0406 |                      -0.0041 |                       0.0057 |                    500 |
| stability_cluster |            1.0000 | plus_imerg_mean_and_cv |             1405 |         5 |                    3 |               0.7500 |         0.6548 |      0.6624 |      0.0076 |           0.1673 |        0.1701 |        0.0028 |                    -0.0192 |                     0.0392 |                      -0.0013 |                       0.0075 |                    500 |

![Incremental spatial cross-validated AUC from IMERG precipitation summaries](imerg-cluster-spatial-cv.png)

## Sensitivity to label purity

The primary analysis requires at least three source subcells and at least 75% modal cluster-label purity. We repeated all models using only unanimous labels (100% modal purity), retaining at least three source subcells. This reduces the sample to 1,179 native cells for the raw-only partition and 992 for the LOSO-stability partition.

| partition | block_width_deg | comparison | n_native_cells | delta_auc | bootstrap_delta_auc_q025 | bootstrap_delta_auc_q975 | delta_brier |
|---|---:|---|---:|---:|---:|---:|---:|
| raw_cluster | 0.5 | plus_imerg_mean | 1179 | +0.0154 | -0.0108 | +0.0392 | +0.0014 |
| raw_cluster | 0.5 | plus_imerg_cv | 1179 | +0.0105 | +0.0004 | +0.0221 | -0.0024 |
| raw_cluster | 0.5 | plus_imerg_mean_and_cv | 1179 | +0.0118 | -0.0144 | +0.0348 | +0.0016 |
| raw_cluster | 1.0 | plus_imerg_mean | 1179 | +0.0277 | -0.0152 | +0.0713 | -0.0021 |
| raw_cluster | 1.0 | plus_imerg_cv | 1179 | +0.0142 | -0.0054 | +0.0329 | -0.0030 |
| raw_cluster | 1.0 | plus_imerg_mean_and_cv | 1179 | +0.0243 | -0.0200 | +0.0647 | -0.0017 |
| stability_cluster | 0.5 | plus_imerg_mean | 992 | -0.0167 | -0.0605 | +0.0130 | +0.0029 |
| stability_cluster | 0.5 | plus_imerg_cv | 992 | +0.0042 | -0.0313 | +0.0359 | +0.0008 |
| stability_cluster | 0.5 | plus_imerg_mean_and_cv | 992 | -0.0167 | -0.0624 | +0.0225 | +0.0033 |
| stability_cluster | 1.0 | plus_imerg_mean | 992 | +0.0024 | -0.0312 | +0.0325 | +0.0032 |
| stability_cluster | 1.0 | plus_imerg_cv | 992 | +0.0005 | -0.0336 | +0.0341 | -0.0005 |
| stability_cluster | 1.0 | plus_imerg_mean_and_cv | 992 | -0.0053 | -0.0399 | +0.0313 | +0.0022 |

![Sensitivity of IMERG interannual-CV predictive gain to native-cell cluster-label purity](imerg-cluster-purity-sensitivity.png)

The modest LOSO-stability gain for IMERG interannual CV under the 75% rule does not persist under unanimous label aggregation: the 100%-purity AUC intervals include zero at both block widths. A small raw-only CV gain remains at 0.5-degree blocks, but not at 1.0 degrees. This indicates that the primary cross-product signal is sensitive to the treatment of mixed native cells and should not be described as a robust, scale-independent result.

## Interpretation

The mean IMERG wet-season total adds only small AUC gains to the raw-only partition (+0.017 at 0.5-degree blocks and +0.016 at 1.0-degree blocks); both block-bootstrap intervals include zero. Adding interannual CV alone or together with the mean also yields intervals spanning zero at both widths. The precipitation-level mean therefore does not provide robust incremental separation of the raw-only labels in this test.

For the LOSO-stability partition, interannual IMERG precipitation CV adds +0.032 AUC at 0.5-degree blocks (95% block-bootstrap interval +0.007 to +0.059), but the gain falls to +0.015 at 1.0-degree blocks (interval -0.009 to +0.041). The combined mean-plus-CV model behaves similarly: +0.031 at 0.5 degrees (interval +0.008 to +0.056), versus +0.008 at 1.0 degrees (interval -0.019 to +0.039). The signal is therefore modest and sensitive to spatial block scale, not a scale-robust result.

None of the Brier-score intervals excludes zero. The AUC changes indicate limited changes in ranking, not a demonstrated improvement in probability calibration. The bootstrap intervals condition on fixed out-of-fold predictions and omit model-refitting uncertainty.

## Independence and interpretation limits

IMERG Final V07B is a multi-sensor satellite precipitation product, but Final processing includes monthly gauge analysis. CHIRPS also uses station data. Therefore, IMERG is an alternative precipitation product for cross-product robustness, not fully independent ground-truth validation. The target labels include CHIRPS-derived rainfall-event association features, so the products share the study period and may share some underlying gauge information.

The 0.1-degree IMERG values are not downscaled or interpolated to 0.05 degrees. Instead, categorical labels are aggregated to native IMERG cells; cells with fewer than three source labels or modal cluster purity below 0.75 are excluded. Results are conditional on this spatial aggregation and purity filter. The 23-season interannual CV is short and can be unstable for cells with low mean precipitation. The labels remain exploratory statistical partitions, not validated climate zones. No causal inference is made.

## Reproducibility

- IMERG product DOI: https://doi.org/10.5067/GPM/IMERG/3B-MONTH/07.
- Source archive: NCAR GDEX d736000, DOI https://doi.org/10.5065/KRNV-Y644.
- Monthly IMERG source files: `data/external/gpm_imerg_final_v07b/` (168 October-April V07B files).
- Wet-season native-grid panel generated by `src/analyze_chirps_imerg_full_period_native_grid.py`.
- This analysis: `src/analyze_modis_lst_cluster_imerg_spatial_cv.py`.
- Native cell predictors/labels, fold metrics, out-of-fold predictions, bootstrap records and manifest are under `assets/modis_lst_multivariate_patterns/`.
