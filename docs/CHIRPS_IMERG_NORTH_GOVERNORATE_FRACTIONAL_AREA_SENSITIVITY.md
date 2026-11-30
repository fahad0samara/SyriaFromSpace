# Fractional native-cell area sensitivity of northern governorate diagnostics

## Question and spatial support

Exact point-in-polygon assignment classifies a native IMERG cell by its centre, but a 0.1-degree cell can straddle an ADM1 boundary. This sensitivity analysis constructs the full nominal 0.1-degree cell footprint (centre +/- 0.05 degrees in longitude and latitude), projects the cell and HDX/OCHA ADM1 polygons to equal-area EPSG:6933, and calculates each cell?s fractional intersection area with each governorate. A boundary cell may contribute fractionally to more than one governorate. This is a spatial allocation sensitivity test, not a claim that the retrieval has sharp administrative boundaries.

The weighted partial rank association uses area fractions as observation weights. Weighted midranks give tied values the midpoint of their cumulative weight. Weighted least squares residualizes randomError and absolute disagreement against ranked log(1 + IMERG monthly precipitation) and month fixed effects; the weighted correlation of residuals is reported. The same two selected seven-month episodes are retained. Two hundred spatial-block resamples are used per governorate/episode/block width (0.25, 0.5 and 1 degree); ranges are exploratory sensitivity summaries, not formal confidence intervals.

## Cell-footprint allocation audit

| Measure | Value |
|---|---:|
| Native cells with at least one ADM1 intersection | 1788 |
| Fully covered by Syrian ADM1 polygons (fraction sum >= 0.999999) | 1715 |
| Partly clipped by national boundary | 73 |
| Minimum total ADM1 fraction for a native cell | 0.773 |
| Median total ADM1 fraction | 1.000 |

## Cell-footprint allocation summary

| Governorate | Intersecting native cells | Sum of cell fractions | Median cell fraction | Minimum fraction | Maximum fraction |
|---|---:|---:|---:|---:|---:|
| Al-Hasakeh | 233 | 216.16 | 1.000 | 0.005 | 1.000 |
| Aleppo | 220 | 189.23 | 1.000 | 0.000 | 1.000 |
| Ar-Raqqa | 208 | 175.18 | 1.000 | 0.000 | 1.000 |
| Deir-ez-Zor | 275 | 243.28 | 1.000 | 0.001 | 1.000 |


## Centre assignment versus fractional-area estimates

| Episode | Governorate | Centre cells | Fractional intersecting cells | Centre rho | Fractional weighted rho | Difference |
|---|---|---:|---:|---:|---:|---:|
| 2002-03 | Al-Hasakeh | 217 | 233 | 0.057 | 0.052 | -0.004 |
| 2002-03 | Aleppo | 190 | 220 | 0.155 | 0.152 | -0.003 |
| 2002-03 | Ar-Raqqa | 177 | 208 | 0.135 | 0.137 | +0.001 |
| 2002-03 | Deir-ez-Zor | 244 | 275 | 0.266 | 0.267 | +0.001 |
| 2018-19 | Al-Hasakeh | 217 | 233 | 0.034 | 0.030 | -0.004 |
| 2018-19 | Aleppo | 190 | 220 | 0.238 | 0.237 | -0.001 |
| 2018-19 | Ar-Raqqa | 177 | 208 | 0.102 | 0.109 | +0.007 |
| 2018-19 | Deir-ez-Zor | 244 | 275 | -0.023 | -0.021 | +0.001 |


## Fractional-area spatial-block resampling

| Episode | Governorate | Block width | Weighted rho | 95% resampling range | Blocks |
|---|---|---:|---:|---:|---:|
| 2002-03 | Al-Hasakeh | 0.25 | 0.052 | -0.016 to 0.118 | 49 |
| 2002-03 | Al-Hasakeh | 0.50 | 0.052 | -0.002 to 0.120 | 18 |
| 2002-03 | Al-Hasakeh | 1.00 | 0.052 | 0.005 to 0.114 | 9 |
| 2002-03 | Aleppo | 0.25 | 0.152 | 0.046 to 0.237 | 49 |
| 2002-03 | Aleppo | 0.50 | 0.152 | 0.007 to 0.304 | 17 |
| 2002-03 | Aleppo | 1.00 | 0.152 | -0.151 to 0.278 | 6 |
| 2002-03 | Ar-Raqqa | 0.25 | 0.137 | 0.019 to 0.221 | 42 |
| 2002-03 | Ar-Raqqa | 0.50 | 0.137 | -0.040 to 0.239 | 14 |
| 2002-03 | Ar-Raqqa | 1.00 | 0.137 | -0.122 to 0.150 | 4 |
| 2002-03 | Deir-ez-Zor | 0.25 | 0.267 | 0.116 to 0.375 | 56 |
| 2002-03 | Deir-ez-Zor | 0.50 | 0.267 | 0.056 to 0.425 | 19 |
| 2002-03 | Deir-ez-Zor | 1.00 | 0.267 | -0.198 to 0.460 | 8 |
| 2018-19 | Al-Hasakeh | 0.25 | 0.030 | -0.036 to 0.103 | 49 |
| 2018-19 | Al-Hasakeh | 0.50 | 0.030 | -0.041 to 0.149 | 18 |
| 2018-19 | Al-Hasakeh | 1.00 | 0.030 | -0.034 to 0.196 | 9 |
| 2018-19 | Aleppo | 0.25 | 0.237 | 0.126 to 0.309 | 49 |
| 2018-19 | Aleppo | 0.50 | 0.237 | 0.105 to 0.353 | 17 |
| 2018-19 | Aleppo | 1.00 | 0.237 | 0.071 to 0.441 | 6 |
| 2018-19 | Ar-Raqqa | 0.25 | 0.109 | -0.006 to 0.228 | 42 |
| 2018-19 | Ar-Raqqa | 0.50 | 0.109 | -0.057 to 0.200 | 14 |
| 2018-19 | Ar-Raqqa | 1.00 | 0.109 | -0.000 to 0.232 | 4 |
| 2018-19 | Deir-ez-Zor | 0.25 | -0.021 | -0.070 to 0.058 | 56 |
| 2018-19 | Deir-ez-Zor | 0.50 | -0.021 | -0.090 to 0.080 | 19 |
| 2018-19 | Deir-ez-Zor | 1.00 | -0.021 | -0.060 to 0.060 | 8 |


## Pairwise contrasts under fractional-area weighting

A minus B; 95% ranges from independent governorate-specific block resamples.

| Episode | Block width | A | B | Point difference | 95% resampling range |
|---|---:|---|---|---:|---:|
| 2002-03 | 0.25 | Al-Hasakeh | Aleppo | -0.099 | -0.219 to 0.023 |
| 2002-03 | 0.25 | Al-Hasakeh | Ar-Raqqa | -0.084 | -0.191 to 0.052 |
| 2002-03 | 0.25 | Al-Hasakeh | Deir-ez-Zor | -0.214 | -0.362 to -0.062 |
| 2002-03 | 0.25 | Aleppo | Ar-Raqqa | +0.015 | -0.135 to 0.165 |
| 2002-03 | 0.25 | Aleppo | Deir-ez-Zor | -0.115 | -0.269 to 0.073 |
| 2002-03 | 0.25 | Ar-Raqqa | Deir-ez-Zor | -0.130 | -0.294 to 0.039 |
| 2002-03 | 0.50 | Al-Hasakeh | Aleppo | -0.099 | -0.250 to 0.060 |
| 2002-03 | 0.50 | Al-Hasakeh | Ar-Raqqa | -0.084 | -0.199 to 0.127 |
| 2002-03 | 0.50 | Al-Hasakeh | Deir-ez-Zor | -0.214 | -0.363 to 0.047 |
| 2002-03 | 0.50 | Aleppo | Ar-Raqqa | +0.015 | -0.136 to 0.261 |
| 2002-03 | 0.50 | Aleppo | Deir-ez-Zor | -0.115 | -0.310 to 0.190 |
| 2002-03 | 0.50 | Ar-Raqqa | Deir-ez-Zor | -0.130 | -0.367 to 0.081 |
| 2002-03 | 1.00 | Al-Hasakeh | Aleppo | -0.099 | -0.227 to 0.185 |
| 2002-03 | 1.00 | Al-Hasakeh | Ar-Raqqa | -0.084 | -0.126 to 0.192 |
| 2002-03 | 1.00 | Al-Hasakeh | Deir-ez-Zor | -0.214 | -0.420 to 0.270 |
| 2002-03 | 1.00 | Aleppo | Ar-Raqqa | +0.015 | -0.243 to 0.278 |
| 2002-03 | 1.00 | Aleppo | Deir-ez-Zor | -0.115 | -0.472 to 0.378 |
| 2002-03 | 1.00 | Ar-Raqqa | Deir-ez-Zor | -0.130 | -0.507 to 0.335 |
| 2018-19 | 0.25 | Al-Hasakeh | Aleppo | -0.207 | -0.301 to -0.066 |
| 2018-19 | 0.25 | Al-Hasakeh | Ar-Raqqa | -0.079 | -0.213 to 0.069 |
| 2018-19 | 0.25 | Al-Hasakeh | Deir-ez-Zor | +0.051 | -0.058 to 0.138 |
| 2018-19 | 0.25 | Aleppo | Ar-Raqqa | +0.129 | -0.044 to 0.281 |
| 2018-19 | 0.25 | Aleppo | Deir-ez-Zor | +0.259 | 0.132 to 0.351 |
| 2018-19 | 0.25 | Ar-Raqqa | Deir-ez-Zor | +0.130 | -0.003 to 0.261 |
| 2018-19 | 0.50 | Al-Hasakeh | Aleppo | -0.207 | -0.313 to -0.019 |
| 2018-19 | 0.50 | Al-Hasakeh | Ar-Raqqa | -0.079 | -0.186 to 0.114 |
| 2018-19 | 0.50 | Al-Hasakeh | Deir-ez-Zor | +0.051 | -0.077 to 0.186 |
| 2018-19 | 0.50 | Aleppo | Ar-Raqqa | +0.129 | -0.021 to 0.314 |
| 2018-19 | 0.50 | Aleppo | Deir-ez-Zor | +0.259 | 0.099 to 0.403 |
| 2018-19 | 0.50 | Ar-Raqqa | Deir-ez-Zor | +0.130 | -0.077 to 0.246 |
| 2018-19 | 1.00 | Al-Hasakeh | Aleppo | -0.207 | -0.410 to 0.054 |
| 2018-19 | 1.00 | Al-Hasakeh | Ar-Raqqa | -0.079 | -0.212 to 0.137 |
| 2018-19 | 1.00 | Al-Hasakeh | Deir-ez-Zor | +0.051 | -0.043 to 0.209 |
| 2018-19 | 1.00 | Aleppo | Ar-Raqqa | +0.129 | -0.083 to 0.349 |
| 2018-19 | 1.00 | Aleppo | Deir-ez-Zor | +0.259 | 0.059 to 0.457 |
| 2018-19 | 1.00 | Ar-Raqqa | Deir-ez-Zor | +0.130 | -0.009 to 0.254 |


## Limitations

The 0.1-degree footprints are nominal square geographic cells, not a reconstruction of the satellite retrieval?s exact effective footprint. EPSG:6933 overlay allocates geometric area, not population, rainfall or observation confidence. The 15 selected months are not climatologically representative; spatial blocks can be sparse at 1 degree. IMERG randomError is an internal estimate, not observed error, and CHIRPS is not ground truth. These results are descriptive allocation sensitivity, not product validation, causal evidence or calibration.

## Reproducibility

- `src/analyze_chirps_imerg_north_governorate_fractional_cell_overlap.py`
- `outputs/reports/chirps_imerg_native_cell_adm1_area_fractions.csv`
- `outputs/reports/chirps_imerg_north_governorate_fractional_area_point_estimates.csv`
- `outputs/reports/chirps_imerg_north_governorate_fractional_area_intervals.csv`
- `outputs/reports/chirps_imerg_north_governorate_fractional_vs_centre.csv`
- `outputs/reports/chirps_imerg_north_governorate_fractional_area_pairwise.csv`
- `web/chirps-imerg-north-governorate-fractional-area-sensitivity.png`
