# Exact ADM1 polygon sensitivity of northern governorate diagnostics

## Question and data

The previous governorate analysis assigned native 0.1-degree IMERG cell centres to the nearest 0.05-degree CHIRPS cell centre carrying an ADM1 label. This sensitivity analysis replaces that transfer with a direct point-in-polygon assignment using the project-held HDX/OCHA Syria COD-AB ADM1 GeoJSON (14 polygons, EPSG:4326). The analysis unit remains the native IMERG cell centre; it is not an area-weighted polygon intersection of the full 0.1-degree cell footprint.

The same two selected seven-month episodes, precipitation-intensity adjustment, month fixed effects, and spatial block widths are retained. The same 400 block resamples per governorate/episode/metric/width are used. The episodes are selected and not climatologically representative.

## Assignment audit

| Measure | Count |
|---|---:|
| Native IMERG cell centres | 1788 |
| Centres assigned by exact polygon | 1788 |
| Unassigned centres | 0 |
| Changed labels vs nearest-centre method | 59 |
| Changed-label share | 3.30% |
| Northern macroregion labels changed | 27 |


## Governorate-specific estimate comparison

| Episode | Governorate | Cells exact | Nearest-centre rho | Exact-polygon rho | Difference |
|---|---|---:|---:|---:|---:|
| 2002-03 | Al-Hasakeh | 217 | 0.053 | 0.057 | +0.004 |
| 2002-03 | Aleppo | 190 | 0.147 | 0.155 | +0.007 |
| 2002-03 | Ar-Raqqa | 177 | 0.123 | 0.135 | +0.013 |
| 2002-03 | Deir-ez-Zor | 244 | 0.261 | 0.266 | +0.005 |
| 2018-19 | Al-Hasakeh | 217 | 0.038 | 0.034 | -0.005 |
| 2018-19 | Aleppo | 190 | 0.237 | 0.238 | +0.001 |
| 2018-19 | Ar-Raqqa | 177 | 0.101 | 0.102 | +0.000 |
| 2018-19 | Deir-ez-Zor | 244 | -0.036 | -0.023 | +0.013 |


## Exact-polygon spatial-block resampling intervals

| Episode | Governorate | Block width | Point rho | 95% resampling range | Blocks |
|---|---|---:|---:|---:|---:|
| 2002-03 | Al-Hasakeh | 0.25 | 0.057 | -0.014 to 0.133 | 47 |
| 2002-03 | Al-Hasakeh | 0.50 | 0.057 | -0.006 to 0.125 | 17 |
| 2002-03 | Al-Hasakeh | 1.00 | 0.057 | -0.004 to 0.119 | 9 |
| 2002-03 | Aleppo | 0.25 | 0.155 | 0.029 to 0.255 | 43 |
| 2002-03 | Aleppo | 0.50 | 0.155 | -0.009 to 0.314 | 16 |
| 2002-03 | Aleppo | 1.00 | 0.155 | -0.092 to 0.282 | 6 |
| 2002-03 | Ar-Raqqa | 0.25 | 0.135 | 0.016 to 0.228 | 39 |
| 2002-03 | Ar-Raqqa | 0.50 | 0.135 | -0.057 to 0.252 | 14 |
| 2002-03 | Ar-Raqqa | 1.00 | 0.135 | -0.124 to 0.151 | 4 |
| 2002-03 | Deir-ez-Zor | 0.25 | 0.266 | 0.130 to 0.361 | 49 |
| 2002-03 | Deir-ez-Zor | 0.50 | 0.266 | 0.016 to 0.432 | 17 |
| 2002-03 | Deir-ez-Zor | 1.00 | 0.266 | -0.207 to 0.461 | 8 |
| 2018-19 | Al-Hasakeh | 0.25 | 0.034 | -0.041 to 0.114 | 47 |
| 2018-19 | Al-Hasakeh | 0.50 | 0.034 | -0.035 to 0.148 | 17 |
| 2018-19 | Al-Hasakeh | 1.00 | 0.034 | -0.029 to 0.193 | 9 |
| 2018-19 | Aleppo | 0.25 | 0.238 | 0.129 to 0.326 | 43 |
| 2018-19 | Aleppo | 0.50 | 0.238 | 0.088 to 0.371 | 16 |
| 2018-19 | Aleppo | 1.00 | 0.238 | 0.069 to 0.444 | 6 |
| 2018-19 | Ar-Raqqa | 0.25 | 0.102 | -0.016 to 0.209 | 39 |
| 2018-19 | Ar-Raqqa | 0.50 | 0.102 | -0.060 to 0.200 | 14 |
| 2018-19 | Ar-Raqqa | 1.00 | 0.102 | -0.009 to 0.235 | 4 |
| 2018-19 | Deir-ez-Zor | 0.25 | -0.023 | -0.075 to 0.059 | 49 |
| 2018-19 | Deir-ez-Zor | 0.50 | -0.023 | -0.105 to 0.088 | 17 |
| 2018-19 | Deir-ez-Zor | 1.00 | -0.023 | -0.065 to 0.054 | 8 |


## Exact-polygon pairwise contrast: Aleppo minus Deir-ez-Zor, 2018-19

| Block width | Point difference | 95% resampling range |
|---:|---:|---:|
| 0.25 | +0.261 | 0.129 to 0.367 |
| 0.50 | +0.261 | 0.076 to 0.419 |
| 1.00 | +0.261 | 0.068 to 0.468 |


## Interpretation

Only 59 of 1,788 native-grid cell centres (3.30%) change governorate labels when replacing nearest-centre transfer with exact ADM1 point-in-polygon assignment; all 1,788 receive one polygon assignment. Within the four northern governorates, sample counts change modestly. The point estimates and spatial-block patterns are similar under the exact assignment, including the positive Aleppo-minus-Deir-ez-Zor contrast in 2018-19. This supports robustness to the particular label-transfer method, but it does not remove other uncertainties.

The test uses cell centres, not full cell-polygon intersection; a boundary-adjacent cell may straddle two governorates. At 1-degree block width, small block counts remain a limitation. The selected 15 months are not a representative sample of all wet seasons.

IMERG randomError is an internal product estimate, not observed error; CHIRPS is not ground truth. No product accuracy, validation, causal or calibration claim follows.

## Reproducibility

- `src/analyze_chirps_imerg_north_governorate_exact_polygon_sensitivity.py`
- `outputs/reports/chirps_imerg_north_governorate_exact_polygon_vs_nearest.csv`
- `outputs/reports/chirps_imerg_north_governorate_exact_polygon_intervals.csv`
- `outputs/reports/chirps_imerg_north_governorate_exact_polygon_pairwise_contrasts.csv`
- `outputs/reports/chirps_imerg_native_cell_governorate_exact_vs_nearest.csv`
- `web/chirps-imerg-north-governorate-exact-polygon-sensitivity.png`
