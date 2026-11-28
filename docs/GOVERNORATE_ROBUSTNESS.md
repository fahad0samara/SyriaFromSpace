# Governorate trend robustness checks

## Purpose

This supplementary analysis checks whether the direction of each 24-winter linear trend is sensitive to the choice of slope estimator, omission of one season, and division into early and late halves. It does not replace the original descriptive OLS summaries.

## Methods

- Theil-Sen slope: median of all pairwise slopes, in units per decade.
- Kendall tau-a: rank-based monotonic association with time; ties contribute zero. No p-values are calculated.
- Leave-one-season-out agreement: fraction of 24 OLS fits, each omitting one winter, that retain the sign of the full-period OLS slope.
- Split-period slopes: separate OLS slopes for the first and last 12 winters.
- Lag-1 autocorrelation: correlation between adjacent seasonal values; shown as a diagnostic, not used to adjust inference.
- No statistical significance, causal effect, or forecast is claimed. With 24 observations, serial dependence and structural changes can materially affect trend interpretation.

## Results

| Governorate | Variable | OLS/decade | Theil-Sen/decade | Kendall tau-a | LOO direction agreement | First 12 slope | Last 12 slope | Lag-1 r |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Al-Hasakeh | NDVI | 0.0067 | -0.0055 | -0.065 | 96% | -0.0370 | -0.0138 | 0.073 |
| Al-Hasakeh | CHIRPS rainfall | -14.3608 | -29.3743 | -0.138 | 96% | -62.6129 | -101.1743 | 0.072 |
| Aleppo | NDVI | 0.0037 | -0.0073 | -0.058 | 92% | 0.0115 | -0.0008 | -0.123 |
| Aleppo | CHIRPS rainfall | -58.1465 | -60.0964 | -0.370 | 100% | -62.8631 | -69.0174 | 0.168 |
| Ar-Raqqa | NDVI | 0.0189 | 0.0109 | 0.109 | 100% | -0.0133 | 0.0353 | 0.163 |
| Ar-Raqqa | CHIRPS rainfall | -28.5256 | -36.7244 | -0.268 | 100% | -68.3166 | -23.1179 | 0.181 |
| As-Sweida | NDVI | 0.0094 | 0.0075 | 0.217 | 100% | 0.0025 | 0.0055 | -0.130 |
| As-Sweida | CHIRPS rainfall | -18.0116 | -11.0883 | -0.174 | 100% | -33.6815 | -37.2183 | 0.206 |
| Damascus | NDVI | 0.0059 | 0.0020 | 0.051 | 100% | -0.0001 | 0.0105 | -0.076 |
| Damascus | CHIRPS rainfall | -15.8431 | -22.1588 | -0.217 | 100% | -1.1004 | 17.5445 | 0.058 |
| Dar'a | NDVI | 0.0153 | 0.0062 | 0.130 | 100% | 0.0355 | 0.0284 | -0.302 |
| Dar'a | CHIRPS rainfall | -20.7313 | -28.4804 | -0.232 | 100% | -33.4693 | -10.5724 | 0.115 |
| Deir-ez-Zor | NDVI | 0.0009 | -0.0018 | -0.065 | 75% | -0.0358 | 0.0168 | 0.175 |
| Deir-ez-Zor | CHIRPS rainfall | -4.5058 | -10.2367 | -0.051 | 92% | -54.7479 | -48.5166 | 0.077 |
| Hama | NDVI | 0.0232 | 0.0133 | 0.109 | 100% | 0.0160 | 0.0073 | -0.038 |
| Hama | CHIRPS rainfall | -40.7791 | -39.5190 | -0.225 | 100% | -36.0396 | 25.2112 | 0.205 |
| Homs | NDVI | 0.0114 | 0.0072 | 0.196 | 100% | -0.0114 | 0.0130 | 0.149 |
| Homs | CHIRPS rainfall | -11.7392 | -21.3676 | -0.174 | 100% | -30.2655 | -9.8859 | 0.076 |
| Idleb | NDVI | 0.0075 | 0.0039 | 0.043 | 100% | 0.0397 | 0.0133 | -0.249 |
| Idleb | CHIRPS rainfall | -50.6956 | -56.4003 | -0.225 | 100% | -5.7431 | -38.0881 | -0.041 |
| Lattakia | NDVI | 0.0237 | 0.0230 | 0.399 | 100% | 0.0346 | 0.0321 | 0.337 |
| Lattakia | CHIRPS rainfall | -25.2460 | -13.0883 | -0.029 | 92% | -34.7408 | 94.2497 | -0.021 |
| Quneitra | NDVI | 0.0083 | -0.0005 | -0.014 | 92% | 0.0185 | 0.0376 | -0.291 |
| Quneitra | CHIRPS rainfall | -31.7108 | -44.8983 | -0.174 | 100% | -62.0600 | 33.4700 | 0.160 |
| Rural Damascus | NDVI | 0.0053 | 0.0051 | 0.152 | 100% | -0.0009 | 0.0061 | 0.205 |
| Rural Damascus | CHIRPS rainfall | -12.9868 | -18.7189 | -0.246 | 100% | -21.5233 | -6.5228 | 0.112 |
| Tartous | NDVI | 0.0345 | 0.0312 | 0.514 | 100% | 0.0497 | 0.0403 | 0.364 |
| Tartous | CHIRPS rainfall | -53.4332 | -48.0753 | -0.138 | 96% | -164.8839 | 189.9972 | 0.100 |

## Interpretation limits

Agreement across estimators and leave-one-out fits supports directional robustness within this particular 24-season record; it does not establish a statistically significant long-term climate trend. Different signs between the two 12-season halves indicate temporal instability and should discourage a single-trend narrative. Autocorrelation values are diagnostics only; no effective-sample-size or modified Mann-Kendall correction is applied.

Reproduce with `python src/analyze_governorate_robustness.py`. Data source and zonal methods are documented in [GOVERNORATE_ANALYSIS.md](GOVERNORATE_ANALYSIS.md).
