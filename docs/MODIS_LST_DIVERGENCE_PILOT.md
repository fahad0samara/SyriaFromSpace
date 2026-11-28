# MODIS LST Divergence Pilot — QA-reviewed v2

**Status:** Local exploratory result; not published and not committed.  
**Product:** MODIS Terra MOD11A2.061, 8-day LST, 1 km.  
**Seasons:** October–April 2017–18 and 2002–03.  
**Geography:** Five governorates previously identified in the NDVI–precipitation divergence analysis.

## Processing corrections

- The QA arrays are read as raw values (masked=False); QC value 0 is retained as a valid best-quality bit pattern.
- A separate polygon geometry mask defines pixels inside each governorate.
- The four assets (day LST, day QC, night LST, night QC) must have identical CRS, transform, dimensions and cropped array shape.
- LST pixels are retained only when raw values are >=7500 and pass all four QA tests: mandatory QA=00, data quality=00, emissivity error flag <=01, LST error flag <=01.
- Two tile-items for the same 8-day date are pooled by pixel count before calculating that date's governorate mean. Seasonal means are then calculated across valid date means, preventing a small tile fragment from receiving the same weight as a large one.
- Day and night are processed separately.

## Results

| Winter | Governorate | Day LST °C | Night LST °C | Day QA acceptance % | Night QA acceptance % | Valid day dates | Valid night dates |
|---|---|---:|---:|---:|---:|---:|---:|
| 2017–18 | Damascus | 24.994 | 8.802 | 3.57 | 4.52 | 19 | 25 |
| 2017–18 | Rural Damascus | 25.589 | 7.866 | 80.66 | 85.81 | 27 | 27 |
| 2017–18 | Deir-ez-Zor | 26.171 | 9.278 | 79.73 | 91.02 | 27 | 27 |
| 2017–18 | Quneitra | 23.968 | 9.378 | 77.29 | 83.53 | 27 | 27 |
| 2017–18 | Tartous | 20.602 | 10.471 | 72.72 | 74.48 | 27 | 27 |
| 2002–03 | Damascus | 20.312 | 7.227 | 4.20 | 4.22 | 19 | 23 |
| 2002–03 | Rural Damascus | 22.716 | 6.552 | 74.59 | 81.19 | 27 | 27 |
| 2002–03 | Deir-ez-Zor | 23.600 | 7.782 | 80.35 | 90.02 | 27 | 27 |
| 2002–03 | Quneitra | 21.070 | 8.190 | 73.38 | 82.74 | 27 | 27 |
| 2002–03 | Tartous | 19.157 | 9.065 | 59.55 | 71.76 | 26 | 26 |

## Interpretation and limitations

- All ten governorate-season records have 27 available 8-day dates.
- LST availability before QA filtering is generally high (93.99–99.92%).
- Damascus has only 3.57–4.52% QA acceptance among valid LST pixels. Its day/night seasonal estimates are therefore flagged **LOW_QA — do not interpret**.
- For the other four governorates, QA acceptance ranges from 59.55% to 91.02%. These are exploratory, quality-filtered summaries, not a formal validation.
- The two winters are not a climatological baseline comparison. Their temperature differences must not be described as anomalies or as explanations for the NDVI–rainfall divergence.
- MODIS LST is land-surface skin temperature, not near-surface air temperature. It cannot alone establish heat stress, drought causation, soil-moisture stress, or vegetation response.
- No website assets, public reports, manuscript text, or Git commits were changed.

## Files

- Script: src/analyze_lst_divergence_pilot_v2.py
- Results: outputs/reports/modis_lst_divergence_pilot_v2.csv
- Original pilot script and CSV remain untouched.
