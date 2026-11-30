# CHIRPS-IMERG comparison on the native IMERG grid

## Purpose and grid harmonisation

This analysis replaces point-sampling IMERG at CHIRPS 0.05-degree cell centres with a common-support comparison at the native IMERG 0.1-degree grid. The source files are monthly GPM IMERG Final V07B HDF5. The HDF5 `Grid/precipitation` variable is a monthly mean precipitation rate in mm/hr on a 3,600 x 1,800 longitude-latitude grid with approximately 0.1-degree spacing. CHIRPS v3 monthly accumulations (mm/month) were aggregated from 0.05-degree cells to the IMERG grid using area-overlap averaging (`rasterio.warp.Resampling.average`).

Only native IMERG cells with at least 99.9% CHIRPS source coverage were retained. This excludes partial boundary cells rather than allowing a different number of CHIRPS subcells to determine each native-cell average. The matched panel contains 1,788 native cells per month, 26,820 cell-month pairs, and 15 selected months. Each retained native cell is represented by four 0.05-degree CHIRPS cells in the previous cell-centre panel.

IMERG monthly mean rates were converted to monthly accumulations by multiplying by the exact number of Gregorian calendar hours in each month. The source HDF5 gauge-relative-weighting and random-error fields were retained as diagnostics, not used as validation or as weights in the comparison.

## Results

| Month | Matched native cells | CHIRPS mean (mm) | IMERG mean (mm) | Median difference (mm) | Median ratio | Pearson r | Spearman rho |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2002-10 | 1788 | 16.51 | 10.97 | 4.23 | 1.461 | 0.652 | 0.632 |
| 2002-11 | 1788 | 34.88 | 39.79 | -5.50 | 0.855 | 0.599 | 0.495 |
| 2002-12 | 1788 | 47.29 | 65.12 | -19.16 | 0.519 | 0.853 | 0.792 |
| 2003-01 | 1788 | 45.46 | 61.26 | -15.13 | 0.624 | 0.806 | 0.749 |
| 2003-02 | 1788 | 57.13 | 99.10 | -38.77 | 0.373 | 0.824 | 0.866 |
| 2003-03 | 1788 | 69.06 | 72.16 | -5.99 | 0.889 | 0.788 | 0.775 |
| 2003-04 | 1788 | 29.69 | 22.83 | 6.71 | 1.375 | 0.831 | 0.813 |
| 2012-12 | 1788 | 80.77 | 100.48 | -31.84 | 0.498 | 0.922 | 0.943 |
| 2018-10 | 1788 | 56.10 | 42.20 | 12.64 | 1.342 | 0.762 | 0.807 |
| 2018-11 | 1788 | 65.63 | 76.76 | -12.87 | 0.842 | 0.499 | 0.590 |
| 2018-12 | 1788 | 69.54 | 121.63 | -60.90 | 0.410 | 0.772 | 0.701 |
| 2019-01 | 1788 | 48.68 | 64.77 | -14.83 | 0.687 | 0.886 | 0.727 |
| 2019-02 | 1788 | 78.32 | 64.20 | 6.49 | 1.122 | 0.852 | 0.867 |
| 2019-03 | 1788 | 61.88 | 68.70 | -4.42 | 0.908 | 0.852 | 0.890 |
| 2019-04 | 1788 | 50.01 | 52.74 | -2.51 | 0.941 | 0.753 | 0.675 |

### Overall summary

- Matched cell-month pairs: 26,820; unique native cells: 1,788.
- Median of monthly spatial Pearson correlations: 0.806; Spearman correlations: 0.775.
- Median of monthly cell-level median differences (CHIRPS minus IMERG): -5.99 mm/month.
- Median of monthly cell-level median CHIRPS/IMERG ratios: 0.855.
- Median monthly IMERG gauge-relative weighting: 61.0%; median random error: 0.016 mm/hr.

### Scale-alignment audit

- Native grid matched cell-months cross-checked against the prior 0.05-degree panel: 26,820.
- Each comparison group contains four 0.05-degree CHIRPS cells: True.
- Median / maximum absolute difference between the four-cell arithmetic CHIRPS mean and area-overlap aggregation: 0.000156 / 0.024834 mm.
- Median / maximum absolute difference between the direct HDF5 IMERG value and the repeated nearest-native values in the prior panel: 0.000001 / 0.000015 mm.

## Interpretation and limitations

The common-grid comparison provides a more defensible spatial-support match than treating IMERG samples at 0.05-degree CHIRPS centres as independent fine-grid observations. The 1,788-cell sample is smaller than the earlier 7,428-cell panel because this analysis requires complete four-cell CHIRPS coverage within each 0.1-degree native cell. Results are therefore conditional on full-support interior cells and the 15 previously selected months.

The selected months are not a random sample of all months; they were chosen for prior episode/extreme analyses. Spatial cells and months are dependent. No inferential p-values are reported. IMERG Final V07B includes gauge information (the file identifies the merged microwave-infrared-gauge precipitation estimate); the gauge-relative-weighting field is a product diagnostic, not independent ground truth. Neither CHIRPS nor IMERG is treated as truth. This is a product-comparison and scale-sensitivity analysis, not validation, calibration, or causal inference.

## Reproducibility outputs

- `src/analyze_chirps_imerg_native_grid.py` ? native-grid extraction and comparison.
- `outputs/reports/chirps_imerg_native_0p1deg_matched_panel.csv` ? matched native-grid cell-month values and IMERG diagnostics.
- `outputs/reports/chirps_imerg_native_0p1deg_monthly_metrics.csv` ? month-level statistics.
- `outputs/reports/chirps_imerg_native_0p1deg_cell_summary.csv` ? per-cell medians.
- `outputs/reports/chirps_imerg_native_0p1deg_source_metadata.csv` ? source time bounds and coverage audit.
- `outputs/reports/chirps_imerg_native_0p1deg_scale_consistency.csv` and `.json` ? cross-check against the earlier 0.05-degree panel.
- `outputs/reports/chirps_imerg_native_0p1deg_summary.json` ? machine-readable summary.
- `web/chirps-imerg-native-grid.png` ? map and monthly correlation figure.
