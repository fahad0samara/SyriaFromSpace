# Unified raster overlays ? 14 December 2026

## Delivered
- 24 seasonal MODIS winter NDVI national raster overlays (2001?02 through 2024?25).
- 168 monthly CHIRPS v3 daily-RNL total overlays (Oct 2001?Apr 2025; only months actually present in the wet-season series).
- 24 CHIRPS wet-season total overlays (October?April).
- All generated overlays are transparent PNGs in EPSG:4326 display bounds; source rasters/arrays were not modified.
- Total generated PNGs: 216; total overlay package size: 11.24 MB.

## Method and interpretation
- MODIS: mosaic the two native Sinusoidal tiles per season; reproject for display; transparent pixels where `VALID_COUNT < 1` or NDVI is NoData. NDVI display range is 0?1.
- CHIRPS: sum daily precipitation values by calendar month or October?April wet season, retaining the native 0.05-degree cell grid; transparent outside the Syria grid-cell mask. Seasonal color range is 0?800 mm; monthly color range is 0?60 mm.
- CHIRPS daily timing is ERA5-based disaggregation of pentadal CHIRPS totals. It is not independent daily gauge observation or daily gauge validation.
- Governorate selection emphasizes the selected boundary and updates the linked indicator profile; the raster itself remains national coverage and is not clipped to a governorate.
- Monthly climate view adds the selected month CHIRPS grid underneath the monthly event outline layer.
- Main map rainfall and vegetation themes use seasonal CHIRPS and seasonal MODIS NDVI grids respectively.

## Inputs
- `data/external/chirps_v3_daily_rnl_syria/daily_precipitation_mm.npy`
- `data/external/chirps_v3_daily_rnl_syria/daily_dates.csv`
- `data/external/chirps_v3_daily_rnl_syria/grid_cells.csv`
- `data/processed/modis_codab_winter/NDVI_*.tif` and `VALID_COUNT_*.tif` (48 each).

## Rebuild and integrity
- Rebuild: `python tools/audit/build_unified_raster_overlays.py`
- SHA-256 inventory: `web/assets/unified/rasters/checksums.csv` (generated PNGs and all direct source raster/array inputs).
- Manifest: `web/assets/unified/rasters/manifest.json`.
- Headless Edge visual QA: rainfall seasonal raster rendered; changing the main theme to vegetation loaded the matching 2024?25 NDVI raster; changing the extended explorer to monthly climate and selecting 2025-04 loaded `chirps_month_2025-04.png`; KPI cards and Plotly chart populated. Screenshot: `outputs/reports/unified_raster_overlay_qa.png`.
- This is a web-display derivative, not a replacement for source scientific rasters.

## Governorate-specific raster clipping ? completed

- Seasonal CHIRPS and MODIS NDVI layers in the main map are now clipped client-side to the selected governorate geometry using a transparent canvas mask; selecting all Syria restores the full national raster. No per-governorate raster copies are generated.
- Monthly CHIRPS in the extended monthly explorer uses the same governorate mask. Switching away from monthly climate removes its raster layer; request tokens prevent an older asynchronous mask from replacing a newer selection.
- Selecting a governorate from the selector or map zooms to its boundary; reset/all-Syria returns to the national extent.
- Edge QA selected Al-Hasakeh (SY08): the resulting raster was a masked PNG; alpha inspection counted 957 non-transparent and 12,543 transparent pixels (92.91% transparent in the full Syria raster canvas). Monthly CHIRPS for April 2025 also rendered as a masked PNG for the same governorate.
- Screenshot: `outputs/reports/unified_governorate_clipped_raster_qa.png`.
- Limitation: governorate clipping is a display mask, not a new scientific raster or a recalculation of governorate statistics. The source grid remains at its original resolution; visual upscaling by the browser does not increase spatial detail.
