# Winter imagery inventory audit

- Polygon-intersect STAC inventory rows: 19,184.
- Seasonal windows: 10 (2015-2016 through 2024-2025).
- Sentinel-2 L2A rows: 15,354; Landsat C2 L2 rows: 3,830.
- Catalogue metadata cloud percentage is not a pixel-level cloud mask. Scene-level cloud percentages are approximate and require pixel QA screening in actual analysis.
- Inventory is a candidate-scene catalogue, not a unique coverage count; multiple tiles, overlapping acquisitions, and tile duplication are expected.
- Coverage, temporal sampling, and cloud QA still require raster/pixel-level analysis.

Summary tables: `winter_inventory_summary.csv` and `.json`.
