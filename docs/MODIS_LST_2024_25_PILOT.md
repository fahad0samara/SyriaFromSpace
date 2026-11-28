# MODIS Terra LST ? 2024?25 Governorate Pilot

**Status:** Complete and QA-audited  
**Coverage:** 27 MOD11A2 composite dates ? 14 COD-AB governorates = 378 rows  
**Granules:** 54 (both tiles available for all 27 dates)

## Summary

The 2024?25 pilot was processed from NASA LAADS MOD11A2.061 HDF4 granules using streaming downloads. All 27 dates had both h20v05 and h21v05 files. The output contains 378 governorate-date records, all with `source_status=COMPLETE`.

| Governorate | Day LST strict (?C) | Night LST strict (?C) | Day strict / review QA (%) | Night strict / review QA (%) |
|---|---:|---:|---:|---:|
| Al-Hasakeh | 22.84 | 6.70 | 65.87 / 99.93 | 86.35 / 99.99 |
| Aleppo | 21.28 | 7.04 | 35.27 / 99.38 | 47.04 / 99.84 |
| Ar-Raqqa | 22.28 | 7.36 | 64.67 / 99.86 | 79.11 / 99.99 |
| As-Sweida | 22.84 | 7.95 | 32.35 / 99.78 | 34.58 / 99.97 |
| Damascus | 19.58 | 8.59 | 4.49 / 87.56 | 3.95 / 90.82 |
| Dar'a | 23.14 | 8.53 | 35.88 / 99.39 | 46.27 / 99.98 |
| Deir-ez-Zor | 23.27 | 8.98 | 84.81 / 99.98 | 96.16 / 100.00 |
| Hama | 22.22 | 7.57 | 51.78 / 99.43 | 60.71 / 99.95 |
| Homs | 21.95 | 7.75 | 83.67 / 99.93 | 89.47 / 99.97 |
| Idleb | 20.77 | 7.79 | 50.82 / 99.58 | 62.24 / 99.99 |
| Lattakia | 17.36 | 9.24 | 67.87 / 99.82 | 77.95 / 99.87 |
| Quneitra | 20.84 | 9.19 | 74.06 / 99.96 | 89.42 / 99.98 |
| Rural Damascus | 21.27 | 7.64 | 82.13 / 99.85 | 86.31 / 99.97 |
| Tartous | 18.07 | 9.67 | 72.96 / 99.98 | 80.97 / 99.97 |

LST values are the mean of valid date-level governorate means under the specified QA pathway. QA percentages are pooled over all valid pixel observations in the season (not an unweighted mean of date percentages).

## Important QA caveat: Damascus

Damascus has very low strict-QA acceptance despite high LST availability: 99.89% daytime and 100.00% nighttime availability, but only 4.49% and 3.95% strict QA acceptance, respectively. The detailed-review pathway recovers 87.56% daytime and 90.82% nighttime observations. Strict-QA seasonal means for Damascus therefore require caution and must not be presented as equally robust to the other governorates. No cause is assigned to this pattern.

## Observation availability

Daytime valid-LST availability averaged 98.49% across the 378 governorate-date rows, but several individual dates had lower coverage. On 2024-12-26, daytime availability was 41.47% in Quneitra and 45.05% in Tartous; on 2025-02-02, it was 53.15% in Hama and 62.65% in Aleppo. These are coverage limitations, not evidence of a temperature anomaly. Nighttime valid-LST availability ranged from 96.17% to 100.00%.

## Independent cross-validation

A second season, 2017?18, was processed through the same LAADS/PyHDF pipeline and compared with the earlier MODIS Planetary Computer pilot for Damascus, Rural Damascus, Deir-ez-Zor, Quneitra and Tartous. Day/night strict LST means and pooled valid-LST availability and strict-QA percentages matched the earlier pilot to within approximately 0.0001 after rounding. This provides an independent check on HDF4 reading, tile alignment, scale conversion, QA decoding and pooled pixel accounting.

## Files

- Date-level records: `outputs/reports/modis_lst_8day_governorate_metrics.csv`
- Incremental records: `outputs/reports/modis_lst_8day_governorate_metrics_cache.csv`
- 2024?25 summary: `outputs/reports/modis_lst_2024_25_governorate_summary.csv`
- Processor: `src/process_lst_8day_governorate_series.py`
- Method: `docs/MODIS_LST_8DAY_PROCESSING_METHOD.md`

The full 2001?2025 time series is being processed. The 2024?25 pilot is a pipeline validation, not a 24-year climatology or trend result.

