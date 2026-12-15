# MODIS NDVI winter composites - migration readiness audit

Audit date (UTC): 2026-12-14T16:03:27.591240+00:00

## Decision

Keep the 48 existing MOD13Q1 NDVI rasters in `data/processed/modis_codab_winter/` as the current canonical derived outputs. Do not move them or mix them with MOD11A2 LST. The 48 companion valid-observation count rasters referenced by the build manifest are missing from the current workspace and require a controlled rebuild from the public Planetary Computer COG source before any workflow relies on per-pixel observation counts.

## Source and processing

- Source: NASA Terra MOD13Q1.061, 16-day, nominal 250 m NDVI and DetailedQA COG assets through Microsoft Planetary Computer STAC.
- DOI: `10.5067/MODIS/MOD13Q1.061`
- Boundary: OCHA/HDX COD-AB Syria ADM0 v02.
- Seasons: 24 winter seasons, 2001-02 through 2024-25; tiles h20v5 and h21v5.
- Processing manifest: 48 tile-season groups; 620 selected acquisitions; 620 processed acquisitions; 0 scene errors.

## Current file reconciliation

- 48 of 48 NDVI seasonal rasters are present.
- All present NDVI rasters passed metadata and valid-pixel-count checks; their SHA-256 hashes match the 2026-11-28 master inventory.
- 48 of 48 `VALID_COUNT` rasters listed in the processing manifest are missing from the current folder.
- The 2026-11-28 master inventory records those count rasters as previously present, with their historical sizes and SHA-256 hashes.
- A count-only reconstruction probe for 2001-02 / h20v5 regenerated the 50,040-byte raster in a temporary directory and exactly matched its historical SHA-256; no destination file was written.
- Exact-name search found no alternate copies elsewhere in the project.

The complete 96-row expected/present/missing file ledger is `catalog/modis_ndvi_winter_product_manifest.csv`; the summary and current NDVI hashes are in `catalog/modis_ndvi_winter_snapshot.json`. The one-group hash probe is in `catalog/modis_ndvi_count_recovery_probe.json`.

## Why the missing rasters matter

The count raster records the number of QA-valid 16-day observations contributing to each seasonal NDVI pixel. It cannot be reconstructed from the seasonal median NDVI raster alone. The builder script writes both NDVI and count rasters, and its resume logic will reprocess a group if either output is missing. Therefore, running the existing builder unchanged would re-download and rewrite the NDVI rasters as well as restore the counts. A separate count-only recovery script is prepared at `tools/audit/recover_modis_codab_valid_counts.py`; its dry-run confirms 48 missing rasters and explicitly states that it will not modify NDVI outputs.

## Reproducibility gap

A separate 620-row scene-level acquisition manifest has now been captured at `outputs/reports/modis_codab_winter_acquisition_manifest.csv`, including item IDs, acquisition dates, tile IDs and the NDVI/QA asset hrefs. Its per-group counts exactly match the existing 48-group processing manifest. No source COGs were downloaded during this catalogue-only step.

## Safe next steps

1. Preserve all 48 current NDVI rasters unchanged.
2. Capture the exact STAC item IDs, dates, tile IDs and NDVI/QA asset references for the same selection logic.
3. Run `python tools/audit/recover_modis_codab_valid_counts.py` to restore the missing count rasters only; the script resumes group-by-group and refuses to overwrite an existing count raster.
4. Verify each regenerated count raster against the historical size/hash only if the original processing inputs and code are identical; otherwise document a new version and QA comparison.
5. Update the product manifest and downstream consumers after the recovery is validated.

## Scope

This audit is read-only with respect to the NDVI rasters and processing outputs. It writes only the catalog manifest, snapshot and this report. It does not download, move, overwrite or delete data.

## Count-raster recovery checkpoint — 2026-12-14

- Recovery is running from the captured 620-scene STAC manifest using the count-only script `tools/audit/recover_modis_codab_valid_counts.py`.
- 16 of 48 `VALID_COUNT` rasters have been restored so far; all 16 SHA-256 hashes exactly match the historical 2026-11-28 inventory.
- All 48 existing NDVI rasters were rechecked during this checkpoint and still match their historical SHA-256 hashes; none was modified by the recovery.
- A checkpoint hash audit independently rechecked all 16 restored count rasters: 16/16 exact matches, zero mismatches. No scene errors or hash mismatches have been recorded in the completed groups.
- Live per-group progress is written to `outputs/reports/modis_codab_winter_count_recovery_progress.json`. Do not interpret the remaining 36 as completed until their records appear there.


## Final recovery verification ? 2026-12-14
- Final state: 48/48 `VALID_COUNT` rasters exist and match the historical 2026-11-28 SHA-256 inventory exactly. 47 were restored by the count-only recovery; `VALID_COUNT_2001-2002_h20v5.tif` already existed and was independently hash-verified in place.
- All 48 NDVI rasters also match the historical SHA-256 inventory exactly. The recovery script did not overwrite or modify any NDVI raster.
- Progress file: `outputs/reports/modis_codab_winter_count_recovery_progress.json` (48 records: 47 `restored_exact_historical_hash`, 1 `already_present_exact_historical_hash`).
- The older 16/48 checkpoint above is historical and is superseded by this final verification.


## Final count-layer recovery verification ? 2026-12-14
All 48 VALID_COUNT rasters and all 48 seasonal NDVI rasters were verified against the historical SHA-256 inventory. The recovery process completed without hash mismatches or failed records; one count raster was already present and was verified in place.
