# AGENTS.md

# Syria From Space - instructions for AI agents and contributors

## 1. Project identity

**Syria From Space** is a national remote-sensing and geospatial intelligence research platform for Syria. It organizes satellite-derived environmental, climate, land-cover, terrain, and administrative-geography products into one coherent, traceable system.

It is **not** the national environmental database itself. `national_database/` is a separate companion system with its own data and governance. Do not merge, move, rewrite, or reconfigure it as part of ordinary Syria From Space work.

## 2. Read before doing work

Read these files in this order:

1. `README.md` - project entry point and current scope.
2. `docs/PROJECT_IDENTITY_AR.md` - project purpose and boundaries.
3. `docs/STATUS.md` - latest audited state.
4. `catalog/README.md` - data catalog and audit workflow.
5. `catalog/datasets.csv` - dataset-family registry.
6. `catalog/dataset_source_details.csv` - source, license, version, period, resolution and CRS metadata.
7. `catalog/data_file_provenance.csv` - file-level source and SHA-256 records.
8. `catalog/empty_data_folders.csv` - empty or manifest-only folders; these are not active local data inputs.
9. `catalog/products.csv` - analytical products and candidate lineage.
10. `catalog/dataset_processing_graph.csv` - static source/script/output references and confidence flags.
11. `catalog/DATA_CONSOLIDATION_PLAN_AR.md` - migration decisions and unresolved blockers.

For topic-specific lineage, also read the relevant document under `docs/`, including `CHIRPS_DAILY_RNL_PACKAGE_RECONCILIATION.md`, `CHIRPS_MIGRATION_READINESS.md`, `MODIS_LST_MIGRATION_READINESS.md`, `MODIS_NDVI_WINTER_MIGRATION_READINESS.md`, `SENTINEL2_VALIDATION_LINEAGE.md`, and `HDX_POPULATED_PLACES_PROVENANCE.md`.

## 3. Source-of-truth rules

- `data/external/` holds externally sourced datasets and their provenance notes.
- `data/raw/` is for acquired raw data and staging. A folder name alone does not prove that raw files exist.
- `data/processed/` is for standardized derived datasets. Check `catalog/empty_data_folders.csv` before treating any folder as an input.
- `outputs/` is the canonical store for analytical products, reports, and figures unless a product record explicitly says otherwise.
- `web/assets/` contains static-site delivery copies. It is not the analytical source of truth. Use `catalog/web_asset_build_manifest.csv` and `tools/audit/build_web_asset_deployment.py`; never edit delivery copies manually.
- `national_database/` is separate and out of scope unless the user explicitly authorizes work on it.

## 4. Critical dataset distinctions

- CHIRPS v3 daily RNL: use `data/external/chirps_v3_daily_rnl_syria/` as the canonical production subset. The `pilot` package is test-only and must not be used as the production source. Before any CHIRPS path change, run `python tools/audit/audit_chirps_migration_readiness.py` and review `docs/CHIRPS_MIGRATION_READINESS.md` plus the SHA-256 snapshot.
- MODIS NDVI: keep the 48 present MOD13Q1 seasonal NDVI tiles in `data/processed/modis_codab_winter/`; the 48 `VALID_COUNT` companion rasters are missing. Review `docs/MODIS_NDVI_WINTER_MIGRATION_READINESS.md` and do not claim count rasters are available until rebuilt. The count-only recovery script is `tools/audit/recover_modis_codab_valid_counts.py`; do not run its full network rebuild unless the user authorizes it. The 620-scene source manifest is in `outputs/reports/modis_codab_winter_acquisition_manifest.csv`.
- MODIS LST: MOD11A2.061 raw HDF granules are not archived locally; use the LAADS inventory, manifests and derived outputs as the current local evidence. Preserve the 2022-10-16 missing composite. Keep the 48 MOD13Q1 NDVI tiles in `data/processed/modis_codab_winter/` separate. Review `docs/MODIS_LST_MIGRATION_READINESS.md` before changing these paths.
- Sentinel-2: use the current Top-10 representative-cell and Top-3 full-polygon validation products. Files under `deprecated_uncorrected_offset/` are retained for traceability and must not be used in current analysis.
- HDX/OCHA populated places: source is the 2020 snapshot under CC BY 3.0 IGO. Use the 7,593 `Community` records for locality seeding; keep 414 `Neighbourhood` records separate until the data model supports that level. The workbook does not declare its CRS or positional accuracy. See `docs/HDX_POPULATED_PLACES_PROVENANCE.md`.
- HOT/OSM populated places (2026) are a separate ODbL-1.0 dataset. Never merge its records or license obligations with HDX/OCHA CC BY 3.0 IGO data.
- Ten folders listed in `catalog/empty_data_folders.csv` contain no non-documentation data files or only an external manifest. Their script references are flagged as inactive/legacy candidates, not valid local inputs.

## 5. Data and lineage requirements

Every source dataset must have a stable `dataset_id`, upstream URL/DOI, license/terms, version or snapshot date, temporal coverage, spatial coverage, resolution, CRS (or explicit `not declared`), acquisition/processing method, and file hashes where applicable.

Every analytical product should be linked to:

- its source dataset IDs;
- the builder script and processing parameters;
- geography and time period/season definition;
- metric, unit, baseline and valid-data coverage;
- QA status, limitations and creation date.

Static script references are **candidates**, not proof of actual runtime lineage. Respect `source_folder_state` and `lineage_confidence` in the processing graph. Never attribute a product to an empty folder.

Do not infer that same-basename files are duplicates. Compare SHA-256; byte-different CSVs require schema/value review, and pixel-identical images may still have different metadata.

## 6. Application and interface direction

The intended experience is one coherent map-first portal:

**Syria → Governorate → Theme → Year/Season → Data and indicators → Comparisons.**

Do not create a new standalone HTML page for each analysis. Prefer integrating new analytical products into the shared national/governorate/theme context, with common geography and time filters. Keep map, charts, tables and metrics synchronized.

## 7. Safe change workflow

Before changing data paths or consolidating folders:

1. inspect the catalog and exact file hashes;
2. identify all script, product and web consumers;
3. create a backup and a reversible migration plan;
4. move one dataset family at a time;
5. update manifests and READMEs;
6. run tests and the complete audit;
7. verify maps, tables, downloads and product hashes before retiring any old path.

Never delete or overwrite canonical source data as a cleanup shortcut. Only the explicit, validated web-delivery refresh allowlist in the deployment builder may refresh existing web copies.

## 8. Required documentation and QA

- Every dataset folder must have a `README.md` describing its role, source, license, time period, CRS/resolution, files, processing lineage, QA, limitations and current lifecycle state.
- Every major catalog, schema or pipeline change must update the relevant README and catalog entry.
- Run the repeatable audit from the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File tools/audit/run_audit.ps1
```

- Run the repository tests with the project environment and report any failures or warnings.
- Keep all source data and provenance traceable; do not silently normalize, rename or reproject datasets.

## 9. Git and publication permissions

Do not run `git add`, `git commit`, `git push`, publish a release, or deploy the public site unless the user explicitly asks. Do not alter `national_database/` without separate authorization.
