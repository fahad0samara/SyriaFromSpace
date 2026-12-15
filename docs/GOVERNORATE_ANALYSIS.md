# Governorate-level winter analysis

## Purpose and status

This is a separate subnational analysis track for **Syria Green Watch**. It aggregates COD-AB-clipped, QA-screened MODIS Terra NDVI seasonal composites rebuilt from original MOD13Q1.061 NDVI and DetailedQA COG acquisitions, together with CHIRPS v3 October-April rainfall, to the 14 governorates represented by the HDX/OCHA COD-AB v02 administrative boundary dataset.

The earlier national release is preserved unchanged. Its country outline is Natural Earth Admin 0 (generalized 1:10m); the governorate analysis uses the ADM0 and ADM1 geometries from one internally consistent COD-AB source. Therefore, the national and governorate summaries must not be directly compared or combined as if they used the same area of interest.

## Administrative boundary source

- Dataset: [Syrian Arab Republic - Subnational Administrative Boundaries (COD-AB)](https://data.humdata.org/dataset/cod-ab-syr)
- Provider: Humanitarian Data Exchange (HDX); source contributors include OCHA Syria, UN Cartographic Section (UNCS), and partners.
- Dataset version: v02.
- Valid-on date in the source files: 2020-12-17.
- HDX metadata last modified: 2026-11-23.
- Licence: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO).
- Levels represented in the source package: ADM0 (1 country), ADM1 (14 governorates), ADM2 (62 districts), ADM3 (272 sub-districts).
- Local analysis files: `data/external/hdx_cod_ab_syr/syr_admin0.geojson` and `syr_admin1.geojson`.
- Original source archive and metadata are retained alongside the GeoJSON files.

The source is a documented operational administrative-boundary dataset, not a cadastral survey or a statement about every current administrative or territorial circumstance. Its valid-on date and provenance are retained in the results.

## Boundary quality checks

The source geometries were checked before zonal statistics were computed:

- 1 ADM0 feature and 14 ADM1 features.
- All ADM0 and ADM1 geometries are non-empty and valid.
- All 14 ADM1 P-codes are unique.
- The ADM1 union equals the ADM0 geometry in the source package.
- No measurable ADM1 gaps, overlaps, or area outside ADM0 were detected in the equal-area topology check.
- ADM2 (62 features) and ADM3 (272 features) were also checked against their parent level; their unions match the parent geometries in this source package.

A separate geoBoundaries ADM1 candidate was not adopted. Although it contained 14 features, its union differed from the separately published geoBoundaries ADM0 geometry by approximately 3,303 km2 in symmetric-difference area. It was therefore unsuitable for this project's single-source ADM0/ADM1 zonal workflow without further reconciliation. This is a source-consistency decision, not a claim that either dataset is an authoritative legal boundary.

The COD-AB ADM0 area differs from the existing Natural Earth outline. This reinforces the decision to maintain a separate analysis track rather than overwrite the original national products.

## Zonal-statistics method

### MODIS NDVI

- Input: original MOD13Q1.061 NDVI and DetailedQA COG acquisitions for the h20v5 and h21v5 tiles, for each winter from 2001-2002 through 2024-2025.
- Each acquisition is QA-screened and clipped to the COD-AB ADM0 geometry before a seasonal median composite is created for each tile; the two tiles are then mosaicked and intersected with each ADM1 polygon.
- Pixel-centre inclusion is used; pixels touched only at an edge are not counted.
- The DetailedQA screen requires MODLAND QA bits 0-1 = 0, land/water class land or coast, and no possible snow/ice or shadow flags; see the quality-screening note below.
- Valid NDVI values are restricted to [-0.2, 1.0].
- Valid-pixel share is the number of valid MODIS pixel centres divided by the number of MODIS pixel centres inside that governorate polygon. It is **not** the percentage of governorate land area covered by valid observations.

### CHIRPS rainfall

- Input: CHIRPS v3 monthly COGs, October through April, for the same 24 winters.
- Monthly rainfall is summed by pixel.
- Only pixels with all seven monthly values valid are retained.
- Governorate means use cosine-of-latitude weighting for the regular 0.05° geographic grid.
- Reported coverage is the share of CHIRPS grid-cell centres inside the governorate with all seven monthly values available. It is **not** geographic area coverage.
- The COD-AB ADM0 geometry is used for country clipping; the ADM1 polygons are used for governorate aggregation.

## Trends and associations

For each governorate, the workflow calculates ordinary least-squares slopes for seasonal mean NDVI and seasonal CHIRPS rainfall, expressed per decade, and Pearson/Spearman correlations across paired winters. These are descriptive summaries only. No causal interpretation, crop-yield inference, significance claim, or adjustment for temporal autocorrelation is made.

Governorate averages are ecological aggregates. They can conceal substantial within-governorate variation, and NDVI is affected by crop calendars, irrigation, soil background, terrain, phenology, land cover, and other factors.

## Trend robustness follow-up

A separate sensitivity analysis is provided in `docs/GOVERNORATE_ROBUSTNESS.md`. It compares OLS with Theil-Sen slopes, calculates Kendall tau-a, measures leave-one-season-out direction agreement, reports first-half versus second-half slopes, and provides lag-1 autocorrelation diagnostics. It deliberately reports no p-values or significance claims. Run `python src/analyze_governorate_robustness.py` to reproduce the 28-row table at `outputs/reports/governorate_trend_robustness.csv`.

## Outputs

- `outputs/reports/governorate_winter_metrics.csv/json`: 14 governorates × 24 winters.
- `outputs/reports/governorate_trends.csv/json`: governorate-level descriptive trends and associations.
- `outputs/reports/governorate_boundary_qa.json`: boundary provenance and topology checks.
- `outputs/reports/governorate_analysis_summary.json`: methods and processing summary.
- `outputs/figures/syria_governorate_ndvi_rainfall_2024_2025.png`: latest-winter governorate maps.
- `outputs/figures/syria_governorate_ndvi_trends.png`: descriptive NDVI trend chart.
- `data/processed/modis_codab_winter/`: all 48 COD-AB-clipped MOD13Q1 seasonal NDVI tile composites and all 48 companion `VALID_COUNT` rasters are present. Both sets are SHA-256 verified against the historical inventory; the count-only recovery completed on 2026-12-14. See `catalog/modis_ndvi_winter_product_manifest.csv` and `docs/MODIS_NDVI_WINTER_MIGRATION_READINESS.md`.
- `data/processed/chirps_codab_winter/`: locally cached COD-AB-clipped seasonal CHIRPS rasters and valid-month counts (generated; not committed).

## Reproduction

With the project environment installed and the source boundary files present:

```powershell
.\.venv\Scripts\python.exe src\build_modis_codab_winter.py
.\.venv\Scripts\python.exe src\build_governorate_analysis.py
```

The first full run retrieves CHIRPS monthly COG windows from the public Climate Hazards Center repository. Successfully processed COD-AB-clipped seasonal grids are cached locally so subsequent runs do not need to retrieve those months again.

The measured symmetric difference between the COD-AB ADM0 polygon and the earlier Natural Earth AOI is approximately 4,202.0 km2 in EPSG:6933 (about 3,200.4 km2 of COD-AB outside the Natural Earth polygon and 1,001.6 km2 of Natural Earth outside COD-AB). This is a difference between two source geometries, not a measure of missing satellite observations and not a legal boundary assessment.


## Boundary-harmonization QA note
The first pilot reused MODIS tile composites that had been clipped to the Natural Earth national outline. That produced an artificial low MODIS valid-pixel share in Quneitra because only about 35.3% of the COD-AB Quneitra polygon overlaps the Natural Earth outline. Those pilot governorate metrics are superseded. The final workflow rebuilds all MODIS winter tile composites from the original MOD13Q1.061 NDVI and DetailedQA COG assets using COD-AB ADM0 clipping before calculating governorate statistics.

The processing manifest is saved as `outputs/reports/modis_codab_winter_processing.json`; it records selected/processed acquisition counts and scene-level errors for each of the 48 tile-season groups. The exact 620 STAC items and their NDVI/DetailedQA asset references are recorded in `outputs/reports/modis_codab_winter_acquisition_manifest.csv`.


### MODIS quality screening details
The MOD13Q1 DetailedQA screen follows the same rule used by the national winter composites for consistency: MODLAND QA bits 0-1 must equal 0 (good quality); land/water bits 11-13 are restricted to land or coast; possible snow/ice bit 14 and possible shadow bit 15 must be unset; scaled NDVI must fall within the valid source range. This workflow does not additionally threshold the separate VI usefulness bits 2-5, so it should not be described as a VI-usefulness=0 filter.
