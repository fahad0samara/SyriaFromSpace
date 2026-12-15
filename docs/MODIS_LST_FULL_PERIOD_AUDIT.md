# MOD11A2.061 Full-period Governorate LST Analysis — QA and Results Audit

## Processing status
- Product: Terra MODIS MOD11A2.061, 8-day LST composites.
- Period: 24 winters, 2001–02 through 2024–25 (648 nominal composite dates).
- COD-AB governorates: 14.
- Expected and produced rows: 9,072 (648 dates × 14 governorates).
- 647 dates have both tiles; one archive gap (2022-10-16) has both tiles missing, represented explicitly for all 14 governorsates.
- Source statuses: COMPLETE=9,058 rows; MISSING_BOTH_TILES=14.
- No duplicate date × governorate keys; each date group has exactly 14 rows.
- All 14 governorate-season records for winter 2022–23 are marked INCOMPLETE due to the missing composite. Other 322 seasonal records are COMPLETE.
- No interpolation or replacement of missing archive data was performed.

## QA pathways
**Strict QA:** mandatory QA bits 00, data quality 00, emissivity error <=01, LST error <=01.
**Detailed-review sensitivity pathway:** mandatory QA bits 00 or 01, data quality 00, emissivity <=01, LST error <=01. This is not interchangeable with strict QA and is reported separately.
- QA values read raw; QA zero is not treated as nodata.
- LST raw values >=7500 were treated as valid retrievals; scale factor 0.02 K converted to Celsius.
- Clear-sky flag zero is treated as fill/not a valid count; these flags indicate clear-sky conditions with valid LST retrievals, not independent cloud counts.
- 8-day QC reflects a composite and does not guarantee all daily inputs were independently screened under the composite QC criteria.

## Strict-QA acceptance, averaged across winters (percentage of valid LST observations)
| Governorate | Day strict % | Night strict % |
|---|---:|---:|
| Damascus | 4.1 | 4.2 |
| As-Sweida | 32.0 | 33.6 |
| Aleppo | 35.2 | 44.6 |
| Dar'a | 37.1 | 43.3 |
| Idleb | 46.6 | 60.4 |
| Hama | 48.4 | 57.2 |
| Lattakia | 60.9 | 67.4 |
| Ar-Raqqa | 61.8 | 77.4 |
| Al-Hasakeh | 64.9 | 82.4 |
| Tartous | 67.7 | 71.4 |
| Quneitra | 73.5 | 80.9 |
| Rural Damascus | 78.0 | 83.8 |
| Homs | 80.3 | 86.9 |
| Deir-ez-Zor | 81.2 | 92.9 |

Damascus strict acceptance is persistently very low and should be treated as a major quality limitation. The detailed-review pathway recovers many observations but should not be used to erase this strict-QA limitation. No cause is assigned.

## Descriptive seasonal trend results
Theil–Sen slopes per decade (seasonal means; descriptive, no p-values):
- Day strict LST: governorate range -0.219 to +0.711 °C/decade.
- Night strict LST: +0.500 to +0.921 °C/decade across governorates.
OLS slopes are also provided in the trend output; method agreement/disagreement should be assessed governorate-by-governorate rather than selecting one estimator.

## Descriptive climate–vegetation associations
- The seasonal merge was reconciled to the Oct–Apr season labels; 336 of 336 governorate-season rows matched.
- Per-governorate Pearson and Spearman coefficients are computed across 24 seasons, without p-values or causal inference.
- Averaging the per-governorate Pearson coefficients for daytime strict LST yielded approximately -0.255 with winter NDVI and -0.224 with mean monthly precipitation. These are simple averages of governorate coefficients, not pooled estimates and not inferential statistics. They are exploratory and must not be interpreted as causal or as evidence of a uniform national relationship.

## Interpretation limitations
- MOD11A2 measures land-surface skin temperature, not 2-m air temperature.
- The series has one missing composite date (2022-10-16); the associated 2022–23 governorate-season records are flagged incomplete.
- Strict QA rates vary markedly between governorates; Damascus is especially low.
- MOD11A2's 8-day compositing/QA design and clear-sky sampling can introduce sampling effects.
- Trends and anomalies are descriptive; no significance tests or causal claims.
- The climate/NDVI associations are descriptive and may reflect land cover, elevation, seasonality, sampling, and other confounding influences.
- The full-period audit was followed by a separate trend-sensitivity audit and a governorate spatial atlas. The public LST page now includes the sensitivity figure and maps; the manuscript remains untouched.

## Output files
- `outputs/reports/modis_lst_8day_governorate_metrics.csv`
- `outputs/reports/modis_lst_8day_governorate_metrics_cache.csv`
- `outputs/reports/modis_lst_governorate_winter_summary.csv`
- `outputs/reports/modis_lst_governorate_trends.csv`
- `outputs/reports/modis_lst_governorate_winter_anomalies.csv`
- `outputs/reports/modis_lst_climate_vegetation_merged.csv`
- `outputs/reports/modis_lst_ndvi_precip_correlations.csv`
- `outputs/reports/modis_lst_analysis_manifest.json`
- `outputs/reports/modis_lst_trend_sensitivity.csv`
- `outputs/reports/modis_lst_correlation_sensitivity.csv`
- `web/assets/lst/lst_trend_sensitivity.png` (web delivery copy; source builder not yet mapped)
- `web/assets/lst/lst_governorate_spatial_atlas.png` (web delivery copy; source builder not yet mapped)
- `web/assets/lst/lst_strict_qa_acceptance_maps.png` (web delivery copy; source builder not yet mapped)
- `web/assets/lst/lst_theil_sen_trends_governorates.png` (web delivery copy; source builder not yet mapped)
- `web/assets/lst/lst_climate_vegetation_correlation_maps.png` (web delivery copy; source builder not yet mapped)

The expected `outputs/figures/modis_lst/` directory currently contains only its README; the three figures above are present under `web/assets/lst/` and are not yet linked to their original builder script.
- `docs/MODIS_LST_SPATIAL_ATLAS.md`
- `outputs/reports/modis_lst_climate_association_sensitivity.csv`
- `outputs/figures/modis_lst/lst_climate_vegetation_correlation_maps.png`
- `docs/MODIS_LST_CLIMATE_ASSOCIATIONS.md`

## Audit disposition
**FULL SERIES PROCESSING: COMPLETE.** **ANALYSIS: COMPUTED; QA-QUALIFIED.** Trend sensitivity has been assessed by excluding the incomplete 2022–23 season; governorate spatial maps and strict-QA acceptance maps have been generated and visually reviewed. The public LST page includes these figures with the relevant qualifications. The manuscript remains untouched.


## Trend and correlation sensitivity audit (2026-11-28)
A targeted sensitivity analysis was performed after the full-period series audit. Seasonal slopes were recalculated for each of the 14 governorates using both OLS and Theil–Sen, separately for daytime/nighttime and Strict-QA/Detailed-review seasonal means.

Two samples were compared:
- **All 24 winters:** 2001–02 through 2024–25.
- **23-winter sensitivity:** the incomplete 2022–23 season was excluded in full, rather than treating its 26 available composite dates as a complete season.

### Trend robustness results
- OLS and Theil–Sen have the same direction in all 14 governorates for each of the four metric/pathway combinations in both samples (14/14 sign agreement in each comparison).
- **Strict-QA daytime:** Theil–Sen range is -0.219 to +0.711 °C/decade in the 24-winter sample, and -0.146 to +0.839 °C/decade after excluding 2022–23. Rural Damascus is the sole governorate whose Theil–Sen sign changes between samples: -0.049 to +0.170 °C/decade.
- **Strict-QA nighttime:** Theil–Sen slopes remain positive in all 14 governorates in both samples; ranges are +0.499 to +0.921 °C/decade (24 winters) and +0.499 to +0.906 °C/decade (23 winters).
- **Detailed-review daytime:** Theil–Sen range is -0.258 to +0.665 °C/decade (24 winters) and -0.184 to +0.781 °C/decade (23 winters); no governorate changes sign.
- **Detailed-review nighttime:** all 14 slopes remain positive; ranges are +0.607 to +0.941 °C/decade and +0.621 to +0.915 °C/decade, respectively.
- The 2022–23 omission changes some magnitudes, particularly daytime estimates; the sensitivity figure is provided to make this visible. Neither pathway should be interpreted as a significance test.

### Climate-association sensitivity
The simple mean of the 14 governorate-level daytime Strict-QA Pearson coefficients changes as follows when 2022–23 is excluded:
- NDVI: -0.255 (24 winters) to -0.248 (23 winters); mean Spearman rho -0.260 to -0.246.
- Mean monthly precipitation: -0.224 to -0.235; mean Spearman rho -0.174 to -0.188.
These remain descriptive averages of governorate-specific correlations, not pooled estimates, inferential statistics, or evidence of causation.

### New sensitivity outputs
- `outputs/reports/modis_lst_trend_sensitivity.csv` — OLS and Theil–Sen slopes for all four metrics, both samples.
- `outputs/reports/modis_lst_correlation_sensitivity.csv` — per-governorate correlation coefficients for both samples.
- `outputs/figures/modis_lst/lst_trend_sensitivity.png` — visual comparison of daytime/nighttime Strict-QA Theil–Sen slopes.

**Disposition:** Trend estimates are method-consistent within each sample, but daytime Strict-QA sensitivity for Rural Damascus and the magnitude changes elsewhere must be disclosed. Nighttime Strict-QA directions are more stable to omission of the incomplete season. These remain descriptive results without p-values or causal interpretation.


## Climate-association mapping extension (2026-11-28)
- Created governorate maps of Pearson associations between daytime/nighttime Strict-QA LST and winter NDVI/mean monthly precipitation (n=24 seasons per governorate).
- Daytime LST–NDVI Pearson r is negative in 13/14 governorates; daytime LST–precipitation is negative in 13/14.
- Nighttime LST–NDVI is positive in 14/14; nighttime LST–precipitation is positive in 13/14.
- Recalculation excluding 2022–23 preserves the broad sign patterns: daytime LST–NDVI negative in 12/14, daytime LST–precipitation negative in 13/14, nighttime LST–NDVI positive in 14/14, nighttime LST–precipitation positive in 13/14.
- Simple mean governorate Pearson coefficients (24 winters): day–NDVI -0.255; day–precipitation -0.224; night–NDVI +0.466; night–precipitation +0.164. These are not pooled or inferential estimates.
- Damascus low strict-QA acceptance, shared seasonality, land cover, elevation, terrain, irrigation, urbanisation and clear-sky sampling are important limitations. No causal interpretation is justified.
- Public page includes the correlation maps and a separate association note.
