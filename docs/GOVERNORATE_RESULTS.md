# Syria Green Watch - Governorate results

## Scope and completeness

- Seasons: 24 (2001-2002 through 2024-2025).
- Governorates: 14 COD-AB ADM1 units.
- Seasonal records: 336; missing NDVI means: 0; missing CHIRPS means: 0.
- MODIS valid-pixel share range: 97.5% to 100.0% of pixel centres inside governorate masks.
- CHIRPS 7/7 valid-cell share range: 100.0% to 100.0% of grid-cell centres inside governorate masks.
- These shares are raster-cell completeness measures, not percentages of geographic land area.

## Latest winter (2024-2025)

| Rank by NDVI | Governorate | Mean NDVI | CHIRPS Oct-Apr (mm) | MODIS valid pixels (%) | CHIRPS 7/7 cells (%) |
|---:|---|---:|---:|---:|---:|
| 1 | Lattakia | 0.557 | 845.2 | 100.0 | 100.0 |
| 2 | Tartous | 0.544 | 866.8 | 99.9 | 100.0 |
| 3 | Quneitra | 0.400 | 463.7 | 99.9 | 100.0 |
| 4 | Idleb | 0.281 | 273.6 | 99.9 | 100.0 |
| 5 | Hama | 0.225 | 254.0 | 100.0 | 100.0 |
| 6 | Dar'a | 0.202 | 150.3 | 100.0 | 100.0 |
| 7 | Aleppo | 0.183 | 150.5 | 97.5 | 100.0 |
| 8 | Damascus | 0.161 | 116.5 | 100.0 | 100.0 |
| 9 | Ar-Raqqa | 0.153 | 108.4 | 97.5 | 100.0 |
| 10 | Al-Hasakeh | 0.141 | 150.6 | 99.9 | 100.0 |
| 11 | As-Sweida | 0.139 | 115.2 | 100.0 | 100.0 |
| 12 | Homs | 0.133 | 92.6 | 100.0 | 100.0 |
| 13 | Deir-ez-Zor | 0.122 | 63.4 | 100.0 | 100.0 |
| 14 | Rural Damascus | 0.121 | 91.5 | 99.7 | 100.0 |

## Long-term descriptive trends and associations

| Governorate | NDVI trend (per decade) | CHIRPS trend (mm/decade) | Pearson r | Spearman rho |
|---|---:|---:|---:|---:|
| Deir-ez-Zor | 0.0009 | -4.5 | 0.641 | 0.357 |
| Aleppo | 0.0037 | -58.1 | 0.727 | 0.647 |
| Rural Damascus | 0.0053 | -13.0 | 0.117 | 0.096 |
| Damascus | 0.0059 | -15.8 | 0.379 | 0.351 |
| Al-Hasakeh | 0.0067 | -14.4 | 0.813 | 0.644 |
| Idleb | 0.0075 | -50.7 | 0.668 | 0.526 |
| Quneitra | 0.0083 | -31.7 | 0.380 | 0.397 |
| As-Sweida | 0.0094 | -18.0 | 0.384 | 0.440 |
| Homs | 0.0114 | -11.7 | 0.401 | 0.262 |
| Dar'a | 0.0153 | -20.7 | 0.376 | 0.356 |
| Ar-Raqqa | 0.0189 | -28.5 | 0.603 | 0.458 |
| Hama | 0.0232 | -40.8 | 0.470 | 0.343 |
| Lattakia | 0.0237 | -25.2 | 0.378 | 0.372 |
| Tartous | 0.0345 | -53.4 | 0.174 | 0.277 |

## Boundary provenance and QA

- Source: HDX / OCHA Syria / UNCS COD-AB v02; valid on 2020-12-17; licence CC BY 3.0 IGO.
- Topology: PASS: ADM1 partitions ADM0; ADM2 partitions ADM1; ADM3 partitions ADM2; 14 ADM1, 62 ADM2, and 272 ADM3 features checked.
- COD-AB ADM0 area: 188138.4 km2; Natural Earth AOI symmetric difference: 4202.0 km2.
- The COD-AB governorate results are a separate analysis track and must not be directly compared with the original Natural Earth-based national summaries without harmonizing the area of interest.

## Interpretation limits

- NDVI is a spectral vegetation indicator, not crop yield, biomass, or a direct measure of ecosystem health.
- Governorate means conceal within-governorate spatial variation. NDVI responds to crop calendars, irrigation, soil background, terrain, land cover, and other influences.
- CHIRPS is a blended gridded rainfall product; it is not a substitute for local gauge observations.
- Governorate-level Pearson/Spearman correlations and OLS trends are descriptive and ecological. They do not establish rainfall causality; no significance or temporal-autocorrelation correction is claimed.

Methods and reproducibility: [GOVERNORATE_ANALYSIS.md](GOVERNORATE_ANALYSIS.md). Interactive explorer: [Syria From Space Pages](https://fahad0samara.github.io/SyriaFromSpace/governorates.html).
