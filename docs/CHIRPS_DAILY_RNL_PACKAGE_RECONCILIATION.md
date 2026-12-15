# CHIRPS v3 daily RNL package reconciliation

Audit date: 2026-12-14. No source arrays were moved or deleted.

## Canonical production package

Path: `data/external/chirps_v3_daily_rnl_syria/`

- Provider: Climate Hazards Center, UCSB; distributed through WFP Humanitarian Data Cube / Source Cooperative.
- Product: CHIRPS v3.0 daily RNL final; daily timing is ERA5-based disaggregation of pentadal totals.
- License recorded in the collection metadata: CC BY 4.0. DOI: `10.15780/G2JQ0P`.
- Dates: 2001-10-01 through 2025-04-30.
- Temporal definition: 24 October-April wet seasons, 2001-02 through 2024-25. May-September dates are intentionally excluded.
- Manifest: 5,094 rows; all complete; no partial or failed dates.
- Array: `(5094, 7428)` float32. Grid: 7,428 Syria cells, 0.05 degree, EPSG:4326.
- The metadata previously stated `end_year=2024`, although the manifest and date index extend through 2025-04-30. This was corrected to `end_year=2025` and explicit start/end dates and season metadata were added.

## Pilot package

Path: `data/external/chirps_v3_daily_rnl_syria_pilot/`

- Test-only subset, not a competing production series.
- Manifest contains three complete dates: 2001-10-01 through 2001-10-03.
- `daily_dates.csv` and the array retain a 212-day index for the 2001-02 wet season. Array shape: `(212, 7428)`; 209 rows are NoData (-9999).
- The three valid pilot array slices were compared with the matching dates in the canonical array: exact equality for every cell and all three dates.
- `grid_cells.csv` and `collection.geoparquet` are byte-for-byte identical copies of the corresponding canonical files.
- Keep the pilot folder for reproducibility/history until dependencies are checked. Do not use it for production analysis; do not delete the duplicated collection/grid copies without approval.

## Reconciliation checks

- Canonical manifest date count: 5,094; duplicate dates: 0.
- Canonical wet-season dates have 23 inter-season gaps; these are expected May-September exclusions, not failed daily acquisitions.
- Canonical array dimensions and grid cell count agree with the metadata.
- Pilot's three valid values match the canonical array exactly.
- Pilot's manifest count (3) and metadata `selected_days` (3) agree; its array has 212 indexed rows because the remaining dates are NoData placeholders.

## Operational decision

1. Use only `data/external/chirps_v3_daily_rnl_syria/` as the production CHIRPS daily RNL source.
2. Keep the pilot marked test-only and out of production pipelines.
3. Preserve the seasonal time definition explicitly in downstream catalogs and comparisons. Do not describe this as a continuous 2001-2025 daily record; it contains October-April dates only.
4. Continue to state that daily timing is ERA5-disaggregated and not independent daily gauge validation.
