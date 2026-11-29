# CHIRPS v3 extreme-pixel investigation

**Status:** unresolved cross-product discrepancy; no data correction applied

**Investigation date:** 29 November 2026

**Scope:** CHIRPS v3 monthly and October–April seasonal maxima in the western Syrian coastal/mountain belt.

## Executive finding

The unusually high CHIRPS values are present in the original CHIRPS v3 monthly COGs, not introduced by the Syria clipping or monthly processing step. At the December 2012 maximum pixel, the source COG and the locally clipped raster return the same value (approximately **1,027.5 mm/month**). A 5 × 5 pixel neighborhood is also elevated (approximately 421.7–1,027.5 mm), so this is not a single isolated cell.

Independent reanalysis products are substantially lower at nearby grid cells. For December 2012, the nearest CERRA cell returned approximately 323.9 mm, ERA5 approximately 185.5 mm, and NASA POWER MERRA-2 approximately 287.7 mm. At this location the CHIRPS value is about 3.2 times CERRA, 5.5 times ERA5, and 3.6 times MERRA-2. The seasonal comparisons are also lower in CERRA, ERA5, and ECMWF IFS (9 km for the 2018–19 season).

This establishes a **large product discrepancy**, not proof that CHIRPS is corrupt or that the reanalysis values are correct. CERRA and ERA5 are model reanalyses, NASA POWER uses a much coarser MERRA-2 grid, and none of these comparisons is a local gauge validation. The area is mountainous and orographic precipitation may be poorly represented by coarser products.

## Source-level integrity check

- **CHIRPS v3 source COG:** [December 2012 monthly COG](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/cogs/chirps-v3.0.2012.12.cog)
- **Local raster:** `data/processed/chirps_codab_monthly/CHIRPS_2012-12.tif`
- **CHIRPS maximum pixel centre:** 36.225003° E, 35.324999° N.
- **Source COG value:** approximately 1,027.5 mm.
- **Clipped raster value:** approximately 1,027.5 mm (exact match at the sampled cell).
- **Source metadata:** EPSG:4326; no scale or offset applied by the GeoTIFF reader.
- **5 × 5 neighborhood:** approximately 421.7–1,027.5 mm, with a coherent high-rainfall cluster.

The source COG check rules out a clipping, reprojection, or scale/offset error as the explanation for this pixel. It does not establish the meteorological accuracy of the source value.

## Cross-product comparison

| Period / location | Product | Accumulation | Approx. grid resolution | Spatial note |
|---|---|---:|---:|---|
| Dec 2012, 36.225003° E, 35.324999° N | CHIRPS v3 monthly | 1,027.5 mm | 0.05° (~5 km) | Exact source COG pixel and local clipped pixel |
| Dec 2012, nearest selected cell 36.23015° E, 35.28677° N | CERRA | 323.9 mm | 5 km | Open-Meteo daily precipitation sums; cell about 4 km from CHIRPS maximum |
| Dec 2012, nearest selected cell 36.25° E, 35.25° N | ERA5 | 185.5 mm | 0.25° (~25 km) | Open-Meteo daily precipitation sums; coarser cell about 9 km away |
| Dec 2012, requested point 36.225003° E, 35.324999° N | NASA POWER MERRA-2 | 287.7 mm | 0.5° × 0.625° | Daily PRECTOTCORR summed over the month; coarse grid, not pixel-equivalent |
| Winter 2002–03, CHIRPS maximum near 36.225° E, 35.325° N | CHIRPS v3 | 2,908.9 mm | 0.05° | October–April seasonal raster maximum |
| Winter 2002–03, nearby selected grid cells | CERRA / ERA5 | 1,337.7 / 995.2 mm | 5 km / 0.25° | Daily precipitation sums over October–April; not exact pixel matches |
| Winter 2018–19, CHIRPS maximum near 36.225° E, 35.275° N | CHIRPS v3 | 2,931.7 mm | 0.05° | October–April seasonal raster maximum |
| Winter 2018–19, nearby selected grid cells | CERRA / ERA5 / ECMWF IFS | 1,350.5 / 1,100.6 / 1,452.9 mm | 5 km / 0.25° / 9 km | Daily precipitation sums over October–April; not exact pixel matches |

A four-point local comparison around the December 2012 cluster also found CHIRPS/CERRA ratios of approximately 2.33, 2.54, 3.05, and 2.79. The CERRA cell centres and the corresponding nearest CHIRPS cells are close but not identical.

The structured values and source endpoints are recorded in `outputs/reports/chirps_extreme_pixel_cross_product_comparison.csv`.

## CHIRPS v3 product context

The Climate Hazards Center describes CHIRPS v3 as a 0.05° product blending satellite-based CHIRP estimates with in-situ station observations. Its documentation notes that CHIRPS v3 uses gauge-undercatch-corrected station observations and a revised satellite algorithm designed to represent a wider range of precipitation values, including high-rainfall events. Those changes can make CHIRPS v3 wetter than older products, but they do not independently validate the values at this location.

The December Legates–Willmott correction-factor grid reports **1.08** at the corresponding 0.5° cell. This is a climatological diagnostic, not a direct monthly validation or a multiplier that can be assumed to explain the observed difference. It is not large enough, by itself, to account for a threefold discrepancy.

CHC notes that station density varies in time and recommends its Early Warning Explorer reality-check station layer for examining station coverage. No local gauge observations were available in this project to validate these extreme pixels.

## Interpretation and restrictions

1. Do **not** clip, cap, replace, interpolate, or silently exclude the high CHIRPS values.
2. Do **not** label them as corrupted or physically impossible on the basis of reanalysis disagreement alone.
3. Keep the affected cells and seasons visible, with an explicit qualification that they have not been independently validated.
4. Do not use these maxima to calibrate or validate the rainfall product.
5. Do not infer local flood, runoff, or agricultural impacts from these pixel values.

## Next verification steps

- Obtain and inspect CHIRPS v3 station-source / station-density diagnostics for Syria and the relevant months; use EWX reality checks where available.
- Compare the same locations with NASA GPM IMERG Final V07 monthly or pentadal accumulations at its native grid, with temporal aggregation and spatial matching documented.
- If suitable station observations become available, compare them only after reconciling gauge undercatch correction and observation windows.
- Preserve this cross-product discrepancy as an explicit limitation until independent evidence resolves it.

## Sources

- [CHIRPS v3 product documentation and data citation](https://chc.ucsb.edu/data/chirps3) — product construction, temporal products, gauge-undercatch correction, and wider precipitation range.
- [CHIRPS v3 data repository](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/)
- [Legates–Willmott monthly correction grids](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/legates-willmott_corrections/)
- [Open-Meteo Historical Weather API documentation](https://open-meteo.com/en/docs/historical-weather-api) — CERRA, ERA5, and ECMWF IFS resolutions and daily precipitation variables.
- [NASA POWER Daily API documentation](https://power.larc.nasa.gov/docs/services/api/temporal/daily/) and [NASA POWER data-service notes](https://power.larc.nasa.gov/docs/services/) — daily data and native meteorological grid resolution.

**Retrieval note:** Independent API values were retrieved on 29 November 2026. CERRA/ERA5 comparisons use the API's default land-cell selection and elevation downscaling; they are contextual reanalysis comparisons, not collocated ground-truth observations.
