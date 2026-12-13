# WaPOR v3 Syria National Archive Completion & QA — v1.29

Date: 2026-12-11  
Status: **COMPLETE — national clipped archive and API integration verified**

## Scope

Four FAO WaPOR v3 Level 2 dekadal mapsets were clipped to the exact OCHA COD-AB Syria Admin0 polygon for 2018-01-01 through 2024-12-21. The result is a national derivative archive, not a local copy of the original global COGs. Original global COGs are accessed remotely using HTTP range requests; source URLs, provider timestamps/size metadata, boundary/script inputs, output checksums and run lineage are recorded.

## Archive totals

| Component | Mapset | Scenes | Raw dtype | NoData | Scale | Unit | Local bytes | Display max |
|---|---|---:|---|---:|---:|---|---:|---:|
| AETI | L2-AETI-D | 252 | int16 | -9999.0 | 0.1 | mm/day | 1,343,090,118 | 6.0 |
| E | L2-E-D | 252 | uint8 | 255.0 | 0.1 | mm/day | 609,287,306 | 6.0 |
| I | L2-I-D | 252 | uint8 | 255.0 | 0.1 | mm/day | 65,461,614 | 1.5 |
| T | L2-T-D | 252 | uint8 | 255.0 | 0.1 | mm/day | 768,833,406 | 6.0 |

**Total:** 1,008 national GeoTIFF scenes; 2,786,672,444 bytes (2.787 GB decimal); 1,008 unique output SHA-256 hashes.

## File integrity and spatial QA

- Four component inventories each contain exactly 252 JSON manifests and 252 GeoTIFFs.
- All 1,008 output files were re-hashed from disk; every SHA-256 matches its manifest.
- All file sizes match their manifests; no missing raster outputs.
- Each component has 252 unique dekadal temporal starts spanning the full 2018–2024 catalog period.
- All rasters are EPSG:4326, 6,925 × 5,130 pixels, with the same national output grid.
- AETI retains Int16 with NoData -9999; E/I/T retain UInt8 with NoData 255.
- All components retain raw source values, scale 0.1, offset 0, unit mm/day. Scaling is applied only in map rendering/analysis, not destructively to the source-derived GeoTIFF.
- The E/I/T data types and NoData values were checked against each source manifest; no forced Int16 conversion was applied.
- Fixed display stretches for cross-date viewing: AETI 0–6, E 0–6, I 0–1.5, T 0–6 mm/day. Values above each display maximum saturate in the rendered map; source rasters remain unchanged.

## PostGIS lineage QA

For each of the four batch pipelines:
- 252 succeeded processing runs.
- 252 distinct registered intermediate source assets.
- 252 unique local SHA-256 hashes; zero null hashes.
- 1,008 processing_run_io records: 756 inputs (three per scene: remote source COG reference, OCHA boundary, processing script) and 252 outputs (national GeoTIFF).

Across all four pipelines: 1,008 successful runs, 1,008 hashed assets and 4,032 processing I/O records. These are national clipped derivatives. The remote global COG input is not claimed to have a locally computed checksum.

## API and map integration

API process restarted successfully; /api/health returned HTTP 200. New component-aware routes:
- GET /api/wapor/scenes?component=AETI|E|I|T
- GET /api/wapor/info?component=E&date=YYYY-MM-DD
- GET /api/wapor/image?component=E&date=YYYY-MM-DD

Legacy AETI routes remain available: /api/wapor/aeti/scenes, /api/wapor/aeti/info, /api/wapor/aeti/image.

Endpoint tests returned 252 scenes for each component. Info and PNG image requests for E/I/T returned HTTP 200; E test PNG was 335,122 bytes. The legacy AETI scene endpoint also returned 252 scenes. Frontend inline JavaScript passed node --check; the HTML contains the new component selector and component-aware routes. UI is served at http://127.0.0.1:8009/; API remains bound to 127.0.0.1:8008 only.

## Governance and remaining gaps

- All 1,008 new WaPOR assets are classified as intermediate, correctly distinguishing national clips from original global source COGs.
- Source manifests and output SHA-256 values are retained locally. No provider-side source checksum is asserted for the remotely ranged COGs.
- Dataset-level license/citation/landing-page/release documentation still requires formal registration/verification; this archive completion does not close those governance gaps.
- No public exposure of the API/database is enabled; services remain localhost-only.

## Reproducibility artifacts

- wapor_v3_syria_national_archive_inventory_v1.json and .csv
- wapor_aeti_syria_archive_inventory_v1.json and .csv
- wapor_e_syria_archive_inventory_v1.json and .csv
- wapor_i_syria_archive_inventory_v1.json and .csv
- wapor_t_syria_archive_inventory_v1.json and .csv
- wapor_archive_integrity_audit.py
- build_wapor_component_inventories.py
- patch_wapor_component_api_v1_29.py
- patch_wapor_component_ui_v1_29.py


## Browser-level UI acceptance

- Headless Chrome opened the UI through the E-component deep link and confirmed the selected component was E with 252 dates and a rendered map layer.
- The test then switched through I, T and AETI. Each selector returned 252 dates and each selected scene (2024-07-21) rendered the MapLibre raster layer successfully.
- Metadata/legend ranges were confirmed: E 0–6, I 0–1.5, T 0–6, AETI 0–6 mm/day. No JavaScript page errors were recorded.
- Screenshot: reports/wapor_components_ui_v1_29_I.png. Structured result: reports/wapor_components_browser_qa_v1_29.json.
