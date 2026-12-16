# Syria NDVI stratified by ESA WorldCover 2021

## Scope and interpretation

This supplementary analysis compares the 2001-02 to 2024-25 winter MODIS NDVI pixel trends with the **2021 reference land-cover class** at the same approximate 231.66 m MODIS grid. It is a cross-sectional stratification by a 2021 map. It is **not** a historical land-cover transition analysis, and it cannot establish which pixels changed from cropland to built-up, forest to shrubland, or any other class over 2001-2025.

## Data and processing

- Land cover: ESA WorldCover 2021 v200, 10 m, collection `esa-worldcover`, accessed as public COG tiles through Microsoft Planetary Computer STAC.
- Product DOI: https://doi.org/10.5281/zenodo.7254221; licence: CC BY 4.0; attribution: ESA WorldCover project / ESA.
- Twelve 3-degree source tiles intersecting the Syria bounding rectangle were queried; tiles with no country pixels contribute zero cells after the country mask.
- Categorical aggregation: `Resampling.mode` to the exact MODIS sinusoidal grid used by the 24 seasonal NDVI trend products. The modal 10 m class is assigned to each MODIS grid cell; no numeric interpolation is applied to class codes.
- The target raster is clipped to the COD-AB ADM0 geometry. Governorate summaries use COD-AB ADM1 v02 and pixel-centre inclusion.
- MODIS trend: OLS slope across 24 winter seasons, NDVI units per decade, at least 18 valid seasons. The companion contrast is mean NDVI in 2020-21 to 2024-25 minus mean NDVI in 2001-02 to 2005-06.
- Pixel area is estimated in the MODIS sinusoidal projected grid; reported areas are grid-cell area estimates, not cadastral measurements.

## Class-level results

The mapped MODIS-grid classes cover approximately 188,132.55 km2 within the rasterized COD-AB country mask. Bare / sparse vegetation is the dominant class (1,822,857 cells; about 97,800 km2; 52.0% of mapped cells), followed by cropland (946,653; about 50,800 km2; 27.0%), grassland (569,622; about 30,600 km2; 16.25%), tree cover (72,810; about 3,900 km2; 2.08%), built-up (46,987; about 2,520 km2; 1.34%), permanent water (25,762; about 1,380 km2; 0.73%), shrubland (20,531; about 1,100 km2; 0.59%), and herbaceous wetland (484; about 26 km2; 0.01%). These are modal-class area estimates on the MODIS grid, not the original 10 m WorldCover area totals.

Across trend-valid pixels, mean OLS NDVI slopes are positive for tree cover (+0.0226), shrubland (+0.0216), grassland (+0.0153), cropland (+0.0127), bare / sparse vegetation (+0.0053), and built-up (+0.0018). The small herbaceous-wetland class also has a positive mean (+0.0379), but it contains only 427 trend-valid cells and should not be generalized. Positive-slope pixel shares are about 77.5% for tree cover, 76.5% for shrubland, 83.2% for grassland, 74.4% for cropland, 77.6% for bare / sparse vegetation, and 58.2% for built-up. Permanent-water pixels are retained in the area table but excluded from vegetation-trend interpretation because MODIS QA is designed to retain land/coastal observations and water NDVI is not a meaningful vegetation-condition indicator.

The countrywide class results conceal strong governorate differences. For example, cropland mean slopes are positive in most governorates, but the Aleppo cropland class has a small positive slope (+0.0030) alongside a negative recent-minus-early contrast (-0.0186). Tree-cover pixels in Aleppo show a negative mean slope (-0.0053), while the corresponding means are positive in Homs (+0.0354) and Ar-Raqqa (+0.0380). Class-level estimates in very small governorate-class intersections are unstable and should not be ranked without a minimum-pixel rule. Non-water class temporal-valid shares vary from about 71.7% to 100%; the lower values are concentrated in small class intersections, not a uniform national data gap.

## Outputs

- `data/processed/worldcover2021_modis_grid/ESA_WorldCover_2021_v200_modal_on_MODIS_grid.tif`
- `outputs/reports/landcover_stratified_ndvi_summary.csv` (14 governorates x 11 WorldCover classes)
- `outputs/reports/syria_landcover_class_summary.csv` (countrywide class summaries)
- `outputs/reports/worldcover2021_metadata.json`
- `outputs/figures/syria_worldcover2021_landcover_modis_grid.png`
- `outputs/figures/ndvi_trend_by_worldcover_class.png`

## Distinct MODIS-grid WorldCover products

The project intentionally keeps two different raster products separate:

- `ESA_WorldCover_2021_v200_modal_on_MODIS_grid.tif` is the canonical Syria COD-AB ADM0-masked grid produced by `src/analyze_worldcover_stratified_ndvi.py`. The CHIRPS event/NDVI and seasonal land-cover analyses consume this country-masked product.
- `ESA_WorldCover_2021_v200_modal_on_MODIS_mosaic_unmasked.tif` is a separate, unmasked two-tile MODIS-grid mosaic used only by `src/build_syria_2024_25_landcover_hotspots.py` for its 2024-25 CHIRPS-cell sampling workflow. Its companion metadata is `worldcover_mosaic_unmasked_metadata.json`.

These products are not interchangeable. In particular, never write the unmasked mosaic to the canonical filename or use it for country-masked zonal analyses. Keeping the filenames and metadata distinct prevents the legacy hotspot workflow from replacing the validated Syria-clipped grid.

The 2024–25 hotspot workflow samples WorldCover at each CHIRPS grid-cell centre, rather than assigning a zonal class to the entire CHIRPS cell. All 7,428 sample centres are within the Syria ADM0 boundary. Four sample locations fall in raster pixels whose pixel centres are outside the country mask; those locations therefore return NoData in the clipped raster but have valid classes in the unmasked mosaic. This is why the point-sampling workflow deliberately uses the unmasked mosaic, while country-masked zonal and pixel-stratified analyses use the canonical clipped raster. The script checks the grid, metadata flag, allowed class codes, and that all sample centres are inside Syria before sampling.

## Limitations

WorldCover 2021 is a single-year map and is used here only as a reference stratum. It must not be used to infer historical class persistence or land-cover transitions during the full MODIS period. The 10 m to MODIS-grid mode operation reduces mixed-pixel detail and small linear features. MODIS NDVI is not crop yield, biomass, productivity, or ecological condition. Positive NDVI trends do not prove land restoration; negative trends do not prove degradation. Phenology, crop calendars, irrigation, rainfall, land management, atmospheric contamination, sensor QA, and classification errors can all influence the observed signal. No causal attribution or pixel-wise significance test is performed.

COD-AB v02 (valid on 17 December 2020) provides fixed administrative aggregation zones, not a legal or cadastral boundary statement. Do not compare these results directly with the separate Natural Earth national AOI series without harmonizing the spatial mask.

## Reproduction

Run `python src/analyze_worldcover_stratified_ndvi.py` after the MODIS pixel-wise trend products are available. The script retrieves the public WorldCover COG tiles and writes the modal categorical grid and zonal summaries.
