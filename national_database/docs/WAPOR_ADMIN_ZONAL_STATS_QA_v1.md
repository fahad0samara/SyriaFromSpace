# WaPOR v3 Syria Administrative Zonal Statistics — QA v1.34

**Date:** 2026-12-13  
**Status:** Completed; registered in PostGIS; API/UI integration passed HTTP/API checks.  
**Period:** 2018-01 to 2024-12 (84 monthly dates per component).  
**Components:** AETI, E, I, T.  
**Source dataset version:** WaPOR v3 L2 (version_id=6).

## Coverage and output

| Administrative level | Units | Rows |
|---|---:|---:|
| ADM1 — Governorates | 14 | 4,704 |
| ADM2 — Districts | 62 | 20,832 |
| ADM3 — Subdistricts | 272 | 91,392 |
| **Total** | **348** | **116,928** |

Each unit has 84 monthly observations for each of the four WaPOR components. The three CSV products are the flat exports; the same 116,928 rows are loaded into platform.wapor_admin_monthly_stats.

## Spatial method

- Statistics are calculated on the native WaPOR monthly raster grid (6,925 × 5,130; EPSG:4326).
- Area weights use the EPSG:6933 equal-area projection consistently for both pixel-cell area and administrative polygon area.
- Interior cells use their full equal-area cell area.
- Cells intersecting administrative boundaries use the exact polygon–cell intersection area as a fraction of the full cell. This avoids assigning a whole boundary cell to only one side.
- ADM3 is the finest partition. ADM2 and ADM1 statistics are calculated by summing child weighted sums and valid areas, then recomputing the mean. They are not averages of child means.
- No centroid-only assignment or coarse 0.25-degree grid weights are used.

## QA results

- ADM1/ADM2/ADM3 polygon hierarchy area reconciliation: maximum absolute parent–child difference 1.09e-10 km² (floating-point residual only).
- Fraction mapping covers 19,429,811 unique raster cells. Fraction sums have median 1.0, 1st and 99th percentiles 1.0, and maximum 1.000000045; no cell has a summed fraction greater than 1.001.
- 32,313 cells have a combined administrative fraction below 0.999. These occur along the outer national boundary where raster cells extend partly beyond the administrative polygon.
- Spatial coverage ranges: ADM1 99.9204–100%; ADM2 99.8291–100%; ADM3 81.7455–100%. The lowest ADM3 coverage is Arwad (SYR.010.001.002, 81.7455%), a small island where the native raster grid/coastline intersection limits fractional support; it is not silently filled or extrapolated.
- ADM1 roll-up means were compared with the independent national series for all 336 component-month combinations. Mean absolute differences: AETI 0.002442 mm/month, E 0.001310, I 0.0000098, T 0.001122. Maximum absolute differences: AETI 0.005293, E 0.002822, I 0.0000653, T 0.003255.
- Fractional administrative support is 30.535 km² smaller than the national series' full-cell support. The national series weights each valid raster cell as a whole; the administrative product clips cells fractionally to the national/admin polygons. This is expected at the outer boundary and explains the small mean differences.
- All rows have non-null means; coverage percentages are bounded to 100% to remove negligible floating-point overshoot.

## Database provenance

- Table: platform.wapor_admin_monthly_stats — 116,928 rows.
- Processing run: WAPOR_V3_SYRIA_ADMIN_ZONAL_2018_2024_V1 (run_id=1354), status succeeded.
- platform.processing_run_io: 352 records (346 inputs and 6 outputs).
- platform.source_asset: 3 intermediate CSV assets registered under WaPOR version 6, each with SHA-256. WaPOR version 6 now contains 1,353 registered assets in total, all 1,353 with SHA-256.
- Database remains local-only on 127.0.0.1:55440.

## API and map UI

- GET /api/wapor/admin-series?level=ADM1|ADM2|ADM3&code=SYR...&component=AETI|E|I|T
- API reads from PostGIS using the read-only application role.
- The MapLibre UI reuses the existing administrative-level and unit selectors. In monthly mode it displays the selected unit's 84-month time series and exports that series as CSV. The existing WaPOR raster remains the map overlay; the selected administrative boundary remains highlighted.
- Local services: http://127.0.0.1:8008 (API); http://127.0.0.1:8009/ (UI). No public exposure.

## Files and SHA-256

| File | Bytes | SHA-256 |
|---|---:|---|
| wapor_adm1_monthly_2018_2024.csv | 645,068 | c1d5bfe977eadfc937039da3dc4827981cbdb154fd9b10c9f9be9ca4754cb3c4 |
| wapor_adm2_monthly_2018_2024.csv | 2,994,359 | 0bc632406c0bf11b8d83f44cf25b59e8cb20466b45f12845f812a4525fbc40a3 |
| wapor_adm3_monthly_2018_2024.csv | 13,714,645 | 6f627671177786ef53cc57280b386177fc150400dc15687c89e8599d77a78965 |

Supporting files: WAPOR_ADMIN_ZONAL_STATS_QA_v1.json, wapor_adm1_rollup_validation.csv, admin_hierarchy_area_reconciliation.csv.

**Scientific limitation:** WaPOR is satellite-derived. These zonal summaries are descriptive monthly products and are not calibrated or independently validated against local in-situ ET measurements. The monthly rasters are derived from dekadal WaPOR scenes and are not official FAO monthly source products.


## v1.35 — Interactive administrative choropleth (2026-12-13)

Added the read-only API route /api/wapor/admin-choropleth?level=ADM1|ADM2|ADM3&component=AETI|E|I|T&month=YYYY-MM. It joins the exact administrative polygons in admin_ref.syria_adm1/2/3 to platform.wapor_admin_monthly_stats for WaPOR source version 6 and returns a GeoJSON FeatureCollection with monthly area-weighted mean, valid area, coverage, and parent code.

The MapLibre UI now overlays a toggleable administrative fill layer above the WaPOR monthly raster. The selected level controls whether 14 governorates, 62 districts, or all 272 subdistrict polygons are drawn. Clicking a polygon opens its name, component/month value, and coverage. The choropleth uses five quantile-derived classes recalculated for each selected level and month. Therefore, its colours show relative position within the current map, not an absolute scale suitable for direct colour comparison across different months or administrative levels; the displayed numeric values remain the actual mm/month statistics.

API matrix validation passed for all 12 combinations (three levels × four components) for 2024-07. Returned geometry counts: 14/62/272; every polygon had a valid value for that test month. Typical endpoint response time was 0.18–0.51 seconds. Browser QA passed: layer creation, raster/choropleth stacking, ADM1→ADM3 switching, component and month switching, checkbox visibility, and no captured JavaScript exceptions. Screenshot: reports/wapor_admin_choropleth_ADM1_AETI_2024_07_v1_35.png.

The choropleth is an additional display layer; it does not modify the source monthly rasters, zonal statistics, or national time series. Hiding the WaPOR scene now also hides the choropleth panel and removes its map layers.

## v1.36 — Fixed temporal map classes

The administrative WaPOR choropleth now supports fixed quantile breaks derived from the complete 84-month 2018–2024 series for each component and administrative level. This keeps map colours stable across dates within a level/component. A current-month quantile option remains available. See WAPOR_ADMIN_CHOROPLETH_QA_v1_35.md and wapor_admin_choro_temporal_reference_v1_36.json.
