# WaPOR v3 L2 AETI-D — Syria National Archive Completion QA v1

**Date:** 2026-12-11  
**Status:** COMPLETE — 252/252 dekadal scenes acquired as Syria Admin0 clipped derivatives and registered in PostGIS.  
**Dataset:** FAO WaPOR v3 Level 2, L2-AETI-D, dekadal actual evapotranspiration and interception.

## 1. Coverage and archive

- Catalog scenes selected for 2018-01-01 through 2024-12-31: **252**.
- Local national clipped GeoTIFFs: **252**.
- Per-scene JSON manifests: **252**.
- Unique temporal start dates: **252**; duplicates: **0**.
- Temporal range: **2018-01-01 to 2024-12-21** (36 dekads per calendar year).
- Total GeoTIFF size: **1,343,090,118 bytes** (1.343 GB decimal; approximately 1.251 GiB).
- Unique local SHA-256 values: **252/252**.
- Independent inventory builder re-hashed every GeoTIFF and checked file size against its manifest: **0 mismatches**.

## 2. Raster specification

| Property | Verified value |
|---|---|
| CRS | EPSG:4326 |
| Width × height | 6,925 × 5,130 |
| Data type | Int16 |
| NoData | -9999 |
| Scale factor | 0.1 |
| Offset | 0 |
| Unit in source metadata | mm/day |
| Raw stored values | Preserved; no pre-scaling |
| Valid pixels per scene | 19,413,328 |
| Boundary | OCHA COD-AB Syria Admin0 GeoJSON |
| Boundary SHA-256 | 6ca86a38e2cd2574cdb3c3ebcae4b73f0bac18670e93d6cab2fd6cc57a6ef924 |

The identical grid and valid-pixel count across scenes reflect the fixed Syria polygon mask and common source grid. The scale factor must be applied during analysis; do not treat stored raw integers as mm/day.

## 3. PostGIS lineage

- platform.processing_run: **252** AETI batch runs; all **252 succeeded**, none failed.
- platform.source_asset: **252** assets linked to those runs; all role intermediate; all have SHA-256.
- platform.processing_run_io: **1,008** records:
  - 252 remote FAO global COG input references;
  - 252 OCHA boundary input records;
  - 252 local processing-script input records;
  - 252 national GeoTIFF output records.
- 756 local input/output records carry SHA-256. The 252 remote COG references intentionally have no local SHA-256 because the global COGs were not downloaded as complete files; the national clips were read using HTTP range requests.
- Output asset SHA-256 matches the corresponding processing_run_io output SHA-256 for all 252 runs.
- Duplicate output URIs: 0. Duplicate output hashes: 0. Duplicate scene dates: 0.
- All runs are associated with version_id=6 (FAO_WAPOR_V3_L2, v3-L2).

## 4. Code provenance caveat

Two batch-script fingerprints are present in the 252 run records:

- 7387afb5fe75cbc6c6fba4fbf7d41dc9937226df90a50f1478aff83ab0e2eaf5: 36 runs, 2018-01-01 through 2018-12-21.
- 8528140d4b989fbf5f02b9b1104c0b2256fc730176e729591b76f1537e549370: 216 runs, 2019-01-01 through 2024-12-21; this matches the final retained wapor_v3_aeti_batch.py.

Both run groups completed successfully and passed the same recorded output/raster validations. The earlier script revision was not retained as a separate source file; its fingerprint remains recorded in lineage. This is a code-archiving limitation, not an output hash failure. Preserve the final script and its hash for all future runs.

## 5. API and governance

- API health: HTTP 200; PostgreSQL 17.9 and PostGIS 3.7.0.
- /api/provenance, /api/lineage, /api/governance: HTTP 200 after restart.
- WaPOR v3 L2 provenance total: 258 assets, all locally hashed and classified intermediate (this includes earlier pilot/monthly derivative assets in addition to the 252-scene archive).
- No original global WaPOR COG is stored locally as an original asset. The 252 files are national derivatives of official global COGs.
- Governance gaps remain: license, release date, and access date are not yet populated for WaPOR v3 L2. The FAO data-access documentation and landing page are registered, but a full bibliographic citation still needs verification.

## 6. Deliverables

- Batch runner: reports/wapor_v3_aeti_batch.py
- Reproducible inventory builder: reports/build_wapor_aeti_archive_inventory.py
- Per-scene GeoTIFFs and manifests: reports/wapor_v3_aeti_syria_archive/
- Complete JSON inventory: reports/wapor_aeti_syria_archive_inventory_v1.json
- Complete CSV inventory: reports/wapor_aeti_syria_archive_inventory_v1.csv
- Catalog snapshot and catalog CSV: reports/wapor_v3_aeti_syria_archive/catalog_and_progress/
- Database: syria_national_dev, PostgreSQL port 55440.
- Local map UI: http://127.0.0.1:8009/; API: http://127.0.0.1:8008/.

## 7. Scope boundary and next step

This completion applies to AETI-D only. The companion WaPOR dekadal products E, I, and T have not been acquired in this batch. The archive is not the global COG archive; it is a reproducible national clipped derivative archive. Next work should expose AETI temporal coverage and map/query access cleanly in the national platform, then assess E/I/T acquisition as a separate controlled phase. Do not claim independent ground-truth validation or calibration from this archive alone.


## 8. Map/API integration (v1.28)

The national map UI now exposes the AETI dekadal archive as an independent optional raster overlay.

- GET /api/wapor/aeti/scenes: returns the 252 dates and archive summary.
- GET /api/wapor/aeti/info?date=YYYY-MM-DD: returns the selected scene metadata and georeferenced image corners.
- GET /api/wapor/aeti/image?date=YYYY-MM-DD: returns a transparent PNG rendered from the stored GeoTIFF at 1,800 × 1,333 pixels. The fixed display stretch is 0–6 mm/day; values above 6 are saturated for visualization only. Original GeoTIFF values remain unchanged.
- UI controls: date selector, show layer, hide layer. The overlay is not automatically enabled, so the existing indicator map remains the default.
- Verified: scenes/info endpoints HTTP 200; image endpoint HTTP 200, image/png, valid PNG signature and 1,800 × 1,333 dimensions; unknown date returns HTTP 400; UI page HTTP 200; Python compile and JavaScript syntax checks passed.
- Alpha-channel check on a rendered scene: 45.05% transparent pixels and 54.95% valid pixels in the rectangular image extent, consistent with rendering a national polygon mask.
- Visual browser QA: headless Chrome screenshot for http://127.0.0.1:8009/?aeti=2024-07-21 confirms the overlay renders on the national map, the date selector is set, the legend is visible, and the underlying indicator grid is hidden while AETI is active. The date query parameter supports a local deep-link; ?aeti=1 opens the latest scene. Screenshot: reports/wapor_aeti_ui_v1_28_summer_clean.png.


## 9. Cloud preservation status (2026-12-15)
The 252 AETI-D national clipped GeoTIFFs and their sidecar manifests are preserved in the private Hugging Face dataset repository `samara12s/syria-national-environmental-database` under `reports/wapor_v3_aeti_syria_archive/`. This archive is part of the 1,344-file WaPOR cloud archive (AETI/E/I/T dekadal plus monthly derivatives). All 252 AETI TIFF paths and remote sizes match the catalog; all 252 sidecar manifests are present and their recorded output SHA-256/size match the local inventory. One scene (2018-01-D1) was independently reproduced from the official COG via HTTP range using the exact OCHA boundary; output bytes and SHA-256 matched. The local raster copies are currently absent; the HF private repository is the canonical cloud backup and selective restoration is available when required.
