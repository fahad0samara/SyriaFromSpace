# MODIS LST Governorate Spatial Atlas

## Scope
This atlas maps the 14 Syrian governorates in the HDX/OCHA COD-AB Syria ADM1 v02 analytical boundary layer. It presents:
1. Strict-QA mean daytime and nighttime land-surface temperature for winter 2024–25.
2. Full-period 2001–02 to 2024–25 Theil–Sen seasonal trend slopes for daytime and nighttime Strict-QA means.
3. Pooled strict-QA acceptance rates for daytime and nighttime observations across the complete 2001–2025 composite series.

The maps use governorate polygons reprojected from EPSG:4326 to EPSG:6933 for cartographic display. Summary metrics are joined by both governorate name and ADM1 p-code where applicable. Trend estimates are joined by governorate name after confirming a 14-governorate match.

## Main spatial atlas
**Figure:** `outputs/figures/modis_lst/lst_governorate_spatial_atlas.png`

- Top row: 2024–25 winter strict-QA mean LST (°C), day and night. All 14 governorate-season records are marked COMPLETE in the archive schedule.
- Bottom row: Theil–Sen slope (°C/decade), fitted across the 24 seasonal means from 2001–02 through 2024–25.
- Trend slopes are descriptive estimates, not significance-tested trends. The 2022–23 incomplete season remains in the full-period fit for this figure; a separate sensitivity analysis excludes it entirely and is published alongside the LST analysis.

## Observation-quality atlas
**Figure:** `outputs/figures/modis_lst/lst_strict_qa_acceptance_maps.png`

Acceptance is calculated as the sum of strict-QA LST retrieval observations divided by the sum of valid LST retrieval observations for each governorate over the full composite series. This pooled ratio is not the unweighted average of seasonal percentages.

Damascus has approximately 4.1% daytime and 4.2% nighttime strict-QA acceptance. Its mapped LST values and trend estimates therefore require particular caution. Detailed-review values are not substituted into these strict-QA maps.

## Data and interpretation limitations
- MOD11A2.061 measures land-surface skin temperature, not 2-m air temperature.
- MOD11A2 is an 8-day composite; its QC does not guarantee that each daily input was independently filtered to the same criteria.
- Retrievals are clear-sky dependent and may have sampling limitations.
- The single missing date 2022-10-16 leaves the 2022–23 season incomplete; all 14 seasonal records remain flagged incomplete in the source tables.
- COD-AB boundaries are analytical reference boundaries, not a legal boundary determination.
- No causal claims, p-values, or significance claims are made.

## Source files
- `outputs/reports/modis_lst_governorate_winter_summary.csv`
- `outputs/reports/modis_lst_governorate_trends.csv`
- `outputs/reports/modis_lst_8day_governorate_metrics.csv`
- `outputs/reports/modis_lst_trend_sensitivity.csv`
- `docs/MODIS_LST_FULL_PERIOD_AUDIT.md`

## Disposition
**SPATIAL MAPPING: GENERATED AND VISUALLY REVIEWED.** **SCIENTIFIC INTERPRETATION: QA-QUALIFIED.** The maps are suitable for the public research dashboard with the limitations above displayed alongside them.
