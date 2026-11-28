# Data policy

This project uses only publicly accessible, open datasets and software. No commercial satellite imagery, paid services, private datasets, or user-provided field datasets are required.

Every source must have an entry in the data inventory recording provider, product, spatial/temporal coverage, resolution, access method, license/terms, attribution, and known limitations.

Potential sources for evaluation (not yet acquired or validated):
- Landsat Collection 2 (USGS/NASA): long-term land observations.
- Sentinel-2 (Copernicus): optical observations, useful for recent vegetation mapping.
- MODIS vegetation products (NASA): consistent time-series products at coarser spatial resolution.
- CHIRPS precipitation: rainfall context.
- ERA5-Land: climate context where suitable.
- ESA WorldCover 2021 v200: acquired and used as a fixed 2021 land-cover reference for stratifying MODIS NDVI; not a historical transition series.
- Copernicus DEM or other openly licensed elevation data if terrain context is needed.
- Open administrative boundaries, with source and license reviewed.

Do not publish raw datasets unless their terms permit redistribution. Prefer scripts, source links, metadata, and derived outputs whose sharing terms are verified.


Acquired and validated boundary source for subnational analysis:
- HDX/OCHA Syria COD-AB v02 (CC BY 3.0 IGO), with ADM0/ADM1 retained from the same source package and ADM2/ADM3 used for parent-child topology QA. See `docs/GOVERNORATE_ANALYSIS.md`.
