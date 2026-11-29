# Master Data Audit — Syria From Space

Generated: 2026-11-29 13:20 UTC

## Scope and interpretation

This is a filesystem and repository inventory, not a scientific validation certificate. File presence, checksums, and passing software tests do not establish geophysical accuracy or field validity.
Files larger than 512 MiB are listed but not hashed by this run; smaller files have SHA-256 checksums. The inventory includes files under data/, outputs/, docs/, src/, tests/, and web/. The inventory CSV, its summary JSON, and this generated audit document are excluded to avoid self-referential checksums.

## Inventory summary

| Area | Files | Size (MiB) |
|---|---:|---:|
| data/ | 1632 | 3013.56 |
| outputs/ | 176 | 119.42 |
| docs/ | 37 | 0.15 |
| src/ | 82 | 0.42 |
| tests/ | 12 | 0.02 |
| web/ | 65 | 28.18 |

Total inventoried files: **2004**

Detailed inventory: outputs/reports/master_data_inventory.csv

## Repository state at audit time

Git status entries: **30**. Existing modified/untracked files are preserved and are not altered by this inventory.

## Scientific readiness boundaries

- CHIRPS and MODIS products are remote-sensing/gridded estimates; their use does not substitute for local station or field validation.
- NDVI is a vegetation greenness proxy, not crop yield or direct agricultural loss.
- MODIS LST is land-surface skin temperature, not 2 m air temperature.
- Missing observations and QA-screened coverage must remain visible; do not interpolate or silently fill unless a documented sensitivity method explicitly requires it.
- Correlations and anomaly classes are descriptive; they do not establish causality or independently verified drought impacts.
- Runoff, streamflow, reservoir operations, groundwater storage, and a complete validated water balance remain outside the demonstrated evidence base.

## Raster structural audit

A separate rasterio metadata scan examined **1,546 GeoTIFFs** under data/. All 1,546 opened successfully; there were no unreadable files or basic metadata warnings. The files contain one band each. Two CRS families were present: MODIS sinusoidal grids and CHIRPS geographic grids (EPSG:4326), consistent with separate product grids rather than a single shared raster grid. Nodata values were 0 for count/validity and categorical WorldCover products and -9999 for continuous-value products in the inspected inventory; interpretation remains product-specific. Within each product folder, transforms were consistent by tile/grid (two MODIS tile grids where applicable and one CHIRPS grid per folder).

Detailed raster manifest: outputs/reports/raster_metadata_audit.csv. Summary: outputs/reports/raster_metadata_audit_summary.json.

This check verifies file readability and metadata structure only; it does not read and validate every pixel, prove grid alignment across all time steps, or establish physical accuracy.

## Pixel-value screening

A full-band screening scan covered 1,546 GeoTIFFs under data/processed/ and approximately 2.344 billion valid pixels. Its CSV/JSON outputs are retained as a pre-MODIS-correction baseline. A dedicated post-rebuild MODIS temporal-weight audit subsequently checked all 336 VALID_DAYS rasters: maximum 31.0 days, zero over-month pixels, and no missing or unexpected month/tile pairs. See outputs/reports/modis_monthly_temporal_weight_audit.csv and its summary JSON. The full-band screening flagged unusually high local CHIRPS v3 monthly/seasonal values in western coastal and mountainous Syria. A source COG check matched the local clipped pixel, while nearby CERRA, ERA5, ECMWF IFS, NASA POWER MERRA-2, and targeted GPM IMERG Final V07B estimates were substantially lower; this is an unresolved cross-product discrepancy, not a finding of corruption. GPM comparison and CHC station-source diagnostics are now documented. The station-use lists indicate sparse local support around the three sampled maxima; independent local gauge validation remains open. See docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md and docs/RASTER_PIXEL_VALUE_AUDIT.md.

## Required next audit layers

1. Source-level catalog: provider, exact product/version, DOI/URL, access date, license, attribution, spatial and temporal resolution.
2. Raster QA: CRS, transform, dimensions, nodata, scale/offset, valid-pixel fraction, QA-bit policy, date continuity, and spatial alignment.
3. Tabular QA: schema, units, keys, duplicate rows, nulls, physical bounds, and aggregation definitions.
4. Analysis lineage: script/configuration, inputs, outputs, parameters, and source-to-map traceability.
5. Independent validation: compare only like quantities and periods; report bias, MAE/RMSE/correlation where reference observations exist, and explicitly state when they do not.
6. Release QA: clean-environment rebuild, automated tests, link/resource checks, accessibility and mobile checks, and immutable release tag.

## Deployment assembly check

The GitHub Pages assembly workflow was reproduced locally after the monthly asset refresh and its 11 HTML pages were scanned: **137 local references, zero missing files**. This validates the workflow assembly paths at audit time, not external CDN availability or every browser interaction.

## Automated test status

The repository unittest suite passed: **47 tests, 0 failures** (Python unittest discovery on 2026-11-29). Python dependency health check: **no broken requirements**. Git whitespace check (`git diff --check`): clean. These checks establish software-level consistency only; they do not establish geophysical accuracy or field validation.
