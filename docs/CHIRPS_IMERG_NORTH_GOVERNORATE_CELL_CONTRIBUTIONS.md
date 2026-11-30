# Where do northern governorate IMERG diagnostic associations come from?

## Scope and question

This analysis localizes the cell-level contributions to the partial rank association between IMERG randomError and absolute CHIRPS-IMERG disagreement in four northern/northeastern governorates during two previously selected seven-month episodes (October 2002-April 2003 and October 2018-April 2019). It asks whether the positive association is spatially concentrated and whether the cells with the largest positive contributions occupy systematically different terrain settings.

The matched panel is on the native 0.1-degree IMERG grid (1,788 cells across Syria, 15 selected months). Governorate labels are transferred from the 0.05-degree CHIRPS grid by nearest-centre matching, as in prior work. Copernicus GLO-30 terrain attributes are attached from the nearest 0.05-degree CHIRPS grid centre; this is a nearest-cell terrain lookup, not aggregation or exact native-pixel sampling. GLO-30 is a DSM (vegetation/buildings may affect elevations), not bare-earth terrain.

## Cell contribution method

Within each governorate and episode, ranks of randomError and absolute disagreement are residualized against ranked log(1 + IMERG monthly precipitation) and month fixed effects. The partial rank correlation is the correlation of these residuals. Each cell's contribution is the sum across its seven months of the residual cross-product, divided by the full residual norm product. Contributions therefore sum to the recomputed partial correlation (up to numerical precision). Positive values increase the pooled residual association; negative values offset it. This is an algebraic decomposition of this particular partial correlation, not a causal influence measure.

Cells are ranked by contribution within each governorate/episode. The top positive decile is defined as the upper 10% of the contribution ranking, not as a threshold of observed rainfall or product error. Terrain and rainfall contrasts are descriptive medians; no independent validation, causal inference or naive p-values are used.

## Governorate and episode results

| Episode | Governorate | Cells | Partial rho | Top-decile cells | Top-decile sum contribution | Middle 80% sum | Bottom-decile sum |
|---|---|---:|---:|---:|---:|---:|---:|
| 2002-03 | Al-Hasakeh | 209 | 0.053 | 21 | 0.081 | 0.031 | -0.059 |
| 2002-03 | Aleppo | 191 | 0.147 | 20 | 0.084 | 0.125 | -0.061 |
| 2002-03 | Ar-Raqqa | 175 | 0.123 | 18 | 0.088 | 0.082 | -0.048 |
| 2002-03 | Deir-ez-Zor | 245 | 0.261 | 25 | 0.120 | 0.174 | -0.032 |
| 2018-19 | Al-Hasakeh | 209 | 0.038 | 21 | 0.080 | 0.013 | -0.055 |
| 2018-19 | Aleppo | 191 | 0.237 | 20 | 0.144 | 0.129 | -0.036 |
| 2018-19 | Ar-Raqqa | 175 | 0.101 | 18 | 0.087 | 0.085 | -0.071 |
| 2018-19 | Deir-ez-Zor | 245 | -0.036 | 25 | 0.045 | -0.010 | -0.072 |

## Highest-contribution cells

These are the five largest positive cell contributions in each governorate/episode. Coordinates identify native 0.1-degree IMERG cell centres. They are diagnostic decomposition terms, not validated error hotspots.

| Episode | Governorate | Longitude | Latitude | Contribution | Mean abs difference (mm) | Mean randomError (mm/hr) | Elevation (m) | Slope (deg) | TRI (m) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2018-19 | Ar-Raqqa | 39.050 | 35.950 | 0.01051 | 44.50 | 0.0260 | 255.6 | 0.59 | 2.12 |
| 2002-03 | Deir-ez-Zor | 39.950 | 36.250 | 0.00961 | 11.37 | 0.0103 | 533.8 | 0.49 | 1.56 |
| 2018-19 | Ar-Raqqa | 39.050 | 35.850 | 0.00950 | 43.90 | 0.0256 | 358.5 | 4.02 | 4.84 |
| 2018-19 | Aleppo | 38.050 | 35.950 | 0.00938 | 43.93 | 0.0259 | 365.1 | 0.58 | 0.99 |
| 2018-19 | Aleppo | 38.150 | 35.850 | 0.00916 | 39.56 | 0.0249 | 352.6 | 0.52 | 1.33 |
| 2018-19 | Aleppo | 38.150 | 35.950 | 0.00892 | 43.15 | 0.0256 | 299.5 | 0.00 | 0.00 |
| 2018-19 | Ar-Raqqa | 39.150 | 35.950 | 0.00880 | 45.49 | 0.0266 | 261.9 | 0.68 | 0.87 |
| 2018-19 | Aleppo | 36.650 | 36.450 | 0.00879 | 14.84 | 0.0209 | 467.4 | 10.36 | 13.84 |
| 2018-19 | Aleppo | 36.950 | 36.650 | 0.00874 | 16.35 | 0.0200 | 503.3 | 9.64 | 11.60 |
| 2018-19 | Al-Hasakeh | 40.950 | 37.050 | 0.00802 | 9.86 | 0.0199 | 432.7 | 0.22 | 0.48 |
| 2002-03 | Deir-ez-Zor | 39.950 | 36.150 | 0.00796 | 12.26 | 0.0094 | 380.4 | 0.63 | 1.44 |
| 2002-03 | Deir-ez-Zor | 40.050 | 36.150 | 0.00791 | 12.64 | 0.0099 | 382.7 | 1.51 | 2.08 |
| 2002-03 | Aleppo | 38.050 | 35.450 | 0.00734 | 25.56 | 0.0137 | 407.3 | 1.09 | 1.32 |
| 2018-19 | Al-Hasakeh | 40.850 | 37.050 | 0.00676 | 12.45 | 0.0200 | 452.1 | 2.01 | 2.82 |
| 2002-03 | Ar-Raqqa | 39.650 | 36.350 | 0.00671 | 9.39 | 0.0100 | 445.1 | 0.55 | 1.07 |
| 2002-03 | Al-Hasakeh | 40.850 | 35.950 | 0.00658 | 18.74 | 0.0133 | 250.8 | 0.63 | 0.81 |
| 2002-03 | Ar-Raqqa | 38.250 | 35.850 | 0.00655 | 20.92 | 0.0129 | 347.6 | 0.36 | 0.68 |
| 2002-03 | Aleppo | 38.050 | 35.550 | 0.00602 | 24.24 | 0.0131 | 401.1 | 0.30 | 0.85 |
| 2002-03 | Ar-Raqqa | 38.450 | 35.450 | 0.00598 | 16.14 | 0.0116 | 351.8 | 0.16 | 0.97 |
| 2018-19 | Ar-Raqqa | 39.250 | 35.950 | 0.00596 | 38.67 | 0.0259 | 253.3 | 0.16 | 0.31 |
| 2002-03 | Ar-Raqqa | 39.550 | 36.250 | 0.00580 | 8.18 | 0.0099 | 447.3 | 0.98 | 1.41 |
| 2002-03 | Al-Hasakeh | 40.750 | 35.950 | 0.00566 | 15.49 | 0.0133 | 280.1 | 1.46 | 1.80 |
| 2018-19 | Ar-Raqqa | 39.150 | 35.850 | 0.00556 | 39.84 | 0.0251 | 347.2 | 6.75 | 8.38 |
| 2002-03 | Al-Hasakeh | 40.950 | 35.850 | 0.00553 | 16.10 | 0.0131 | 260.8 | 0.72 | 1.93 |
| 2002-03 | Deir-ez-Zor | 40.050 | 36.050 | 0.00545 | 13.32 | 0.0099 | 339.9 | 0.53 | 0.80 |
| 2002-03 | Aleppo | 38.050 | 35.850 | 0.00541 | 21.60 | 0.0139 | 357.2 | 0.40 | 0.49 |
| 2002-03 | Al-Hasakeh | 40.750 | 35.850 | 0.00530 | 12.69 | 0.0129 | 284.2 | 0.57 | 0.71 |
| 2002-03 | Deir-ez-Zor | 41.050 | 34.650 | 0.00529 | 22.69 | 0.0153 | 205.3 | 0.56 | 1.00 |
| 2002-03 | Ar-Raqqa | 39.550 | 36.350 | 0.00525 | 8.64 | 0.0101 | 408.6 | 0.20 | 1.02 |
| 2018-19 | Al-Hasakeh | 41.150 | 37.050 | 0.00511 | 14.78 | 0.0203 | 442.0 | 0.67 | 0.80 |
| 2002-03 | Al-Hasakeh | 40.950 | 35.950 | 0.00488 | 18.19 | 0.0137 | 271.8 | 1.00 | 1.55 |
| 2002-03 | Aleppo | 37.250 | 36.550 | 0.00482 | 12.42 | 0.0129 | 447.1 | 0.72 | 1.21 |
| 2002-03 | Aleppo | 36.950 | 36.250 | 0.00470 | 11.62 | 0.0126 | 470.5 | 11.25 | 15.02 |
| 2018-19 | Al-Hasakeh | 40.850 | 35.950 | 0.00463 | 31.00 | 0.0250 | 250.8 | 0.63 | 0.81 |
| 2018-19 | Al-Hasakeh | 40.350 | 35.950 | 0.00444 | 35.53 | 0.0254 | 308.1 | 0.13 | 0.38 |
| 2018-19 | Deir-ez-Zor | 41.150 | 34.750 | 0.00319 | 36.51 | 0.0269 | 201.2 | 1.34 | 2.29 |
| 2018-19 | Deir-ez-Zor | 41.050 | 35.050 | 0.00277 | 27.31 | 0.0247 | 173.0 | 0.94 | 2.07 |
| 2018-19 | Deir-ez-Zor | 39.750 | 35.050 | 0.00258 | 20.05 | 0.0216 | 252.5 | 1.24 | 2.27 |
| 2018-19 | Deir-ez-Zor | 39.850 | 35.050 | 0.00236 | 22.06 | 0.0217 | 264.7 | 0.58 | 0.70 |
| 2018-19 | Deir-ez-Zor | 39.450 | 35.250 | 0.00210 | 16.35 | 0.0216 | 584.5 | 3.71 | 5.21 |

## Terrain and rainfall profile of top positive contributors

| Episode | Governorate | Group | Cells | Median abs difference (mm) | Median randomError (mm/hr) | Median elevation (m) | Median slope (deg) | Median TRI (m) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 2002-03 | Al-Hasakeh | top_positive_decile | 21 | 10.63 | 0.0133 | 285.5 | 1.00 | 1.80 |
| 2002-03 | Al-Hasakeh | middle_80pct | 168 | 8.03 | 0.0125 | 373.7 | 0.78 | 1.35 |
| 2002-03 | Al-Hasakeh | bottom_decile | 20 | 10.91 | 0.0131 | 343.0 | 0.79 | 1.23 |
| 2002-03 | Aleppo | top_positive_decile | 20 | 12.24 | 0.0129 | 398.3 | 1.06 | 1.50 |
| 2002-03 | Aleppo | middle_80pct | 152 | 12.02 | 0.0123 | 404.0 | 1.15 | 1.69 |
| 2002-03 | Aleppo | bottom_decile | 19 | 11.93 | 0.0127 | 467.8 | 1.50 | 1.99 |
| 2002-03 | Ar-Raqqa | top_positive_decile | 18 | 6.53 | 0.0105 | 391.5 | 0.61 | 1.51 |
| 2002-03 | Ar-Raqqa | middle_80pct | 140 | 8.48 | 0.0104 | 336.7 | 0.81 | 1.47 |
| 2002-03 | Ar-Raqqa | bottom_decile | 17 | 7.26 | 0.0109 | 350.7 | 1.09 | 1.59 |
| 2002-03 | Deir-ez-Zor | top_positive_decile | 25 | 15.38 | 0.0140 | 250.0 | 0.56 | 0.97 |
| 2002-03 | Deir-ez-Zor | middle_80pct | 196 | 10.77 | 0.0121 | 257.8 | 0.65 | 1.16 |
| 2002-03 | Deir-ez-Zor | bottom_decile | 24 | 7.99 | 0.0124 | 217.0 | 0.65 | 1.11 |
| 2018-19 | Al-Hasakeh | top_positive_decile | 21 | 18.44 | 0.0240 | 377.4 | 0.83 | 1.25 |
| 2018-19 | Al-Hasakeh | middle_80pct | 168 | 20.17 | 0.0216 | 369.2 | 0.78 | 1.36 |
| 2018-19 | Al-Hasakeh | bottom_decile | 20 | 15.95 | 0.0245 | 319.1 | 0.90 | 1.61 |
| 2018-19 | Aleppo | top_positive_decile | 20 | 12.63 | 0.0209 | 455.8 | 4.37 | 6.52 |
| 2018-19 | Aleppo | middle_80pct | 152 | 16.01 | 0.0205 | 396.6 | 1.06 | 1.60 |
| 2018-19 | Aleppo | bottom_decile | 19 | 17.11 | 0.0241 | 470.0 | 2.03 | 2.32 |
| 2018-19 | Ar-Raqqa | top_positive_decile | 18 | 32.26 | 0.0244 | 347.4 | 1.09 | 1.64 |
| 2018-19 | Ar-Raqqa | middle_80pct | 140 | 24.21 | 0.0223 | 337.6 | 0.81 | 1.50 |
| 2018-19 | Ar-Raqqa | bottom_decile | 17 | 17.21 | 0.0231 | 366.6 | 0.82 | 1.49 |
| 2018-19 | Deir-ez-Zor | top_positive_decile | 25 | 16.36 | 0.0240 | 247.6 | 0.70 | 1.27 |
| 2018-19 | Deir-ez-Zor | middle_80pct | 196 | 15.00 | 0.0235 | 254.6 | 0.65 | 1.13 |
| 2018-19 | Deir-ez-Zor | bottom_decile | 24 | 14.27 | 0.0224 | 300.1 | 0.51 | 0.94 |

## Rank association between cell contribution and terrain

Spearman rho; these are exploratory descriptive associations across cells within each governorate/episode, not independent observations and not significance tests.

| Episode | Governorate | Elevation | Slope | TRI | Roughness | TPI | Median absolute disagreement | Mean randomError |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2002-03 | Al-Hasakeh | 0.017 | -0.006 | -0.030 | -0.008 | -0.069 | 0.036 | -0.062 |
| 2002-03 | Aleppo | -0.054 | -0.047 | -0.033 | -0.028 | -0.043 | 0.078 | 0.231 |
| 2002-03 | Ar-Raqqa | 0.126 | -0.159 | -0.088 | -0.139 | 0.126 | -0.048 | -0.108 |
| 2002-03 | Deir-ez-Zor | 0.108 | -0.097 | -0.188 | -0.159 | -0.082 | 0.545 | 0.375 |
| 2018-19 | Al-Hasakeh | 0.113 | 0.090 | 0.001 | 0.038 | -0.089 | -0.088 | 0.127 |
| 2018-19 | Aleppo | -0.054 | -0.025 | -0.009 | -0.005 | -0.029 | -0.129 | 0.105 |
| 2018-19 | Ar-Raqqa | 0.094 | -0.086 | -0.048 | -0.072 | -0.020 | 0.281 | 0.159 |
| 2018-19 | Deir-ez-Zor | -0.116 | 0.079 | 0.107 | 0.125 | 0.013 | 0.216 | 0.203 |

## Interpretation limits

The contribution decomposition identifies which cells mathematically contribute to the selected partial correlation, but it does not establish why those cells behave that way. A high contribution can arise from residualized covariance rather than simply high rainfall, high randomError or high absolute difference. Terrain joins are nearest-grid lookups and Copernicus GLO-30 is a DSM. Governorate boundaries are nearest-centre assignments. The selected episodes are not climatologically representative, and the 0.1-degree cells are spatially dependent. IMERG randomError is an internal product estimate, not observed error; CHIRPS is not ground truth. No causal or accuracy claim follows.

## Reproducibility

- `src/analyze_chirps_imerg_north_governorate_cell_contributions.py`
- `outputs/reports/chirps_imerg_north_governorate_cell_contributions.csv`
- `outputs/reports/chirps_imerg_north_governorate_cell_contribution_summary.csv`
- `outputs/reports/chirps_imerg_north_governorate_top_contributing_cells.csv`
- `web/chirps-imerg-north-governorate-cell-contributions.png`
- `web/chirps-imerg-north-governorate-terrain-influence.png`
