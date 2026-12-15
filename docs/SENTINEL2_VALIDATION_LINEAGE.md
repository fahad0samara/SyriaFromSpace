# Sentinel-2 validation source and product lineage

## Registered source

- Dataset ID: `sentinel2_l2a_mpc`.
- Provider: Microsoft Planetary Computer / Copernicus Sentinel-2.
- Collection: public STAC `sentinel-2-l2a`; source metadata is recorded in the two product metadata JSON files below.
- Raw Sentinel-2 granules are not archived in this repository. Scene item IDs, acquisition dates, MGRS tiles and selection metadata are retained in the output metadata.
- Source details and license/attribution follow-up: `catalog/dataset_source_details.csv`.

## Current product pipelines

### Top 10 representative-cell scale-up

- Builder: `src/build_syria_top10_sentinel2_seasonal.py`.
- Output directory: `outputs/sentinel2_validation_2024_25/scaleup_top10/`.
- Seasons: 2023-24 and 2024-25; phases: Autumn (Oct-Nov), Winter (Dec-Feb), Spring (Mar-Apr).
- Ten largest clusters; one actual member cell nearest each cluster centroid. This is representative-cell validation, not full-cluster coverage.
- Scene selection: best catalogue-cloud scene per phase among up to eight candidates, requiring at least 65% SCL-valid pixels in the sample window.
- Reflectance conversion uses each scene's BOA_ADD_OFFSET and BOA_QUANTIFICATION_VALUE.
- NDVI uses B08 and B04. SCL classes 0,1,3,7,8,9,10,11 are excluded; class 2 is retained.
- Seasonal statistic is the median of three phase-level spatial median NDVI values; it is not pixelwise compositing across differing UTM grid origins.

### Top 3 full-polygon validation

- Builder: `src/build_syria_top3_full_polygon_sentinel2.py`.
- Output directory: `outputs/sentinel2_validation_2024_25/full_polygon_top3/`.
- Clusters: Al-Hasakeh C017 (423 cells), Aleppo C002 (268 cells), Hama C003 (73 cells).
- Seasons: 2023-24 and 2024-25; Autumn, Winter and Spring phase windows.
- Scene selection: lowest catalogue-cloud scene among up to 12 candidates, requiring at least 60% valid SCL pixels inside the cluster polygon.
- Comparison: pixelwise NDVI difference for same MGRS tile and phase on a common 30 m grid, using intersecting valid pixels only. Seasonal raster is median of available phase deltas per pixel.
- Only matched tile-phase coverage is summarized. Phase dates are selected scenes, not full monthly composites.

## Deprecated products

`outputs/sentinel2_validation_2024_25/deprecated_uncorrected_offset/` contains outputs from the older uncorrected-offset workflow. They remain preserved for traceability but are marked `deprecated_do_not_use` in `catalog/products.csv`. Do not use them in current analysis.

## Interpretation limits

These are independent cross-sensor NDVI checks, not crop-yield estimates, confirmed crop failure, or causal proof. Differences may reflect phenology, land management, acquisition date and scene conditions. Sentinel-2 source granules are not locally archived, so reproducibility depends on retained STAC item IDs and the public collection remaining accessible.
