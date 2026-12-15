# Unresolved code-path reference review — 2026-12-14

## Result

The static scanner reports 28 unresolved references across the repository. This is not equivalent to 28 missing files: several rows are parser false positives, and several others are stale exploratory scripts pointing to intermediate products that are not present. No code or data path was changed in this review.

- Rows reviewed: 28
- Existing same-basename candidates: none for the true missing file references, except the stale MODIS winter processing-manifest path and semicolon-separated audit-script entries.

## Classification summary

- **Missing legacy MODIS LST intermediate:** 10
- **Stale path / straightforward correction:** 1
- **Missing CHIRPS derived raster input:** 6
- **Missing CHIRPS event intermediate:** 1
- **Missing legacy NDVI trend products:** 4
- **Parser false positive:** 2
- **Compound-reference parser false positive:** 4

## Row-by-row review

### `build_lst_core_maps.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_cellwise_associations.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `build_lst_histogram.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_cellwise_associations.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `build_lst_maps.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_cellwise_associations.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `build_region_strata.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_macroregion_landcover_bootstrap.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `inspect3.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_macroregion_landcover_bootstrap.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `inspect_boot.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_macroregion_landcover_bootstrap.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `inspect_lst_fields.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_cellwise_associations.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `inspect_lst_patterns.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_cellwise_associations.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `inspect_lst_stats.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_cellwise_associations.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `inspect_temporal_schema.py`

- Extracted path: `data/processed/modis_codab_winter/modis_codab_winter_processing.json`
- Classification: **Stale path / straightforward correction**
- Finding: The script points to a processing JSON in the data folder; the existing manifest is outputs/reports/modis_codab_winter_processing.json. Do not patch until confirming the script is still used.

### `summarize_regions.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/modis_lst_spatial_macroregion_landcover_bootstrap.csv`
- Classification: **Missing legacy MODIS LST intermediate**
- Finding: No file with this basename exists anywhere in the repository. The referenced legacy spatial association/bootstrap CSV is not present; root-level scripts that consume it are not currently reproducible.

### `src/analyze_chirps_fillmap_overlap.py`

- Extracted path: `data/processed/chirps_codab_monthly/CHIRPS_{y}-{m}.tif`
- Classification: **Missing CHIRPS derived raster input**
- Finding: The referenced monthly/winter raster is absent; the corresponding processed CHIRPS directories are currently empty. These analysis scripts cannot run from the current local inputs.

### `src/analyze_chirps_v3_rnl_event_spatial_ndvi.py`

- Extracted path: `outputs/reports/chirps_v3_rnl_daily_events/cell_season_event_metrics.csv`
- Classification: **Missing CHIRPS event intermediate**
- Finding: No matching event metrics CSV exists locally; the dependent event-spatial NDVI analysis is not reproducible from the current artifacts.

### `src/analyze_imerg_extreme_pixel_comparison.py`

- Extracted path: `data/processed/chirps_codab_monthly/CHIRPS_2012-12.tif`
- Classification: **Missing CHIRPS derived raster input**
- Finding: The referenced monthly/winter raster is absent; the corresponding processed CHIRPS directories are currently empty. These analysis scripts cannot run from the current local inputs.

### `src/analyze_imerg_extreme_pixel_comparison.py`

- Extracted path: `data/processed/chirps_codab_monthly/CHIRPS_{year}-{month:02d}.tif`
- Classification: **Missing CHIRPS derived raster input**
- Finding: The referenced monthly/winter raster is absent; the corresponding processed CHIRPS directories are currently empty. These analysis scripts cannot run from the current local inputs.

### `src/analyze_imerg_extreme_pixel_comparison.py`

- Extracted path: `data/processed/chirps_codab_monthly/CHIRPS_{y}-{m:02d}.tif`
- Classification: **Missing CHIRPS derived raster input**
- Finding: The referenced monthly/winter raster is absent; the corresponding processed CHIRPS directories are currently empty. These analysis scripts cannot run from the current local inputs.

### `src/analyze_imerg_extreme_pixel_comparison.py`

- Extracted path: `data/processed/chirps_codab_winter/CHIRPSv3_PPT_OctApr_2002-2003.tif`
- Classification: **Missing CHIRPS derived raster input**
- Finding: The referenced monthly/winter raster is absent; the corresponding processed CHIRPS directories are currently empty. These analysis scripts cannot run from the current local inputs.

### `src/analyze_imerg_extreme_pixel_comparison.py`

- Extracted path: `data/processed/chirps_codab_winter/CHIRPSv3_PPT_OctApr_2018-2019.tif`
- Classification: **Missing CHIRPS derived raster input**
- Finding: The referenced monthly/winter raster is absent; the corresponding processed CHIRPS directories are currently empty. These analysis scripts cannot run from the current local inputs.

### `src/analyze_landcover_seasonal_response.py`

- Extracted path: `data/processed/spatial_ndvi_trends/NDVI_OLS_SLOPE_PER_DECADE.tif`
- Classification: **Missing legacy NDVI trend products**
- Finding: The three referenced trend rasters are absent and the spatial_ndvi_trends folder has no raster products; preserve scripts but do not claim their inputs are available.

### `src/analyze_worldcover_stratified_ndvi.py`

- Extracted path: `data/processed/spatial_ndvi_trends/NDVI_LATE5_MINUS_EARLY5.tif`
- Classification: **Missing legacy NDVI trend products**
- Finding: The three referenced trend rasters are absent and the spatial_ndvi_trends folder has no raster products; preserve scripts but do not claim their inputs are available.

### `src/analyze_worldcover_stratified_ndvi.py`

- Extracted path: `data/processed/spatial_ndvi_trends/NDVI_OLS_SLOPE_PER_DECADE.tif`
- Classification: **Missing legacy NDVI trend products**
- Finding: The three referenced trend rasters are absent and the spatial_ndvi_trends folder has no raster products; preserve scripts but do not claim their inputs are available.

### `src/analyze_worldcover_stratified_ndvi.py`

- Extracted path: `data/processed/spatial_ndvi_trends/NDVI_VALID_SEASONS_COUNT.tif`
- Classification: **Missing legacy NDVI trend products**
- Finding: The three referenced trend rasters are absent and the spatial_ndvi_trends folder has no raster products; preserve scripts but do not claim their inputs are available.

### `src/finalize_docs.py`

- Extracted path: `outputs/figures/syria_green_pulse_2001_2025.gif — seasonal NDVI animation.`
- Classification: **Parser false positive**
- Finding: The extracted text is a prose/Markdown list with broken encoding and a concatenated newline; not a reliable literal path reference. Inspect the document text, not this path token.

### `src/finalize_docs.py`

- Extracted path: `outputs/figures/syria_green_pulse_2001_2025.gif — seasonal NDVI animation./n- outputs/figures/syria_chirps_anomaly_2024_2025.png — rainfall total and anomaly map.`
- Classification: **Parser false positive**
- Finding: The extracted text is a prose/Markdown list with broken encoding and a concatenated newline; not a reliable literal path reference. Inspect the document text, not this path token.

### `tools/audit/build_dataset_source_details.py`

- Extracted path: `outputs/sentinel2_validation_2024_25/scaleup_top10/syria_top10_sentinel2_validation_metadata.json; outputs/sentinel2_validation_2024_25/full_polygon_top3/syria_top3_full_polygon_metadata.json`
- Classification: **Compound-reference parser false positive**
- Finding: The CSV parser treated 2 semicolon-separated paths as one path; individually present: 2/2.

### `tools/audit/enrich_project_catalog.py`

- Extracted path: `outputs/reports/copernicus_dem_extreme_pixel_tile_manifest.csv; docs/CHIRPS_EXTREME_PIXEL_TERRAIN_ASSOCIATION.md`
- Classification: **Compound-reference parser false positive**
- Finding: The CSV parser treated 2 semicolon-separated paths as one path; individually present: 2/2.

### `tools/audit/enrich_project_catalog.py`

- Extracted path: `outputs/reports/imerg_v07b_download_manifest.json; docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md`
- Classification: **Compound-reference parser false positive**
- Finding: The CSV parser treated 2 semicolon-separated paths as one path; individually present: 2/2.

### `tools/audit/enrich_project_catalog.py`

- Extracted path: `outputs/sentinel2_validation_2024_25/scaleup_top10/syria_top10_sentinel2_validation_metadata.json; outputs/sentinel2_validation_2024_25/full_polygon_top3/syria_top3_full_polygon_metadata.json; docs/SENTINEL2_VALIDATION_LINEAGE.md`
- Classification: **Compound-reference parser false positive**
- Finding: The CSV parser treated 3 semicolon-separated paths as one path; individually present: 3/3.

## Recommended handling

1. Keep the missing legacy MODIS LST and CHIRPS/NDVI exploratory scripts in place until their role is confirmed; do not silently redirect them to unrelated products.
2. Correct `inspect_temporal_schema.py` only if it is still an active tool; its likely manifest target is `outputs/reports/modis_codab_winter_processing.json`.
3. Improve the static scanner to split semicolon-separated paths and ignore Markdown prose in `src/finalize_docs.py`; rerun the path audit after correcting the parser.
4. Do not create placeholder rasters/CSVs to satisfy stale references. Restore only from a documented source/builder and validate dimensions, schema, CRS, QA and checksums.
5. No files were moved, deleted, overwritten, or Git-staged.
