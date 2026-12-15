# Dataset-to-product traceability — 2026-12-14

## File-level provenance

- Data files indexed: **457**.
- Empty/manifest-only data folders: **9**; see `catalog/empty_data_folders.csv`. These are not active local data inputs.
- Mapped to a registered dataset family: **457**.
- Without a registry entry: **0**.
- Dataset source detail records: **22**; **0** family lacks a recorded upstream URL.
- Source URL/DOI and license/terms are joined from the dataset-level source details register; fields marked not recorded remain open follow-up items.

See `catalog/data_file_provenance.csv`. Each data file is mapped to the longest matching registered dataset root, with the provider and provenance status inherited from that record. This is a folder-level provenance assignment. Source URL/DOI, license/terms, version, temporal coverage, spatial resolution, CRS and cadence are inherited from `catalog/dataset_source_details.csv`; values explicitly marked not recorded remain open follow-up items.

## Processing graph

- Dataset → script → output candidate rows: **406**.
- Registered dataset families with at least one linked script: **20**.
- Registered source families without a static script link: **2**.

See `catalog/dataset_processing_graph.csv`. The graph intentionally labels output paths as candidates. Dataset source URLs and license/terms are joined from `catalog/dataset_source_details.csv`. Static references and the presence of a write-capable API do not prove that the same script writes the same target; the code block and runtime configuration must be reviewed.

## Empty or manifest-only data folders

- `data/external/gpm_imerg_final_v07b` — external_sample_manifest_only_no_local_granules; static script references: 13
- `data/processed/chirps_codab_monthly` — empty_legacy_processed_placeholder; static script references: 17
- `data/processed/chirps_codab_winter` — empty_legacy_processed_placeholder; static script references: 4
- `data/processed/chirps_winter` — empty_legacy_processed_placeholder; static script references: 6
- `data/processed/modis_codab_monthly` — empty_legacy_processed_placeholder; static script references: 4
- `data/processed/modis_national` — empty_legacy_processed_placeholder; static script references: 6
- `data/processed/modis_winter` — empty_legacy_processed_placeholder; static script references: 4
- `data/processed/spatial_ndvi_trends` — empty_legacy_processed_placeholder; static script references: 5
- `data/raw/modis_lst_laads` — empty_source_staging_no_raw_granules; static script references: 5
- `data/raw/modis_lst_laads_test` — empty_test_staging_no_raw_granules; static script references: 3

## Dataset families lacking script linkage

- `data__external__chirps_v3_daily_rnl_syria_pilot`
- `data__raw__modis_lst_laads_test`

## Priority source/provenance follow-up

1. CHIRPS package reconciliation is complete: use the main folder as canonical and keep the three-day pilot test-only.
2. HDX populated places: record original HDX resource URL, provider, version/date, license and download timestamp.
3. HOT/OSM populated places: retain ODbL attribution and record exact Geofabrik/STAC download endpoint and snapshot hash.
4. NASA POWER: preserve the complete API request URL/parameters for all 76 point responses, API version, units and response headers.
5. MODIS LST: raw staging currently has no granules; identify actual source/archive location and manifest before treating the LST pipeline as reproducible from this repository.
6. Processed MODIS/CHIRPS families: connect each output raster/table to exact source granules, boundary version, processing script, parameters and QA report.

No canonical source datasets were moved or deleted. Web delivery copies are managed separately by the hash-checked allowlist in `catalog/web_asset_build_manifest.csv`.
