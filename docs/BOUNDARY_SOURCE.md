# Boundary provenance

Initial outline boundary downloaded from Natural Earth Vector repository: https://github.com/nvkelso/natural-earth-vector (ne_10m_admin_0_countries.geojson), filtered to Syria. This is a generalized 1:10m cartographic boundary and should not be used for cadastral, legal, or fine-scale border claims. Repository provenance and license should be checked and cited in the release. Stored as data/external/syria_boundary.geojson.


## Licence verification (2026-11-27)
Natural Earth official terms state that all versions of Natural Earth raster and vector data are public domain. The project may redistribute derived boundary geometry; the map credit  Made with Natural Earth is retained as good attribution practice. Source: https://www.naturalearthdata.com/about/terms-of-use/ . The generalized 1:10m scale remains unsuitable for legal or cadastral use.


## Governorate analysis boundary set (separate from the national AOI)
For subnational zonal statistics, the project uses the HDX/OCHA COD-AB Syria v02 package, with ADM0 and ADM1 retained from the same source archive. The source files report `valid_on=2020-12-17`; HDX metadata records the dataset as last modified 2026-11-23. Licence: CC BY 3.0 IGO. See `docs/GOVERNORATE_ANALYSIS.md` and `data/external/hdx_cod_ab_syr/hdx_dataset_metadata.json`.

The COD-AB ADM1 union was checked against COD-AB ADM0 in EPSG:6933; 14 valid governorate polygons partition the country polygon with no measurable gaps or overlaps. ADM2 and ADM3 parent-child unions were also checked. The earlier Natural Earth national AOI is retained unchanged. Because the two source boundary sets differ, governorate statistics are a parallel analysis and are not directly interchangeable with the original Natural Earth-based national metrics.
