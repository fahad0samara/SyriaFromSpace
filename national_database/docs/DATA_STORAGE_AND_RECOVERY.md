# Data storage and recovery register

Audit date: 2026-12-13 (updated after persistent relocation)

## Canonical working data locations

- **Persistent national database workspace:** `C:\Users\fahad\AppData\Local\SyriaNationalData\national_database_v0_1`
- **Compatibility junction:** the previous TEMP path `C:\Users\fahad\AppData\Local\Temp\sfs_chirps3_pentad_validation\esa_cci_soil_moisture_syria_national_2001_2024\national_database_v0_1` is now a Windows directory junction to the persistent folder. Existing scripts, database asset URIs and the current API continue to resolve through this junction.
- PostgreSQL/PostGIS data directory: `C:\Users\fahad\AppData\Local\SyriaNationalPostGIS\data`
- Database: `127.0.0.1:55440/syria_national_dev`
- Repository: `C:\Users\fahad\Developer\SyriaFromSpace`
- Local API/UI: `127.0.0.1:8008` and `127.0.0.1:8009`

The 4.568 GB workspace was moved within the same C: volume (not duplicated), then the old path was replaced with a junction. This protects the working files from routine TEMP cleanup while preserving existing absolute references. It is a relocation, **not an independent backup**.

## Inventory summary

| Asset group | Observed size / count | Status |
|---|---:|---|
| Persistent national_database_v0_1 workspace | ~4.568 GB | Relocated from TEMP; still one local copy |
| WaPOR reports and archives | ~4.365 GB | Includes raster archive folders below |
| WaPOR dekadal archive | 1,008 rasters | AETI/E/I/T; 252 per component |
| WaPOR monthly derivatives | 336 rasters | 84 per component; derived products |
| WaPOR administrative statistics | 116,928 rows | PostGIS table platform.wapor_admin_monthly_stats |
| PostgreSQL data directory | ~1.335 GB | Active local database cluster |
| SQLite prototype | ~50.18 MB | Separate prototype file in persistent workspace |
| Git-tracked release bundle | 71 Git commit files; ~4.4 MB | Source, SQL, metadata, QA and compact CSVs only |

The raster folders under reports were approximately: monthly archive 1.709 GB; dekadal AETI 1.252 GB; T 0.717 GB; E 0.569 GB; I 0.062 GB. The remaining reports subfolders contain pilot scenes, zonal outputs, QA and intermediate files. These are workstation measurements, not a provider archive-size guarantee.

## What GitHub contains

Commit `ed57376` on `main` contains source code, SQL schemas/migrations, documentation, compact inventories, checksums and QA reports. It deliberately excludes all GeoTIFF archives, the live PostgreSQL data directory, the SQLite prototype, original boundary archives, local credentials, runtime logs and local backups.

## Backup status and required action

At the time of this audit, the C: drive had about 48 MB free after the Git commit. A full PostgreSQL dump or a second copy of the raster archive cannot safely be created on that volume. No independent external backup or restore test has yet been verified.

**Do not delete the persistent workspace or PostgreSQL data directory.** The current data remains the only verified working copy. Before any cleanup or migration:

1. Attach or provision a separate storage volume with sufficient capacity (recommended at least 15 GB free for a first complete backup, plus room for future growth).
2. Create a PostgreSQL custom-format dump using `pg_dump -Fc` and record its SHA-256.
3. Copy the WaPOR raster archives and manifests to the separate volume; verify every file against the existing SHA-256 inventories.
4. Copy the SQLite prototype and administrative boundary source package.
5. Restore the PostgreSQL dump into a separate test database and verify row counts, PostGIS extension, constraints and key API queries.
6. Only after successful restore verification, consider removing any duplicate or temporary files.

## Security

The API and database are development-only and bind to loopback. Do not expose port 8008, 8009 or 55440 publicly. Do not commit credentials, PostgreSQL data files, `.env` files, connection strings containing passwords, or local runtime logs.
