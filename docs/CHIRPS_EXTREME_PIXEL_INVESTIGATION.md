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

## GPM IMERG Final V07B comparison

A second, satellite–gauge precipitation product was added to test whether the CHIRPS discrepancy persists when compared with GPM IMERG Final monthly V07B. Fifteen monthly HDF5 files were obtained from the NSF NCAR GDEX archive (dataset d736000) through the Open Science Data Federation: December 2012 and all seven October–April months for winters 2002–03 and 2018–19. The original NASA product DOI is 10.5067/GPM/IMERG/3B-MONTH/07; the GDEX archive DOI is 10.5065/KRNV-Y644. Each local file is recorded with byte size and SHA-256 in `outputs/reports/imerg_v07b_download_manifest.json`.

The IMERG `Grid/precipitation` field is a monthly mean precipitation rate in mm/hr. Monthly depth was calculated as that mean rate multiplied by the exact number of hours in the Gregorian calendar month; seasonal depths are the sum of the seven monthly depths. This avoids comparing a rate directly with a monthly or seasonal accumulation. CHIRPS monthly sums at the seasonal maximum coordinates were checked against the corresponding seasonal rasters and agree within 0.15 mm.

| CHIRPS maximum location / period | CHIRPS | IMERG nearest 0.1° cell | CHIRPS / IMERG | IMERG 3 × 3 range |
|---|---:|---:|---:|---:|
| 36.225003° E, 35.324999° N — Dec 2012 | 1,027.5 mm | 366.8 mm | 2.80× | 331.1–383.9 mm |
| 36.225003° E, 35.324999° N — winter 2002–03 | 2,908.9 mm | 1,000.2 mm | 2.91× | 922.2–1,059.1 mm |
| 36.225003° E, 35.274999° N — winter 2018–19 | 2,931.7 mm | 1,100.3 mm | 2.66× | 989.5–1,198.0 mm |

![CHIRPS and IMERG Final V07B extreme-pixel comparison](../outputs/figures/imerg_chirps_extreme_pixel_comparison.png)

The nearest IMERG cell centre is approximately 3.59 km from each CHIRPS maximum. The 3 × 3 neighborhood is included as a local spatial-context check, not as a pixel-matched comparison. Across the seven monthly pairs, CHIRPS/IMERG ratios ranged from 2.09 to 4.70 in winter 2002–03 and from 2.18 to 3.93 in winter 2018–19; CHIRPS was higher in every month of both seasons.

IMERG is not a pure satellite-only reference: its Final product merges microwave, infrared, and gauge information. At the sampled cells, the calendar-hour-weighted mean gauge-relative weighting was 71.0% for December 2012, 82.6% for winter 2002–03, and 72.0% for winter 2018–19. The corresponding calendar-hour-weighted mean monthly precipitation quality index was 13.31, 20.97, and 13.05 equivalent gauges per 2.5° × 2.5° box, respectively. NASA defines this monthly index as the approximate number of gauges required to produce the estimated random error; it does not address bias. It is therefore a product-level error-equivalent metric, **not** an actual gauge count in the sampled 0.1° cell or proof of local station coverage. The IMERG comparison therefore adds a useful, gauge-adjusted gridded product, but still does not replace local gauge validation.

The detailed summary and monthly pairs are in `outputs/reports/imerg_chirps_extreme_pixel_comparison.csv` and `outputs/reports/imerg_chirps_monthly_details.csv`; file provenance and checksums are in `outputs/reports/imerg_v07b_download_manifest.json`. The reproducible extraction and aggregation are implemented in `src/analyze_imerg_extreme_pixel_comparison.py`, with month-length conversion tests in `tests/test_imerg_monthly_accumulation.py`.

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

## CHIRPS v3 station-support diagnostics

CHC's monthly station-use lists, station-density grids, Syria country maps, and extreme-value QC maps were downloaded for all 15 months in the three comparison periods (December 2012; October 2002–April 2003; October 2018–April 2019). Both 0.05° and 0.25° station-density grids were retained. The downloaded files are checksummed in `outputs/reports/chirps_v3_diagnostics_download_manifest.json`; raw files are preserved under `data/external/chirps_v3_diagnostics/`.

The CHIRPS v3-specific documentation states that `global.stationsUsed.v3.YYYY.MM.csv` lists the stations entering the v3 final product. The separate `extra.stationsUsed` naming convention belongs to the older v2 diagnostics; it is not present in the v3 monthly directory and was not added to this analysis. The station-use lists were parsed with a repair for unquoted commas in station names and deduplicated by station coordinates and name before counting. Counts below refer to CHC's v3 station-use diagnostic list, not to an independent census of all operating gauges.

| Extreme-pixel period | Months | Stations listed for Syria (monthly range) | Stations within 50 km of maximum (monthly range) | Mean nearest-station distance |
|---|---:|---:|---:|---:|
| December 2012 | 1 | 2 | 1 | 27.8 km |
| Winter 2002–03 | 7 | 14–16 | 0–2 | 32.0 km |
| Winter 2018–19 | 7 | 2–7 | 0–1 | 33.6 km |

At the December 2012 maximum pixel (36.225003° E, 35.324999° N), the nearest listed station was Basel Assad International Airport in Syria, approximately 27.8 km away. Only one station was within 50 km and three within 150 km (one each in Syria, Lebanon, and Turkey). For winter 2002–03, the mean number of listed stations within 150 km was 8.6 per month; for winter 2018–19 it was 4.3. The independent CHC country-map graphics cross-check the within-country counts: two stations in Syria in December 2012, two in October 2018, and six in November 2018, matching the parsed monthly list for those spot-check months. These are small local samples for a complex coastal and mountain rainfall gradient.

The station-density rasters report zero stations in the exact 0.05° cell containing each sampled maximum. In the 25 × 25-cell neighbourhood around the 2002–03 maximum, the mean sum of the 0.05° density grid was 3.7; for 2018–19 it was 2.7. The December 2012 25 × 25 neighbourhood sum was 1.0. The 0.25° grids show similarly sparse nearby station support. These grid sums describe the CHC diagnostic density field; they are not a count of all gauges in the surrounding region and should not be interpreted as independent validation.

The result is consistent with **limited local station support** at the sampled extreme pixels, particularly in 2018–19 and December 2012. It is a plausible contributor to uncertainty in a mountainous coastal area, but it does not identify the cause of the CHIRPS–IMERG discrepancy or prove the CHIRPS estimates are erroneous. CHIRPS and IMERG both incorporate gauge information through different processing pathways, so their agreement or disagreement is not independent ground truth.

Supporting outputs:
- `outputs/reports/chirps_v3_station_support_summary.csv` — three-period summary.
- `outputs/reports/chirps_v3_station_support_monthly.csv` — month-by-month counts and station-density neighbourhood statistics.
- `outputs/reports/chirps_v3_nearest_stations.csv` — ten nearest listed stations for each month and sampled maximum.
- `src/download_chirps_v3_diagnostics.py` and `src/analyze_chirps_v3_station_support.py` — reproducible retrieval and analysis.
- `outputs/figures/chirps_v3_stn_gt5xchirp_qc_montage.png` — CHC monthly extreme-value QC maps for the 15 investigated months; the flags identify station reports exceeding the documented extreme-value criteria. These are screening diagnostics, not validation maps.
- `outputs/figures/chirps_v3_syria_station_maps_montage.png` — montage of the 15 official CHC Syria station maps; the original maps display the number of stations within Syria and the surrounding frame for each month.

## Next verification steps

- Preserve the station-support results as a limitation; do not use them to adjust, mask, or calibrate CHIRPS.
- If independently quality-controlled gauge observations become available, compare them only after reconciling gauge undercatch correction, observation windows, station metadata, and the differing gauge inputs used by CHIRPS and IMERG.
- Preserve this cross-product discrepancy as unresolved until independent evidence resolves it.

## Sources

- [CHIRPS v3 product documentation and data citation](https://chc.ucsb.edu/data/chirps3) — product construction, temporal products, gauge-undercatch correction, and wider precipitation range.
- [CHIRPS v3 data repository](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/)
- [CHIRPS v3 diagnostics directory](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/) — station density, station-use lists, and monthly QC products.
- [Monthly station-density GeoTIFFs at 0.05°](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/global_monthly_station_density/tifs/p05/)
- [Monthly station-density GeoTIFFs at 0.25°](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/global_monthly_station_density/tifs/p25/)
- [Monthly list of stations used](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/list_of_stations_used/monthly/)
- [Monthly CHIRPS station-count charts by country](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/stations-perMonth-byCountry/)
- [Monthly CHIRPS station maps by country](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/chirps-n-stations_byCountry/Syria/)
- [Legates–Willmott monthly correction grids](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/legates-willmott_corrections/)
- [Open-Meteo Historical Weather API documentation](https://open-meteo.com/en/docs/historical-weather-api) — CERRA, ERA5, and ECMWF IFS resolutions and daily precipitation variables.
- [NASA POWER Daily API documentation](https://power.larc.nasa.gov/docs/services/api/temporal/daily/) and [NASA POWER data-service notes](https://power.larc.nasa.gov/docs/services/) — daily data and native meteorological grid resolution.
- [NASA GPM IMERG product documentation](https://gpm.nasa.gov/data/imerg) and [IMERG V07 technical documentation](https://gpm.nasa.gov/sites/default/files/2023-07/IMERG_TechnicalDocumentation_final_230713.pdf) — monthly product periods, gauge-relative weighting, and quality-index definitions.
- [NASA GPM IMERG V07 dataset DOI](https://doi.org/10.5067/GPM/IMERG/3B-MONTH/07) and [NSF NCAR GDEX dataset d736000](https://gdex.ucar.edu/datasets/d736000/) — source data and archive provenance.

**Retrieval note:** Independent API values and the 15 IMERG monthly files were retrieved on 29 November 2026. CERRA/ERA5 comparisons use the API's default land-cell selection and elevation downscaling; they are contextual reanalysis comparisons, not collocated ground-truth observations. IMERG files were obtained from the NSF NCAR GDEX archive via OSDF; the original NASA product version and DOI are preserved in the download manifest.
\n\n### Targeted ERA5 fill-mask check (15 months)\n\nA follow-on audit of CHC monthly ERA5 fill-mask GeoTIFFs covered December 2012, October 2002�April 2003, and October 2018�April 2019. All 7,428 valid pixels in the Syria analysis grid showed mask value 0 for each selected month, including the maximum pixels and their 25�25 neighborhoods. This suggests that the ERA5 gap-fill mechanism is less likely to directly explain the sampled extreme maxima in these months. It does not establish CHIRPS accuracy, rule out other product construction effects, or resolve the IMERG comparison. See `docs/CHIRPS_FILLMAP_OVERLAP_AUDIT.md` and `outputs/reports/chirps_v3_fillmap_overlap_monthly.csv`.
