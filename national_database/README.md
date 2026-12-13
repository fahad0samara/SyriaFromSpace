# Syria National Environmental & Geospatial Database

A reproducible, local-first national geospatial data platform for Syria, developed as a companion workstream within **Syria From Space**.

## Current release snapshot

- WaPOR v3 L2 dekadal national archive: 1,008 national-clipped GeoTIFFs (AETI, E, I, T; 252 dates per component; 2018–2024).
- WaPOR monthly derivatives: 336 GeoTIFFs (84 months × 4 components), derived from dekadal daily rates using actual dekad durations. These are SFS-derived monthly products, not official FAO monthly mapsets.
- Administrative zonal statistics: 116,928 rows in PostGIS across 14 ADM1, 62 ADM2 and 272 ADM3 units; 84 months and four components.
- MapLibre interface: monthly/dekadal raster overlays, administrative choropleths, fixed temporal classes, administrative time series, anomaly maps, timeline and CSV export.
- Provenance: source assets, SHA-256 hashes, processing runs and input/output lineage are registered in PostGIS.
- Latest implementation milestone: v1.39 national administrative anomaly-area summary.

The machine-readable catalogs in `data/catalog/` are metadata and compact time-series exports. They do **not** contain the 4.6 GB raster archive or the PostgreSQL data directory.

## Repository vs. data storage

GitHub stores source code, SQL schemas/migrations, documentation, compact inventories, checksums and QA reports. Large raster data, PostgreSQL's data directory, local credentials, runtime logs and generated cache files are intentionally excluded from Git.

The working raster archive and PostgreSQL cluster currently remain on the development workstation. Their exact locations and backup status are recorded in `docs/DATA_STORAGE_AND_RECOVERY.md`. Do not delete the original working folders until a verified independent backup and restore test exist.

## Quick start (Windows)

1. Install PostgreSQL 17 with PostGIS 3.x, Python 3.11+ and the GDAL/Rasterio-compatible environment.
2. Create/restore the database and apply the SQL files in `architecture_v1_0/` in the documented order. The current development database is local-only; do not expose it to the public internet.
3. Restore the WaPOR inventory catalogs to `data/catalog/` and the raster archive folders beneath a local raster root.
4. Configure environment variables in the current PowerShell session:

```powershell
$env:SFS_PSQL_EXE = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
$env:SFS_PGHOST = "127.0.0.1"
$env:SFS_PGPORT = "55440"
$env:SFS_PGDATABASE = "syria_national_dev"
$env:SFS_PGUSER = "syria_api_readonly"
$env:SFS_WAPOR_INVENTORY_DIR = (Join-Path $PWD "national_database\data\catalog")
$env:SFS_WAPOR_ASSET_ROOT = "D:\SyriaNationalData\wapor_reports"
```

5. Run:

```powershell
.\national_database\api\start_local.ps1
```

The API and static UI bind to loopback by default (127.0.0.1:8008 and 127.0.0.1:8009). The API expects the database role and schema to exist. WaPOR raster routes additionally require the external raster archive.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `SFS_PSQL_EXE` | PostgreSQL 17 Windows psql path | psql executable |
| `SFS_PGHOST` | 127.0.0.1 | Database host |
| `SFS_PGPORT` | 55440 | Development database port |
| `SFS_PGDATABASE` | syria_national_dev | Database name |
| `SFS_PGUSER` | syria_api_readonly | Read-only API role |
| `SFS_WAPOR_INVENTORY_DIR` | national_database/data/catalog | Compact JSON/CSV catalogs |
| `SFS_WAPOR_ASSET_ROOT` | national_database/data/rasters | Parent of WaPOR archive folders |
| `SFS_API_HOST` | 127.0.0.1 | API bind address (keep loopback for local development) |
| `SFS_API_PORT` | 8008 | API port |
| `SFS_UI_PORT` | 8009 | Static UI port |
| `SFS_PYTHON` | repository .venv Python | Python executable |

## Data model and provenance

- `architecture_v1_0/`: platform architecture, ERD, data dictionary, catalog registry, PostGIS schema and migrations.
- `api/`: local read-only API and MapLibre interface.
- `processing/`: reusable WaPOR acquisition, clipping, monthly aggregation, zonal-statistics, inventory and registration workflows.
- `data/catalog/`: portable inventories, metadata and monthly national CSV summaries.
- `docs/`: QA reports, provenance gaps and implementation readiness.

All WaPOR national GeoTIFFs are clipped derivatives of official global FAO COG inputs; they are registered as intermediate assets. The original global COGs are not stored in full locally. SHA-256 values in the inventories identify local derivatives, not provider-issued checksums.

## Scientific interpretation and limitations

- Monthly WaPOR layers are derived from dekadal rates and are not official FAO monthly products.
- The 2018–2024 baseline is short. Leave-one-year-out same-calendar-month anomalies are descriptive, not significance tests or formal drought declarations.
- The v1.39 national area summary classifies ADM3 units by their zonal-mean anomaly and weights each unit by valid WaPOR support area. It is **not** a pixel-level anomaly-area fraction.
- Component I is zero-inflated; use absolute anomaly (mm/month), not a misleading standardized score.
- Coverage and missing support remain explicit; no missing observations are silently filled.
- No independent in-country ET, discharge, reservoir-operation or groundwater observations are available for full validation.

See the individual QA reports in `docs/` and the source-provenance gap report for further detail.

## Integrity

`BUNDLE_SHA256SUMS.txt` contains SHA-256 hashes for the files in this Git-tracked source-and-metadata bundle. It does not hash the excluded raster archive or PostgreSQL cluster; those have separate local inventories and require an independent backup.

## License

Platform code and documentation follow the parent repository's MIT License unless a file or upstream data source specifies otherwise. Third-party datasets retain their own attribution and use terms.
