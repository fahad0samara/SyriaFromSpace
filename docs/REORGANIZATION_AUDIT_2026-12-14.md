# Repository and data organization audit — 2026-12-14

## Scope

This audit scanned the active repository folders `data/`, `outputs/`, `src/`, `docs/`, `web/`, `tests/`, `national_database/`, `tools/` and selected root scripts/configuration. It excluded `.git`, `.venv`, `.cache`, `.pytest_cache` and `__pycache__`. SHA-256 was computed for every inventoried file.

## Current snapshot

- Files: 2,056; bytes: 1,476,396,148.
- Exact-content groups: 107 groups; 214 file instances.
- Same basename but different content: 28 groups. These must not be deduplicated by filename.
- Same basename and identical content: 97 groups.
- Dataset registry: 22 records.
- Empty/manifest-only data folders: 10; these are preserved but explicitly excluded from active source-product attribution.
- Empty folder paths: data/external/gpm_imerg_final_v07b, data/processed/chirps_codab_monthly, data/processed/chirps_codab_winter, data/processed/chirps_winter, data/processed/modis_codab_monthly, data/processed/modis_national, data/processed/modis_winter, data/processed/spatial_ndvi_trends, data/raw/modis_lst_laads, data/raw/modis_lst_laads_test.
- Code static data-path references: 817; 28 unresolved as written.
- Web references: 340 total; 0 do not resolve relative to the web folder. Canonical web delivery mappings are recorded in `catalog/web_asset_build_manifest.csv`.
- The repository test suite was run separately on 2026-12-14: 290 passed with one third-party deprecation warning. Tests verify software and data-contract behavior, not independent geophysical accuracy.

## Dataset families and provenance

The registry is `catalog/datasets.csv`. It currently records provider, product/role, provenance references, confidence/status, canonical path and file count. Key findings:

1. CHIRPS v3 daily RNL has a main and pilot directory. The canonical main package covers 2001-10-01 through 2025-04-30, 24 October-April wet seasons, 5,094 daily slices and 7,428 Syria cells at 0.05 degree, EPSG:4326, CC BY 4.0; daily timing is ERA5-based disaggregation from pentadal totals. The pilot is test-only: three valid days and 209 NoData rows, with its valid slices matching the canonical package.
2. CHIRPS diagnostics (station-use maps, fill masks, QC) are supporting evidence, not the rainfall analysis grid.
3. GPM IMERG Final V07B is a targeted cross-product sample, not ground truth.
4. COD-AB v02 is the administrative boundary source for governorate analysis; Natural Earth is a separate generalized national AOI.
5. HOT/OSM populated places is a distinct 2026-12-01 snapshot with 30,264 features and ODbL-1.0; do not merge it with the HDX humanitarian locations spreadsheet.
6. NASA POWER local responses identify MERRA-2, PRECTOTCORR (mm/day), monthly/annual API v2.10.1 and 2001–2025. These are gridded/model-derived comparison data, not station observations. The API request parameters still need a manifest.
7. Copernicus DEM GLO-30 currently has four selected tiles for terrain context, not complete national coverage.
8. MODIS LST raw LAADS folders currently contain README files only; source granules are not present there. Existing inventory and derived outputs need exact external source-path lineage.
9. Several processed folders need exact input → script → output mapping; the catalog marks those as requiring lineage verification.

## Duplication and fragmentation

Exact duplicate groups are in `catalog/exact_duplicate_groups.json`; basename conflicts and area combinations are in `catalog/duplicate_and_link_classification.json`. Exact matches may be intentional web deployment copies, report snapshots or repeated exports. Same-name/different-hash files may be distinct versions or different datasets. No files were removed.

`outputs/` remains the canonical analytical product store, while `web/assets/` contains static-site delivery copies. The web audit now checks 340 local references with zero missing paths. The delivery manifest maps 85 web assets to canonical candidates: 78 byte-identical source/web pairs and 7 pixel-identical PNGs whose metadata bytes differ. Thirteen approved CSV delivery copies were refreshed after schema or numeric-equivalence checks.

## Project identity and architecture

Syria From Space is defined as a national remote-sensing and geospatial research platform for Syria. The user-facing flow should be unified around geography, time and theme. `national_database/` is a companion, separately governed PostGIS/WaPOR workstream; its persistent raster archive and PostgreSQL cluster are outside Git and require their own backup/recovery process.

The intended logical data model is one catalog ID and one canonical folder per dataset family, not a flat directory: `data/external/` for external sources, `data/raw/` for immutable raw inputs, `data/processed/` for derived products. `outputs/` and `web/assets/` are consumers/distribution products.

## Changes made in this audit

- Replaced the root README with a clearer project definition, structure, data rules and AI-agent instructions.
- Refreshed `docs/STATUS.md` and added `docs/PROJECT_IDENTITY_AR.md`.
- Added `catalog/` with file inventory, SHA-256, dataset registry, duplicate groups, script references, web page references and consolidation plan.
- Added folder README files across data, outputs, source code, tests, web and national_database subfolders where no README existed. Existing README files were preserved and extended only with verified provenance blocks where appropriate.
- Added source notes for HOT/OSM, HDX/OCHA populated places (source URL and CC BY 3.0 IGO recorded; local checksum/CRS still pending), NASA POWER/MERRA-2 and Copernicus DEM.
- Added `catalog/empty_data_folders.csv`; ten empty or manifest-only data folders are now marked in the registry and folder READMEs. Their static script references are flagged as inactive/legacy candidates, not valid local inputs.
- No canonical source datasets were moved or deleted. The web delivery builder created missing static copies and refreshed only 13 explicitly allowlisted web copies after schema/numeric-equivalence checks. No Git staging, commit, push or public deployment was performed.

## Required next steps

1. Review the script references to the ten empty/manifest-only data folders; either restore the intended canonical inputs or deprecate the stale paths without deleting the folders.
2. Complete source-level metadata and acquisition manifests for the remaining high-priority families, including NASA POWER request parameters, MODIS LST acquisition, and GPM sample lineage. HDX/OCHA source URL and license are now recorded; local resource checksum/CRS remain unverified.
3. Map each processed product to its exact builder script, input files, parameters, temporal definition and QA report.
4. Review the 7 web assets whose same-basename source candidates still need provenance and the 152 web assets without same-basename output candidates; determine which are web-native, generated or externally sourced.
5. Classify root-level one-off scripts as active pipeline, QA utility, experiment, deprecated or unknown.
6. Agree the canonical governorate boundary IDs and shared calendar/wet-season definitions.
7. Create a verified independent backup of the national database workspace and PostgreSQL before any movement or cleanup.
8. Prepare a reversible migration plan, test every dependent pipeline, then consolidate duplicate distribution assets only after explicit approval.

## Safety

This is a structural and provenance audit, not a scientific validation certificate. No data migration or deletion is authorized by this report.
