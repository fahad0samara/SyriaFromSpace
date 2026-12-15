# Full-period area-weighted CHIRPS-IMERG comparison by governorate

## Spatial support and method

The analysis covers all 168 CHIRPS-available October-April months and 24 wet seasons. Rather than assigning a native 0.1-degree IMERG cell by its centre, each valid 0.05-degree CHIRPS pixel footprint is intersected with the 14 HDX/OCHA ADM1 polygons in equal-area EPSG:6933. Each CHIRPS pixel centre is mapped to its nearest native IMERG 0.1-degree cell; that IMERG value is assigned to up to four corresponding CHIRPS subpixels (1,788 cells have all four; 141 edge cells have 1-3). Governorate means are area-weighted by the exact CHIRPS-pixel / ADM1 intersection area.

This improves polygon coverage relative to the strict 0.1-degree complete-support cell-centre panel, but it is still a scale harmonisation approximation: each IMERG 0.1-degree value is piecewise constant over its four CHIRPS 0.05-degree subpixels. It does not create independent 0.05-degree IMERG information. Coverage fractions are reported for every governorate and month; no missing area is silently extrapolated.

## Pixel-to-native-cell audit

- Valid CHIRPS 0.05-degree pixels: 7,428.
- Unique native IMERG cells touched by those pixels: 1,929.
- CHIRPS subpixel count distribution per native cell: 1:42, 2:63, 3:36, 4:1788. The 1-3 subpixel cells occur at the raster/domain edge; they are weighted only by their actual polygon-intersection areas.
- Maximum nearest-centre distance: 0.0354 degrees.

## Governorate seasonal summary

| Governorate | Mean polygon coverage | Median seasonal difference (mm) | Median seasonal ratio | Seasons CHIRPS > IMERG | 2024-25 ratio | 2024-25 difference (mm) |
|---|---:|---:|---:|---:|---:|---:|
| Quneitra | 0.958 | 216.3 | 1.568 | 24/24 | 2.623 | 284.3 |
| As-Sweida | 0.988 | 71.2 | 1.553 | 22/24 | 2.132 | 61.4 |
| Lattakia | 0.952 | 323.3 | 1.473 | 23/24 | 2.077 | 434.9 |
| Tartous | 0.969 | 275.2 | 1.421 | 22/24 | 2.287 | 490.9 |
| Dar'a | 0.987 | 19.9 | 1.088 | 16/24 | 1.528 | 52.4 |
| Hama | 1.000 | -10.1 | 0.967 | 11/24 | 1.740 | 108.2 |
| Al-Hasakeh | 0.985 | -8.3 | 0.960 | 11/24 | 1.737 | 63.6 |
| Rural Damascus | 0.991 | -15.7 | 0.900 | 8/24 | 1.203 | 15.2 |
| Idleb | 0.984 | -65.8 | 0.885 | 5/24 | 1.344 | 70.3 |
| Ar-Raqqa | 0.998 | -34.8 | 0.840 | 7/24 | 1.298 | 24.8 |
| Aleppo | 0.992 | -53.9 | 0.836 | 5/24 | 1.078 | 10.9 |
| Deir-ez-Zor | 0.995 | -27.9 | 0.798 | 6/24 | 0.731 | -23.3 |
| Homs | 0.996 | -43.1 | 0.793 | 4/24 | 0.902 | -10.2 |
| Damascus | 1.000 | -80.6 | 0.672 | 4/24 | 1.286 | 26.4 |

## Support-coverage and cell-allocation sensitivity

The earlier strict 0.1-degree complete-support cell panel covered 75.5% to 100.0% of each governorate polygon. The 0.05-degree CHIRPS pixel-polygon overlap method increases this to 95.2% to 100.0%. The median absolute change in governorate median seasonal ratio is 0.006; 12/14 governorates change by less than 0.02. The largest change is Quneitra (0.061).

| Governorate | Strict 0.1-degree coverage | 0.05-degree pixel overlap coverage | Strict median ratio | Pixel-overlap median ratio | Ratio change |
|---|---:|---:|---:|---:|---:|
| Quneitra | 0.755 | 0.958 | 1.629 | 1.568 | -0.061 |
| Damascus | 1.000 | 1.000 | 0.699 | 0.672 | -0.026 |
| Tartous | 0.850 | 0.969 | 1.439 | 1.421 | -0.018 |
| Rural Damascus | 0.952 | 0.991 | 0.888 | 0.900 | +0.011 |
| Dar'a | 0.924 | 0.987 | 1.097 | 1.088 | -0.009 |
| Al-Hasakeh | 0.928 | 0.985 | 0.953 | 0.960 | +0.007 |
| As-Sweida | 0.933 | 0.988 | 1.547 | 1.553 | +0.006 |
| Homs | 0.979 | 0.996 | 0.788 | 0.793 | +0.005 |
| Aleppo | 0.949 | 0.992 | 0.832 | 0.836 | +0.004 |
| Hama | 1.000 | 1.000 | 0.971 | 0.967 | -0.004 |
| Idleb | 0.965 | 0.984 | 0.882 | 0.885 | +0.003 |
| Ar-Raqqa | 0.994 | 0.998 | 0.841 | 0.840 | -0.001 |
| Deir-ez-Zor | 0.978 | 0.995 | 0.798 | 0.798 | +0.000 |
| Lattakia | 0.824 | 0.952 | 1.473 | 1.473 | -0.000 |

## Macroregion seasonal patterns

| Macroregion | Median seasonal difference (mm) | Median seasonal ratio | Seasons CHIRPS > IMERG |
|---|---:|---:|---:|
| North/northeast interior | -29.4 | 0.878 | 7/24 |
| South/Damascus | 12.5 | 1.076 | 15/24 |
| West/coastal/upland belt | -12.4 | 0.969 | 9/24 |

## Interpretation limits

Governorate and macroregion statistics are area-weighted descriptive comparisons, not gauge validation. IMERG is represented at 0.1-degree support by repeating its value over the four aligned CHIRPS 0.05-degree subpixels; this is a support harmonisation convention, not a new fine-scale retrieval. The 14 ADM1 units are administrative polygons, and the three macroregions are analytical groupings rather than official physiographic regions. Both products have distinct retrieval and adjustment systems; neither is ground truth. No calibration factor, causal or product-accuracy claim is made.

## Reproducibility

- `src/analyze_chirps_imerg_full_period_governorate_area_weighted.py`
- `outputs/reports/chirps_imerg_full_period_governorate_pixel_overlap.csv`
- `outputs/reports/chirps_imerg_full_period_governorate_monthly_area_weighted.csv`
- `outputs/reports/chirps_imerg_full_period_governorate_seasonal_area_weighted.csv`
- `outputs/reports/chirps_imerg_full_period_governorate_summary.csv`
- `outputs/reports/chirps_imerg_full_period_governorate_support_sensitivity.csv`
- `outputs/reports/chirps_imerg_full_period_macroregion_seasonal_area_weighted.csv`
- `web/chirps-imerg-full-period-governorates.png`
- Source: local CHIRPS monthly rasters and the 168-file IMERG V07B manifest.


## Current local source availability (audit 2026-12-15)

The historical 168-month results and their inventory hashes are retained. A fresh filesystem audit on 2026-12-15 found only 15 of the 168 IMERG HDF5 files listed in the full-period manifest; 153 files (about 2.84 GiB) are absent. The canonical `data/processed/chirps_codab_monthly/` folder currently contains no monthly GeoTIFF inputs. Therefore the 168-month products below are preserved historical derived outputs, not a full-period rerun reproduced from the source files currently present. Do not rerun this pipeline against production outputs until all source months are restored in an isolated workspace and outputs are compared. The separate 15-month native-grid reproduction does not validate the full-period series. See `outputs/work/imerg_recovery_20261215/FULL_PERIOD_SOURCE_DEPENDENCY_AUDIT_AR.md`.
