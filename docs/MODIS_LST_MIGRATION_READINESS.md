# MODIS LST (MOD11A2.061) - migration readiness audit

Audit date (UTC): 2026-12-14T16:03:19.624960+00:00

## Decision

Do not move or merge MODIS LST files at this stage. The two designated raw folders contain no HDF granules. The reproducible local state is the LAADS archive inventory, processing code, derived tables, manifests and web-delivery assets. Re-acquisition of the raw granules is a separate storage decision; the original processing workflow streamed and deleted temporary HDF files.

## Source and archive inventory

- Source: NASA LAADS DAAC, Terra MOD11A2 Collection 6.1; nominal 8-day, approximately 1 km land-surface temperature.
- DOI: `10.5067/MODIS/MOD11A2.061`
- Local raw HDF granules: `{'data/raw/modis_lst_laads': 0, 'data/raw/modis_lst_laads_test': 0}`
- Archive inventory: 1,296 tile records; 1,294 found; 2 missing records.
- The sole missing composite is 2022-10-16 (both h20v05 and h21v05); no substitute date was used.

## Derived outputs

- Date-level governorate table: 9,072 rows = 648 composite dates x 14 governorates.
- Source statuses: {'COMPLETE': 9058, 'MISSING_BOTH_TILES': 14}.
- Seasonal summary: 336 rows = 24 seasons x 14 governorates.
- Trend table: 84 rows.
- Matching analytical report/inventory files under `outputs/reports/`: 43 (9,876,555 bytes).
- Multivariate web delivery assets: 46 files.

## Figure lineage issue

- `lst_trend_sensitivity.png`: outputs/figures copy = False; web/assets copy = True.
- `lst_governorate_spatial_atlas.png`: outputs/figures copy = False; web/assets copy = True.
- `lst_strict_qa_acceptance_maps.png`: outputs/figures copy = False; web/assets copy = True.
- `lst_theil_sen_trends_governorates.png`: outputs/figures copy = False; web/assets copy = True.
- `lst_climate_vegetation_correlation_maps.png`: outputs/figures copy = False; web/assets copy = True.

All five figures are present in `web/assets/lst/` and are referenced by the LST page, but the canonical product catalog has no source mapping for them. The expected `outputs/figures/modis_lst/` folder currently contains only its README. `src/build_syria_climate_atlas.py` expects four of these images at the missing outputs path. Git history shows the five images were added as binary web assets, without a corresponding figure-builder script in those changes. The existing climate-atlas PDF is retained, but its source figure inputs are not currently reproducible from the expected paths. Keep the delivery images in place; identify or restore their builder scripts before treating them as fully reproducible source products.

## Keep MODIS NDVI separate

`data/processed/modis_codab_winter/` contains 48 GeoTIFF tiles (249,030,906 bytes) of MOD13Q1 NDVI. These are vegetation products, not MOD11A2 LST granules. Do not merge or rename them as part of the LST family migration.

## Integrity checks

- [x] `raw_laads_folder_has_no_granules`
- [x] `raw_test_folder_has_no_granules`
- [x] `inventory_rows_match_expected_tile_granules`
- [x] `inventory_found_count_is_1294`
- [x] `inventory_missing_count_is_two`
- [x] `metrics_rows_match_648_dates_x_14_governorates`
- [x] `metrics_status_counts_reconcile`
- [x] `seasonal_rows_match_24_x_14`
- [x] `trend_rows_match_14_governorates_x_6_metrics`
- [x] `ndvi_tiles_remain_a_separate_derived_product`
- [x] `all_five_climate_atlas_and_web_figures_exist_in_web_delivery`

## Reproducibility references

- Archive inventory: `outputs/reports/mod11a2_laads_inventory_2001_2025.csv` and `.json`.
- Acquisition inventory script: `src/inventory_laads_mod11a2.py`.
- Streaming processor: `src/process_lst_8day_governorate_series.py`.
- Seasonal analysis: `src/analyze_lst_governorate_series.py`.
- Processing/QA method: `docs/MODIS_LST_8DAY_PROCESSING_METHOD.md`.
- Full-period QA/results: `docs/MODIS_LST_FULL_PERIOD_AUDIT.md`.
- File hashes and roles: `catalog/modis_lst_product_manifest.csv`; summary: `catalog/modis_lst_migration_snapshot.json`.

## Scope

This audit is read-only with respect to source data and analytical outputs. It writes only the catalog manifest, snapshot and this report. It does not move, delete, rename, re-download or transform any dataset.
