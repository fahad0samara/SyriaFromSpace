# National database migration QA — 2026-12-11

PostgreSQL 17.9 / PostGIS 3.7.0 / local development database.

- Processing run: SFS_NATIONAL_FACT_MIGRATION_20261211_V1 — succeeded.
- Central observation rows after core + WorldCover migrations: 480,702 (479,838 core + 864 WorldCover).
- Source fact rows migrated: 295,719.
- Missing numeric observations retained: 29,937 (MOD16 QA-tier records only).
- Duplicate observation grains: 0.
- Observations without spatial-unit links: 0.
- Valid-area fractions outside [0,1]: 0.
- Source staging tables remain available and unchanged.
- WorldCover source rows: 108; migrated to 864 observations across six class fractions and two derived indicators.

The migration is an ETL success, not independent validation of satellite products or administrative boundaries.

WorldCover extension completed: 108 source rows → 864 observations across six class-specific fractions and two derived indicators. Generic legacy class-fraction indicator is not used for new records.
