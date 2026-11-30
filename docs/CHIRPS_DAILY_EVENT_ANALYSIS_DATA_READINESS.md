# Daily precipitation events: source verification update

## Verified archive and dataset facts (2026-11-30)

- A previously inspected web listing indicated monthly NetCDF naming `chirps-v2.0.YYYY.MM.days_p05.nc` under a `by_month/` path. However, a fresh direct request from the project workstation to that exact path returned HTTP 404 on 2026-11-30. Treat the path and filename pattern as unverified until the live CHC index can be retrieved successfully. Do not rely on the earlier listing excerpt as proof that the files remain accessible.
- CHIRPS v2 daily is derived by temporally distributing pentad CHIRPS2 amounts with CFSv2 daily precipitation. Gauge blending is at pentad/monthly levels, not daily. Daily event timing therefore is model-disaggregated and should be treated as derived timing, not independent daily observations.
- CHIRPS v2 is scheduled to retire after December 2026. Project's previously established monthly CHIRPS-v3 data cannot be silently mixed with v2 daily.
- CHIRPS v3 daily is also derived, using ERA5 (`rnl`) or IMERG Late V07 (`sat`) to disaggregate pentadal totals. Since the project has already investigated IMERG, an IMERG-based daily distribution would introduce direct dependence for a CHIRPS-v3 satellite daily timing analysis. A v3 `rnl` alternative is conceptually more independent of IMERG, but its daily totals are still disaggregated, not independently gauge blended.

## Endpoint status

- CHC monthly NetCDF archive URL previously cited in this document returned HTTP 404 from the project workstation when rechecked. The root `global_daily/netcdf/p05/` and guessed annual NetCDF paths also returned HTTP 404. This does not prove that the product is unavailable elsewhere; it means direct CHC NetCDF retrieval is not yet established.
- NOAA ERDDAP metadata is verified for dataset `chirps20GlobalDailyP05`: variable `precip` (float, mm/day), dimensions `time`, `latitude`, `longitude`, latitude range -49.975 to 49.975 at 0.05 degrees, longitude -179.975 to 179.975 at 0.05 degrees, fill value -9999. The published metadata reports 4,572 time coordinates from 1984-01-01 to 2026-06-30, with an average spacing of 3 days 9 hours 29 minutes, not one day. A full export of the time coordinate confirmed that the mirror contains complete leap-year blocks only for 1984, 1988, 1992, ..., 2024, followed by 2025 and 2026-01-01 through 2026-06-30; ten repeated gaps of 1,096 days occur between those leap-year blocks. It is not a continuous daily archive.
- A constrained ERDDAP NetCDF request returned HTTP 200 and a readable 9,088-byte NetCDF pilot for the Syria bounding box (22 latitude x 30 longitude cells), but the requested 2001-10-01 through 2001-10-03 interval contained only one time coordinate, 2000-12-31, rather than the requested dates. A subsequent October-month request returned HTTP 503. The successful HTTP response therefore proves endpoint access and file readability only; it does not validate the time selector or daily continuity.
- The pilot contains 632 finite values and 28 fill values over its single time slice; these are not a full three-day time series and must not be used for event metrics.


## Preferred daily source: CHIRPS v3 RNL final (verified 2026-11-30)

The preferred source is now the CHIRPS v3 daily RNL final product, not the incomplete NOAA ERDDAP v2 mirror described above.

- Official CHC daily directory structure is verified at `https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/rnl/<year>/`, with filenames `chirps-v3.0.rnl.YYYY.MM.DD.tif`. Direct checks confirmed daily files for 2001, 2002, 2024 and 2025.
- The WFP Humanitarian Data Cube / Source Cooperative mirror provides cloud-optimised GeoTIFFs (COGs) and a STAC GeoParquet discovery index: `https://data.source.coop/wfp/chirps-rnl-daily/collection.geoparquet`.
- The downloaded STAC index contains 16,647 unique dates, 1981-01-01 through 2026-07-31, with no duplicate dates. For the project's 24 wet seasons (2001-02 through 2024-25; 1 October-30 April), all 5,094 expected dates are present and there are zero missing dates in the index.
- The Source Cooperative collection describes the COGs as one-band float32 daily precipitation in mm, nodata -9999, 0.05-degree grid, with CC BY 4.0 attribution and citation DOI `10.15780/G2JQ0P`. The RNL variant uses ERA5 daily precipitation to distribute pentadal CHIRPS v3 totals into daily values.
- A direct CHC GeoTIFF and its Source Cooperative COG counterpart for 2002-01-10 were compared over the Syria bounding-box window: pixel arrays matched exactly (maximum absolute difference 0). The COG is EPSG:4326, 7200 x 2400, 0.05-degree, tiled 512 x 512 with DEFLATE compression; this supports efficient spatial window reads rather than full-global daily downloads.
- Using the OCHA/HDX Syria COD-AB ADM0 GeoJSON (`data/external/hdx_cod_ab_syr/syr_admin0.geojson`, EPSG:4326), the crop is 101 x 136 with 7,428 pixel centres inside the boundary. On the 2002-01-10, 11 and 12 pilot dates, all 7,428 in-boundary cells were valid; daily maxima were 14.58, 15.24 and 7.18 mm/day respectively. No nodata cells were found inside the boundary on those dates.
- A resumable extraction script has been created at `src/acquire_chirps_v3_rnl_daily_syria.py`. It stores the daily Syria grid as a float32 NumPy array plus date, cell-coordinate, per-day manifest and metadata files under `data/external/chirps_v3_daily_rnl_syria/`. A three-day pilot for 2001-10-01 to 2001-10-03 completed with 7,428/7,428 valid cells each day; the pilot manifest maxima were 2.20, 0.34 and 0.34 mm/day. A separate three-day January 2002 test showed changing daily fields and the higher maxima reported above. The full 5,094-day extraction has been launched; its completion and every daily manifest row must be checked before event metrics are produced.

### Interpretation limits

- RNL daily timing is ERA5-driven disaggregation of pentadal CHIRPS v3 totals. It is not a set of independent daily gauge observations, and it does not provide daily gauge validation.
- The analysis period is aligned to the established October-April winter seasons. Event boundaries and dry spells are censored at each season boundary unless a separate full-calendar analysis is deliberately run.
- Do not mix v2 monthly data and v3 daily RNL as if they were the same product. Any comparison requires explicit product-version and aggregation qualifications.
- Event thresholds (initially >=1 mm/day, with >=0.1 and >=5 mm/day sensitivity) and one-day-gap bridging remain analysis choices, not validated local hydrological thresholds.

## Next acquisition steps

1. Complete the resumable 5,094-day CHIRPS v3 RNL extraction and audit every manifest row, valid-cell count, date and raster-grid signature.
2. Independently validate the extracted array shape (5,094 x 7,428), chronological date axis, nodata counts, daily precipitation range and per-season completeness.
3. Derive event catalogues at >=1 mm/day and sensitivity thresholds >=0.1 and >=5 mm/day; test consecutive-day events and one-day-gap bridging.
4. Calculate duration, event amount, peak daily amount, event frequency, wet-day frequency, dry-spell duration and event contribution using the OCHA/HDX Syria ADM0 mask.
5. Use spatially explicit cell/pixel summaries and governorate summaries only with boundary provenance; do not treat pixels as independent observations.
6. No daily event metrics are publishable until the full extraction and validation checks succeed.

## Sources

- CHC daily v2 readme: https://data.chc.ucsb.edu/products/CHIRPS-2.0/README-CHIRPS2-Daily.txt
- CHC daily v2 NetCDF directory previously cited (returned HTTP 404 on workstation recheck): https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/netcdf/p05/by_month/
- CHC daily v3 readme: https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/readme.txt
- CHC CHIRPS v3 overview: https://www.chc.ucsb.edu/data/chirps3
- NOAA ERDDAP v2 data form and metadata: https://upwell.pfeg.noaa.gov/erddap/griddap/chirps20GlobalDailyP05.html
- NOAA ERDDAP v2 dataset metadata (shown to be incomplete for continuous daily use): https://upwell.pfeg.noaa.gov/erddap/info/chirps20GlobalDailyP05/index.html
- CHC official CHIRPS v3 daily archive: https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/rnl/
- WFP / Source Cooperative CHIRPS v3 RNL daily collection and documentation: https://source.coop/wfp/chirps-rnl-daily
- WFP / Source Cooperative STAC GeoParquet index: https://data.source.coop/wfp/chirps-rnl-daily/collection.geoparquet
- CHC data downloader and polite-access guidance: https://github.com/chc-ucsb/chc-data-download


## Completed daily extraction and event analysis (2026-11-30)

- Full extraction completed: 5,094/5,094 dates, 7,428 valid Syria ADM0 cells per day, zero partial or failed dates. The array is `(5094, 7428)` float32; 37,838,232 cell-days; zero nodata, non-finite, or negative values.
- Date axis is unique and strictly chronological from 2001-10-01 through 2025-04-30. All 24 wet seasons contain 212 or 213 days.
- Daily event metrics were computed at >=0.1, >=1, and >=5 mm/day, with an additional >=1 mm/day one-day-gap bridge sensitivity.
- Cell-season metrics: 713,088 rows; governorate-season metrics: 1,344 rows; national-season metrics: 96 rows; event catalogue: 11,392,849 rows.
- Event catalogue validation matched all 96 season/configuration event counts to cell-summary totals and found zero violations in duration arithmetic, wet-day counts, bridge-day arithmetic, precipitation amount/peak consistency, seasonal date bounds, or event-share bounds.
- The full methods, results and limitations are documented in `docs/CHIRPS_V3_RNL_DAILY_EVENT_ANALYSIS.md`. The large daily array and full event catalogue remain local and are not intended for GitHub source control.
- Daily RNL is ERA5-driven disaggregation of pentadal CHIRPS v3 totals. Daily timing/intensity is derived, not independent daily gauge observation or daily gauge validation. No causal hydrological claims are supported.
