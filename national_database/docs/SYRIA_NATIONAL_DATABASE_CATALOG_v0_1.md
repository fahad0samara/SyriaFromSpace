# Syria National Environmental Database v0.1 â€” staging build

Status: STAGING DATASET â€” not yet an authoritative national administrative database.  
Build date: 2026-12-11  
Database file: SYRIA_NATIONAL_ENVIRONMENTAL_DATABASE_v0_1.sqlite

## Purpose
A traceable monthly, cell-level repository for precipitation, soil moisture, reference evapotranspiration, actual evapotranspiration components, MODIS ET, and 2021 land-cover fractions. This is the data foundation for later governorate/district/city summaries and a queryable national service.

## Contents
| Table | Rows | Spatial support | Time support |
|---|---:|---|---|
| dim_grid_cell | 294 | 0.25Â° cell centers, EPSG:4326 | Static |
| fact_soil_moisture_monthly | 110,031 | 291 cells | 2001-10 to 2024-12; product-specific valid coverage |
| fact_precipitation_monthly | 31,104 | 108 cells | 2001-01 to 2024-12 |
| fact_reference_et_monthly | 31,104 | 108 cells | 2001-01 to 2024-12 |
| fact_wapor_components_monthly | 98,784 | 294 cells Ã— 4 components | 2018-01 to 2024-12 |
| fact_mod16_et_monthly | 24,696 | 294 cells | 2018-01 to 2024-12 |
| fact_landcover_2021 | 108 | 108 cells | 2021 snapshot |
| dim_data_source | 6 | Product metadata | Product-specific |

## Interpretation rules
- The 108-, 291-, and 294-cell supports are different and must not be silently treated as identical.
- ESA CCI ACTIVE is percent saturation; PASSIVE and COMBINED are volumetric soil moisture (mÂ³/mÂ³). Keep product and native unit attached to every value.
- WaPOR monthly totals are derived from dekadal average daily rates using exact dekad-day counts.
- MOD16 monthly totals are approximated from 8-day accumulated ET by overlap-day allocation; they are not daily measurements.
- TerraClimate PET is reference evapotranspiration (ET0), not actual ET.
- WorldCover 2021 is a static land-cover snapshot, not a time series of crop or vegetation condition.
- Missing observations remain NULL, never zero.
- Gridded products are estimates. No independent in-basin field validation is available in this project archive.

## Administrative geography limitation
Legacy governorate labels are retained as adm1_label_legacy and adm1_pcode_legacy, but are not yet certified by an authoritative polygon overlay. The current cell table has 13 distinct legacy labels; Damascus governorate is not represented as a separate label. Before reporting official governorate, district, or city statistics, acquire and version a trusted Syria ADM0/ADM1/ADM2 boundary source, perform point-in-polygon or area-weighted allocation as appropriate, and reconcile all 14 governorates including Damascus.

## QA
See SYRIA_NATIONAL_DATABASE_QA_v0_1.json for row counts, duplicate-key checks, value ranges, source hashes and database SHA-256. A successful structural QA does not equal independent scientific validation.

## Administrative boundary integration — v0.2

An OCHA/HDX COD-AB Syria administrative boundary resource has been added to the database. The source archive and exact resource metadata are preserved in the admin_boundaries folder, with a SHA-256 manifest. The database now contains 1 ADM0, 14 ADM1 governorates, 62 ADM2 districts, and 272 ADM3 sub-districts. One invalid polygon in each ADM1, ADM2, and ADM3 source layer was repaired using Shapely make_valid; post-repair validity is recorded in QA.

Grid-cell/admin allocations are area-weighted intersections in EPSG:6933 based on 0.25-degree cell footprints reconstructed from archived cell centers. These are analytical overlays and must be reviewed before official use. They are preferable to blindly assigning each boundary-crossing cell to a single governorate, but they are not a substitute for official statistics.

The OCHA capitals/reference-point layer is retained for geographic lookup. It is not a city boundary layer; city-area statistics remain pending suitable urban/locality polygons.

See SYRIA_NATIONAL_DATABASE_QA_v0_2.json and OCHA_COD_AB_SYRIA_SOURCE_MANIFEST_v1.json.
