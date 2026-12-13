# Repository and local asset audit

Audit date: 2026-12-13

## GitHub release status

- Repository: `fahad0samara/SyriaFromSpace`
- Branch: `main`
- Remote: `origin`
- Latest pushed commit: `0c1997a` — Document persistent national data storage
- Previous release commit: `ed57376` — Add national environmental geospatial database package
- Both commits were pushed successfully; local `main` matched `origin/main` after push.
- The national database source-and-metadata package contains 71 committed files. Its own bundle checksum manifest covers 67 package files.
- API Python compilation and UI JavaScript syntax checks passed. The portable API was started on a separate test port and returned successful health, dekadal, monthly, national-series, ADM1-series and national-anomaly-area responses. The normal local services were then restarted and checked again.

## National database assets

The national database workspace was moved from the TEMP directory to:

`C:\Users\fahad\AppData\Local\SyriaNationalData\national_database_v0_1`

The former TEMP path is now a directory junction to this persistent location, preserving existing absolute paths used by scripts, inventories and PostGIS lineage. The move was within the same C: volume and did not create a second copy.

- Workspace size: approximately 4.568 GB.
- WaPOR dekadal GeoTIFFs: 1,008 total (252 each for AETI, E, I, T).
- WaPOR monthly GeoTIFF derivatives: 336 total (84 each for AETI, E, I, T).
- PostGIS database size: approximately 576 MB.
- PostgreSQL data directory: approximately 1.335 GB.
- `platform.observation`: 480,702 rows.
- `platform.source_asset`: 1,387 rows.
- `platform.processing_run`: 1,352 rows.
- `platform.processing_run_io`: 6,087 rows.
- `platform.wapor_admin_monthly_stats`: 116,928 rows.
- WaPOR v3 L2 source assets (version_id 6): 1,353; all 1,353 have SHA-256 values.
- Local API/UI: `127.0.0.1:8008` and `127.0.0.1:8009`; API health and key endpoints returned successfully after relocation.

The monthly WaPOR layers are derived from dekadal products, not official FAO monthly mapsets. The v1.39 national anomaly-area statistic classifies ADM3 units by their zonal-mean anomaly; it is not a pixel-level anomaly-area fraction.

## Existing repository worktree outside the national database release

At the time of this audit, the repository had 400 untracked files totalling 467,459,231 bytes (467.46 MB). A SHA-256 inventory was generated:

- [Local untracked asset inventory CSV](LOCAL_UNTRACKED_ASSET_INVENTORY_2026-12-13.csv)
- [Local untracked asset inventory summary JSON](LOCAL_UNTRACKED_ASSET_INVENTORY_2026-12-13.json)

The inventory snapshot breaks down as follows:

| Group | Files | Size |
|---|---:|---:|
| `data/` | 333 | 437.06 MB |
| `outputs/` | 23 | 30.29 MB |
| `src/` | 10 | 0.05 MB |
| Root-level helper/code files | 34 | 0.05 MB |
| **Total** | **400** | **467.46 MB** |

By file type, the largest local groups are 199 GeoTIFFs (238.45 MB), two NumPy arrays (157.65 MB), 42 CSV files (57.57 MB), 31 PNGs (12.47 MB), 2 GeoParquet files (0.78 MB), 80 JSON files and 43 Python scripts.

These files were not automatically added to GitHub. The untracked set mixes source code, diagnostic outputs, raster datasets, caches and intermediate data. It requires a separate scientific/release review before staging; pushing all of it would mix workstreams and place large binary research data in ordinary Git history. The CSV records each path, byte size, file type and SHA-256 so the local assets can be identified and checked later.

One tracked file was already modified before this audit: `web/climate-intelligence.html` (a favicon link removal). It was left untouched. The other untracked research files were also left in place and not deleted.

## Backup and storage warning

The persistent national workspace and the 467 MB of repository-local untracked assets are still local files, not a second backup. The PostgreSQL cluster is live and no independent `pg_dump` backup or restore test has been completed.

The C: drive had approximately 23 MB free at the end of the audit. Do not attempt to duplicate the multi-gigabyte workspace or database on C:. Provision a separate drive or external storage first, then make and verify a full raster + PostgreSQL backup. Do not delete the persistent workspace, database cluster, or untracked assets.

## Release boundary

This audit deliberately separates:
1. GitHub-managed source, SQL, documentation, compact catalogs and QA.
2. Persistent local WaPOR rasters and PostGIS database.
3. Other local CHIRPS, DEM, MODIS/LST analysis data and worktree artifacts awaiting their own release review.

No unrelated worktree files were staged or overwritten by the national database commits.
