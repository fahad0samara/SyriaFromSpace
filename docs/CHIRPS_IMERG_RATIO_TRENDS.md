# Trends in the seasonal CHIRPS/IMERG ratio

## Method

Theil-Sen slopes and Kendall tau are calculated across 24 seasonal governorate ratios. Macroregion ratios are formed by aggregating seasonal CHIRPS and IMERG totals within the macroregion before taking the ratio. This is exploratory trend description; season-to-season serial dependence and spatial dependence mean the p-values are not treated as formal independent-observation inference, and no multiplicity correction or validation claim is made.

## Governorate trend estimates

| Governorate | Sen slope per decade | Kendall tau | Median first 8 | Median last 8 | Change |
|---|---:|---:|---:|---:|---:|
| Aleppo | -0.026 | -0.087 | 0.836 | 0.801 | -0.035 |
| Ar-Raqqa | -0.016 | -0.022 | 0.802 | 0.914 | +0.112 |
| Deir-ez-Zor | +0.016 | +0.036 | 0.798 | 0.793 | -0.005 |
| Idleb | +0.035 | +0.188 | 0.858 | 0.893 | +0.035 |
| Lattakia | +0.098 | +0.246 | 1.407 | 1.537 | +0.129 |
| Hama | +0.110 | +0.333 | 0.885 | 1.086 | +0.200 |
| Homs | +0.121 | +0.268 | 0.747 | 0.908 | +0.161 |
| Damascus | +0.123 | +0.268 | 0.656 | 0.914 | +0.258 |
| Dar'a | +0.132 | +0.268 | 1.073 | 1.219 | +0.146 |
| Al-Hasakeh | +0.134 | +0.304 | 0.907 | 1.202 | +0.295 |
| Tartous | +0.145 | +0.290 | 1.287 | 1.588 | +0.301 |
| Rural Damascus | +0.159 | +0.268 | 0.861 | 1.166 | +0.305 |
| Quneitra | +0.173 | +0.384 | 1.457 | 1.672 | +0.215 |
| As-Sweida | +0.197 | +0.196 | 1.698 | 1.830 | +0.132 |

## Macroregion trend estimates

| Macroregion | Sen slope per decade | Median ratio | Early 8 | Recent 8 |
|---|---:|---:|---:|---:|
| West/coastal/upland | +0.121 | 1.295 | 1.088 | 1.463 |
| North/northeast | +0.050 | 0.878 | 0.766 | 1.140 |
| South/Damascus | +0.160 | 1.186 | 0.997 | 1.382 |

## Figures

![Governorate ratio trend slopes](../web/chirps-imerg-governorate-ratio-trends.png)

![Macroregion time series](../web/chirps-imerg-macroregion-ratio-timeseries.png)

## Cautions

- Trend in product ratio does not imply a trend in physical rainfall or instrument accuracy.
- No gauge validation is available; CHIRPS and IMERG are both estimates.
- Serial and spatial dependence, seasonality and changing algorithm characteristics complicate inference. Treat slopes as descriptive.
- Ratio trends can reflect changes in numerator, denominator, or both.