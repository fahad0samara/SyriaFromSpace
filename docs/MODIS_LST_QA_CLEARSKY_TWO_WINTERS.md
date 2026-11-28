# MODIS LST QA and Clear-Sky Diagnostic — Two Winters, All 14 Governorates

**Status:** Exploratory local diagnostic; not published, not committed, and not added to the public atlas.
**Product:** MODIS/Terra MOD11A2.061, 8-day, 1 km. **Seasons:** 2002–03 and 2017–18.
**Geography:** All 14 HDX/OCHA COD-AB v02 ADM1 governorates.

## Coverage and integrity
- Each winter contains 27 composite dates × 14 governorates = 378 daily governorate records; 756 records total.
- Each summary contains exactly the 14 COD-AB governorates.
- For every governorate and day/night period, each of the four decoded QA fields sums to the valid-LST observation count.
- Strict and review counts do not exceed valid LST counts.
- Polygon geometry defines the spatial denominator independently of raster nodata.
- LST is valid at raw value >=7500 (scale factor 0.02 K); QC bytes are read unmasked.
- Clear-sky byte zero is treated as fill; set bits in nonzero bytes count clear-sky daily inputs with valid LST retrievals.

## Screening definitions
1. Strict QA: mandatory QA=00; data quality=00; emissivity error flag <=01 (<=0.02); LST error flag <=01 (<=2 K).
2. Detailed-QA review (sensitivity only): mandatory QA in 00 or 01, while retaining data quality=00, emissivity error<=01, and LST error<=01. The QA=01 subset is counted separately.
NASA defines mandatory QA 00 as good-quality LST produced and 01 as LST produced with other quality, directing users to examine detailed QA. The review path is not an assertion that 01 is equivalent to 00 and does not replace strict screening.

## Daytime results
| Governorate | Strict 2002–03 % | Review 2002–03 % | Strict 2017–18 % | Review 2017–18 % | LST available 2002–03 % | LST available 2017–18 % |
|---|---:|---:|---:|---:|---:|---:|
| Al-Hasakeh | 60.55 | 99.82 | 63.74 | 99.81 | 97.45 | 94.47 |
| Aleppo | 33.77 | 98.96 | 34.08 | 98.22 | 92.08 | 90.70 |
| Ar-Raqqa | 60.16 | 99.88 | 58.67 | 99.71 | 94.73 | 93.87 |
| As-Sweida | 32.64 | 99.66 | 33.74 | 99.71 | 98.78 | 96.94 |
| Damascus | 4.20 | 80.08 | 3.57 | 76.66 | 97.80 | 99.11 |
| Dar'a | 36.28 | 99.10 | 37.88 | 98.71 | 98.53 | 98.91 |
| Deir-ez-Zor | 80.35 | 99.99 | 79.73 | 99.97 | 98.86 | 96.36 |
| Hama | 44.49 | 99.25 | 49.36 | 99.20 | 91.45 | 95.18 |
| Homs | 76.55 | 99.82 | 81.72 | 99.90 | 97.08 | 96.37 |
| Idleb | 43.65 | 99.55 | 46.46 | 99.65 | 89.47 | 92.87 |
| Lattakia | 49.02 | 99.63 | 61.15 | 99.67 | 92.69 | 99.45 |
| Quneitra | 73.38 | 99.75 | 77.29 | 99.96 | 97.24 | 98.54 |
| Rural Damascus | 74.59 | 99.61 | 80.66 | 99.70 | 98.76 | 96.72 |
| Tartous | 59.55 | 99.83 | 72.72 | 99.92 | 94.00 | 99.61 |

## Nighttime results

| Governorate | Strict 2002–03 % | Review 2002–03 % | Strict 2017–18 % | Review 2017–18 % | LST available 2002–03 % | LST available 2017–18 % |
|---|---:|---:|---:|---:|---:|---:|
| Al-Hasakeh | 80.08 | 99.99 | 84.20 | 99.99 | 99.68 | 99.74 |
| Aleppo | 43.46 | 99.80 | 46.52 | 99.86 | 97.35 | 99.58 |
| Ar-Raqqa | 74.86 | 99.99 | 79.32 | 99.99 | 98.70 | 99.98 |
| As-Sweida | 34.48 | 99.71 | 35.16 | 99.94 | 98.46 | 99.51 |
| Damascus | 4.22 | 85.81 | 4.52 | 90.44 | 97.21 | 99.68 |
| Dar'a | 43.06 | 99.89 | 43.48 | 99.96 | 98.49 | 99.58 |
| Deir-ez-Zor | 90.02 | 100.00 | 91.02 | 100.00 | 99.94 | 99.82 |
| Hama | 55.94 | 99.93 | 60.16 | 99.97 | 95.40 | 99.48 |
| Homs | 83.62 | 99.96 | 88.28 | 99.98 | 98.50 | 99.96 |
| Idleb | 59.67 | 99.78 | 60.83 | 99.99 | 97.68 | 98.13 |
| Lattakia | 67.08 | 99.80 | 68.83 | 99.78 | 94.78 | 98.18 |
| Quneitra | 82.74 | 99.82 | 83.53 | 99.95 | 97.46 | 99.88 |
| Rural Damascus | 81.19 | 99.92 | 85.81 | 99.95 | 99.09 | 99.92 |
| Tartous | 71.76 | 99.87 | 74.48 | 99.94 | 95.19 | 98.75 |

## Damascus diagnostic
- Day strict QA: 4.20% and 3.57%; detailed review: 80.08% and 76.66%.
- Night strict QA: 4.22% and 4.52%; detailed review: 85.81% and 90.44%.
- Mean clear-sky inputs per 8-day composite, day: 3.96 and 4.53; night: 4.66 and 5.28.
- LST error flag 10 counts, day: 718 and 862; night: 508 and 355.
The low strict-QA fraction in Damascus is not explained by low LST availability or a clearly lower clear-sky-input count. It is strongly associated with mandatory QA=01. Detailed-QA review recovers many observations, but does not identify why the product assigns this class. Urban surface properties, emissivity behaviour, view geometry, and algorithmic factors remain untested hypotheses; no cause is assigned.

## Interpretation limits
- Two selected winters are not a climatology, trend, anomaly analysis, or validation against station air temperature.
- MOD11A2 is an 8-day composite; composite QA is based on the majority of daily QA inputs. Composite-level acceptance does not guarantee every daily input independently passed these thresholds.
- LST is land-surface skin temperature, not near-surface air temperature. No heat-stress, drought-causation, or vegetation-response inference is made.
- Detailed-QA review is a sensitivity path only. Any future analysis must report strict and review-screened results separately.
- No website assets, manuscript text, public report, or Git commit were changed.

## Files
- outputs/reports/modis_lst_qa_clearsky_2002_all14_daily.csv
- outputs/reports/modis_lst_qa_clearsky_2002_all14_summary.csv
- outputs/reports/modis_lst_qa_clearsky_2017_all14_daily.csv
- outputs/reports/modis_lst_qa_clearsky_2017_all14_summary.csv
- outputs/reports/modis_lst_qa_clearsky_two_winter_all14_comparison.csv

## Official references
- NASA MOD11 Collection 6.1 User Guide: https://modis-land.gsfc.nasa.gov/pdf/MOD11_User_Guide_V61.pdf
- NASA LAADS MOD11A2 product page: https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/products/MOD11A2/
- MOD11A2.061 DOI: https://doi.org/10.5067/MODIS/MOD11A2.061
