# Method notes — vegetation monitoring design

## Candidate data architecture
- MODIS MOD13Q1.061: 16-day, 250 m NDVI/EVI, pixel-level quality fields; long-record national vegetation dynamics.
- Sentinel-2 L2A: 10 m red/NIR and Scene Classification Layer; regional spatial detail and recent cross-checks.
- Landsat Collection 2 Level-2: independent medium-resolution long-term comparison, subject to sensor harmonization and QA.
- CHIRPS precipitation: rainfall context, not a causal attribution dataset by itself.

## Core analysis design
1. Build a stable Syria AOI and projected equal-area measurement frame.
2. Define comparable seasonal windows; use pixel QA, not scene cloud metadata alone.
3. Derive per-pixel seasonal medians and valid-observation counts.
4. Build pixel-wise multi-year seasonal baseline and anomaly series.
5. Report valid-pixel fraction and temporal sampling alongside each map/statistic.
6. Stratify regional summaries only after a documented regionalization layer is selected.
7. Keep rainfall relationships descriptive unless confounding, lag, and uncertainty are handled explicitly.

## Important cautions
- Catalogue scene count is not area coverage, observation count per pixel, or cloud-free coverage.
- Bounding-box union coverage is an upper-bound geometric screening metric, not valid raster coverage.
- MODIS 250 m is suitable for national/regional patterns, not field boundaries or parcel-level decisions.
- Sensor transitions, land/water masking, snow, terrain, and urban/bare-soil backgrounds affect NDVI interpretation.
- The 2025 record may be incomplete depending on product ingestion and date of access.
