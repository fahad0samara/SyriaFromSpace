# Full-period CHIRPS-IMERG comparison on native IMERG support

## Scope and harmonisation

This analysis compares 2001-10 through 2025-04 (168 months available across 24 October-April wet seasons) using CHIRPS monthly accumulations and GPM IMERG Final V07B monthly fields. IMERG is evaluated on its native 0.1-degree grid; CHIRPS 0.05-degree monthly rasters are aggregated to those cells using area-average resampling. Only cells with at least 99.9% CHIRPS source coverage are retained. The local CHIRPS monthly archive contains October-April only (168 months across 24 wet seasons); May-September files are absent and no missing months are imputed. The grid is clipped to the CHIRPS Syria raster extent; each month's valid native-cell count is reported rather than assumed constant.

IMERG monthly mean precipitation rates are converted to monthly accumulations by multiplying by the exact Gregorian calendar hours in each month, consistent with the established project convention. The IMERG randomError and gaugeRelativeWeighting fields are retained as product-internal diagnostics, not used as independent validation.

## Full-period monthly summary

- Months expected / available: 168 / 168.
- Matched cell-month records: 300,384.
- Unique native cells: 1,788.
- Valid native cells per month: 1788 to 1788.
- Median monthly spatial Pearson r: 0.784; Spearman rho: 0.692.
- Median across months of median cell-level CHIRPS-IMERG difference: -2.33 mm/month.
- Median across months of median cell-level CHIRPS/IMERG ratio: 0.874.

| Year | Months | Median Pearson r | Median difference (mm) | Median ratio |
|---|---:|---:|---:|---:|
| 2001 | 3 | 0.861 | -9.67 | 0.694 |
| 2002 | 7 | 0.825 | -1.94 | 0.901 |
| 2003 | 7 | 0.806 | -5.99 | 0.854 |
| 2004 | 7 | 0.795 | -0.54 | 0.962 |
| 2005 | 7 | 0.774 | 0.36 | 1.011 |
| 2006 | 7 | 0.778 | -6.70 | 0.862 |
| 2007 | 7 | 0.812 | -1.20 | 0.696 |
| 2008 | 7 | 0.731 | -5.32 | 0.794 |
| 2009 | 7 | 0.861 | -4.29 | 0.853 |
| 2010 | 7 | 0.791 | 0.02 | 0.931 |
| 2011 | 7 | 0.809 | -8.79 | 0.446 |
| 2012 | 7 | 0.867 | -16.89 | 0.623 |
| 2013 | 7 | 0.755 | -5.20 | 0.714 |
| 2014 | 7 | 0.775 | -3.28 | 0.810 |
| 2015 | 7 | 0.738 | -6.48 | 0.740 |
| 2016 | 7 | 0.778 | -5.39 | 0.751 |
| 2017 | 7 | 0.768 | 7.95 | 1.269 |
| 2018 | 7 | 0.762 | 1.45 | 1.057 |
| 2019 | 7 | 0.852 | -4.42 | 0.845 |
| 2020 | 7 | 0.833 | -4.70 | 0.716 |
| 2021 | 7 | 0.826 | 4.49 | 1.549 |
| 2022 | 7 | 0.763 | -2.27 | 0.621 |
| 2023 | 7 | 0.529 | 4.14 | 1.174 |
| 2024 | 7 | 0.756 | -3.68 | 0.652 |
| 2025 | 4 | 0.394 | 7.87 | 1.986 |

## Selection sensitivity: previously selected months versus the full record

The original 15-month event-focused subset is compared with the remaining 153 months. The two previously selected seven-month seasons (2002-03 and 2018-19) are also compared with the other 22 complete wet seasons.

| Monthly group | Months | Median Pearson r | Median Spearman rho | Median cell difference (mm/month) | Median ratio |
|---|---:|---:|---:|---:|---:|
| Selected 15 months | 15 | 0.806 | 0.775 | -5.99 | 0.855 |
| Remaining 153 months | 153 | 0.782 | 0.674 | -1.97 | 0.875 |

| Seasonal group | Seasons | Median Pearson r | Median Spearman rho | Median cell difference (mm/season) | Median ratio |
|---|---:|---:|---:|---:|---:|
| Selected 2 seasons | 2 | 0.849 | 0.854 | -77.30 | 0.769 |
| Remaining 22 seasons | 22 | 0.878 | 0.844 | -16.65 | 0.897 |

The selected subset has higher median monthly spatial correlation but more negative monthly cell differences. At the seasonal scale, the two selected seasons have a much more negative median difference and lower ratio than the other 22 seasons. This is direct evidence that the earlier event-focused subset is not representative of the full available wet-season record. The selected two seasons are only two observations; all values are descriptive and no correction factor or significance claim is supported.

<img src="chirps-imerg-full-period-selection-bias.png" alt="Selection sensitivity comparing previously selected event months and remaining months">

[Read the selection-bias audit](CHIRPS_IMERG_FULL_PERIOD_SELECTION_BIAS.md)

## October-April wet-season comparison

- Complete wet seasons: 24.
- Season-cell records: 42,912.
- Median seasonal spatial Pearson r: 0.875; Spearman rho: 0.844.
- Median seasonal cell-level CHIRPS-IMERG difference: -26.58 mm/season.
- Median seasonal cell-level CHIRPS/IMERG ratio: 0.867.

| Wet season | Cells | Pearson r | Median difference (mm) | Median ratio |
|---|---:|---:|---:|---:|
| 2001-02 | 1788 | 0.917 | -40.70 | 0.831 |
| 2002-03 | 1788 | 0.859 | -66.49 | 0.738 |
| 2003-04 | 1788 | 0.887 | 13.26 | 1.052 |
| 2004-05 | 1788 | 0.844 | -12.61 | 0.943 |
| 2005-06 | 1788 | 0.871 | -45.96 | 0.816 |
| 2006-07 | 1788 | 0.846 | -64.69 | 0.774 |
| 2007-08 | 1788 | 0.881 | -7.88 | 0.916 |
| 2008-09 | 1788 | 0.878 | -32.47 | 0.794 |
| 2009-10 | 1788 | 0.923 | 49.12 | 1.232 |
| 2010-11 | 1788 | 0.912 | -40.09 | 0.810 |
| 2011-12 | 1788 | 0.903 | -63.37 | 0.655 |
| 2012-13 | 1788 | 0.910 | -33.11 | 0.856 |
| 2013-14 | 1788 | 0.683 | -12.45 | 0.921 |
| 2014-15 | 1788 | 0.900 | -88.47 | 0.614 |
| 2015-16 | 1788 | 0.871 | -2.72 | 0.984 |
| 2016-17 | 1788 | 0.874 | -20.69 | 0.878 |
| 2017-18 | 1788 | 0.877 | 98.87 | 1.751 |
| 2018-19 | 1788 | 0.838 | -88.11 | 0.801 |
| 2019-20 | 1788 | 0.900 | -109.23 | 0.549 |
| 2020-21 | 1788 | 0.919 | -9.69 | 0.926 |
| 2021-22 | 1788 | 0.861 | 55.10 | 1.620 |
| 2022-23 | 1788 | 0.772 | -40.18 | 0.792 |
| 2023-24 | 1788 | 0.847 | 27.24 | 1.164 |
| 2024-25 | 1788 | 0.828 | 10.06 | 1.114 |

## Interpretation limits

This is a full available wet-season extension of the earlier 15-month selected-event comparison; it is not a full-calendar-year monthly series. It is not a gauge validation: IMERG Final monthly estimates incorporate gauge information and CHIRPS is not ground truth. The two products have different retrieval and adjustment systems. Spatial cell dependence and temporal autocorrelation mean pooled cell-month pairs are not independent; this report therefore emphasises month- and season-level summaries and does not report naive pooled significance tests. The CHIRPS full-coverage rule can exclude edge cells, and the number of valid cells is audited monthly. No correction factor, calibration, causal or accuracy claim is inferred.

## Data provenance

- NASA GPM IMERG Final monthly V07B product DOI: https://doi.org/10.5067/GPM/IMERG/3B-MONTH/07.
- NCAR Geoscience Data Exchange dataset d736000, DOI: https://doi.org/10.5065/KRNV-Y644.
- Monthly source HDF5 files were retrieved from the public OSDF HTTPS replica. The accompanying manifest records each file URL, byte size and SHA-256 digest.
- The IMERG precipitation variable identifies the merged microwave-infrared-gauge estimate; its gauge-relative-weighting and randomError fields are internal product diagnostics, not independent validation.

## Reproducibility

- `src/download_imerg_monthly_series.py` - resumable integrity-checked source downloader.
- `src/analyze_chirps_imerg_full_period_native_grid.py` - full-period native-grid analysis.
- `outputs/reports/imerg_v07b_download_manifest_full_period.json` - source URLs, sizes and SHA-256 hashes.
- `outputs/reports/chirps_imerg_full_period_native_0p1deg_monthly_metrics.csv` - monthly comparisons.
- `outputs/reports/chirps_imerg_full_period_native_0p1deg_wet_season_metrics.csv` - wet-season comparisons.
- `outputs/reports/chirps_imerg_full_period_native_0p1deg_wet_season_cell_summary.csv` - per-cell seasonal difference summary.
- The 300,384-row cell-month panel and 42,912-row cell-season panel are generated locally as compressed CSV intermediates and intentionally excluded from Git by the repository's `outputs/reports` ignore rule; rerun the analysis script to regenerate them from the 168 source HDF5 files in the download manifest.
- `outputs/reports/chirps_imerg_full_period_native_0p1deg_summary.json` - machine-readable summary.
- `web/chirps-imerg-full-period-native-grid.png` - full-period diagnostic figure.


## Current local source availability (audit 2026-12-15)

The historical 168-month results and their inventory hashes are retained. A fresh filesystem audit on 2026-12-15 found only 15 of the 168 IMERG HDF5 files listed in the full-period manifest; 153 files (about 2.84 GiB) are absent. The canonical `data/processed/chirps_codab_monthly/` folder currently contains no monthly GeoTIFF inputs. Therefore the 168-month products below are preserved historical derived outputs, not a full-period rerun reproduced from the source files currently present. Do not rerun this pipeline against production outputs until all source months are restored in an isolated workspace and outputs are compared. The separate 15-month native-grid reproduction does not validate the full-period series. See `outputs/work/imerg_recovery_20261215/FULL_PERIOD_SOURCE_DEPENDENCY_AUDIT_AR.md`.
