# CHIRPS Daily RNL - migration readiness audit

Audit date (UTC): 2026-12-14T16:03:19.130066+00:00

## Decision

The canonical CHIRPS package already resides in one coherent source directory. No data relocation is justified at this stage. First establish a controlled dataset interface and update consumers in small batches; preserve the current canonical path until every consumer is verified.

## Verified source package

- Canonical path: `data/external/chirps_v3_daily_rnl_syria/`
- Pilot path: `data/external/chirps_v3_daily_rnl_syria_pilot/` (test-only)
- Canonical package: 7 files; 153,104,069 bytes
- Daily array: (5094, 7428), dtype `float32`
- Dates: 5094; grid cells: 7428; manifest rows: 5094
- Pilot date-index rows: 212; valid days: 3; NoData rows: 209; first three valid array slices match canonical: `True`

## Integrity checks

- [x] `array_shape_matches_metadata`
- [x] `array_days_match_date_index`
- [x] `array_cells_match_grid`
- [x] `metadata_manifest_day_count_matches`
- [x] `pilot_three_slices_match_canonical`
- [x] `canonical_date_range_matches_metadata`
- [x] `no_partial_or_failed_manifest_days`
- [x] `pilot_metadata_valid_days_match_manifest`

## Consumer impact

- 42 files reference the canonical CHIRPS path or package identifier.
- `(root)/`: 9 files
- `docs/`: 7 files
- `src/`: 18 files
- `tools/`: 4 files
- `data/`: 4 files

The detailed file/line inventory is `catalog/chirps_migration_impact.csv`. SHA-256 values for every canonical package file are in `catalog/chirps_migration_snapshot.json`.

## Existing legacy folders

- `data/processed/chirps_codab_monthly/`: no non-README data files; do not treat as an input or destination.
- `data/processed/chirps_codab_winter/`: no non-README data files; do not treat as an input or destination.
- `data/processed/chirps_winter/`: no non-README data files; do not treat as an input or destination.

## Safe next steps

1. Keep the canonical package unchanged and immutable during migration.
2. Introduce a single documented path/config constant for CHIRPS consumers; do not change output paths.
3. Update production scripts in small groups and test each group against the canonical array/grid/date index.
4. Mark old root-level inspection scripts as diagnostics only; do not delete them without approval.
5. Rebuild the catalog and run the complete test suite after each consumer batch.
6. Only consider moving the package if a later architecture decision establishes a better canonical source location and a complete rollback plan.

## Scope and safeguards

This audit only reads source files and data, then writes its own CSV/JSON/Markdown audit outputs. It does not move, rename, delete, overwrite or transform source data.
