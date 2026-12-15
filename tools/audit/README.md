# Project audit utilities

This folder contains maintenance scripts for repository/data governance. It is intentionally separate from scientific analysis code in `src/`.

Run `./tools/audit/run_audit.ps1` from PowerShell (or open it directly). The workflow rebuilds the inventory, enriches source records, checks code and web references, builds dataset-to-script-to-product and web-asset lineage, writes the audit reports, and refreshes documentation in a final pass. It does not move or delete data.

- `build_product_lineage.py`: maps output products to candidate producer/consumer scripts and web page data/media assets.
- `build_dataset_source_details.py`: records source URLs/DOIs, licenses/terms, versions, periods, resolution, CRS and cadence for every registered dataset family. Unknowns stay explicit.
- `audit_text_encodings.py`: detects non-UTF-8 documents and replacement/control characters without modifying the files.
- `build_dataset_processing_graph.py`: creates file-level data provenance and dataset → script → output candidate links, joined to source details.
- `build_product_catalog_index.py`: creates the central index for all processed/output files with explicit uncertainty fields.

No tool in this folder stages Git changes, commits, pushes, deploys or uploads data.
- `build_governorate_raster_statistics.py` ? rebuilds governorate-level monthly CHIRPS daily-RNL cell distributions and seasonal MODIS NDVI distributions from canonical source arrays/rasters; writes audit CSVs and the unified app JSON.
