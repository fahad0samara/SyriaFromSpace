# PostGIS spatial and temporal QA — 2026-12-11

- PostgreSQL/PostGIS instance verified at 127.0.0.1:55440; data directory is `%LOCALAPPDATA%\SyriaNationalPostGIS\data`.
- Core schemas present: `platform` (17 tables), `staging` (12 tables).
- Spatial sets: ADM0 1; ADM1 14; ADM2 62; ADM3 272; grid 294; reference points 266.
- Spatial geometries: 909 total, 0 null, 0 invalid.
- Grid/admin relationships: 2,112; 0 missing fractions; 0 fractions outside [0,1].
- Monthly intervals: 288; range 2001-01 to 2024-12; UTC month boundaries.
- Coverage records: 2,113 across dataset variants.
- CHIRPS: 288 months complete, 108/108 cells.
- TerraClimate ET0: 288 months complete, 108/108 cells.
- WaPOR: 4 components ×84 months complete, 294/294 cells.
- MOD16: 4 QA tiers ×84 months partial, 195–206 cells with non-null monthly ET depending on tier/time.
- WorldCover 2021: 108/108 cells.
- ESA CCI: separate ACTIVE/PASSIVE/COMBINED variants; source seasonality and spatial support differences retained.
- Raw fact rows in staging: 295,827. No rows yet in `platform.observation`.
