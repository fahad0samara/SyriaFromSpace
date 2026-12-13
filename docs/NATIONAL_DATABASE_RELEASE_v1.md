# National environmental database — repository release v1

Date: 2026-12-13

This release promotes the previously isolated national database implementation into the SyriaFromSpace repository as a source-and-metadata package. It does not claim that the large raster archive or live PostgreSQL cluster have been uploaded to GitHub.

## Promoted
- Local API and MapLibre UI, with workstation-specific TEMP paths removed from the committed API configuration and environment-variable overrides added.
- Architecture, ERD, data dictionary, PostGIS schema and migrations.
- Reusable WaPOR acquisition, clipping, monthly aggregation, national-series, administrative zonal-statistics and registration scripts.
- Selected QA reports through v1.39, provenance-gap report and compact metadata catalogs.
- Four monthly national series and temporal choropleth reference data.
- SHA-256 manifest for the committed bundle.

## Not promoted
- 1,008 dekadal and 336 monthly WaPOR GeoTIFFs.
- PostgreSQL data directory and live database files.
- SQLite prototype and original OCHA boundary archive.
- Temporary logs, browser captures, backups, caches and one-off debugging scripts.

These remain in the local working data locations listed in `national_database/docs/DATA_STORAGE_AND_RECOVERY.md`. A separate storage volume and verified restore are required before moving or deleting them.

## Working-tree hygiene
The parent repository already contained unrelated modified and untracked files at the start of this release. They were deliberately not staged or committed. Only the new `national_database/` bundle, the root README addition, `.gitignore` additions and this release note are intended for this release commit.
