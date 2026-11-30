# Daily precipitation events: source verification update

## Verified archive and dataset facts (2026-11-30)

- A previously inspected web listing indicated monthly NetCDF naming `chirps-v2.0.YYYY.MM.days_p05.nc` under a `by_month/` path. However, a fresh direct request from the project workstation to that exact path returned HTTP 404 on 2026-11-30. Treat the path and filename pattern as unverified until the live CHC index can be retrieved successfully. Do not rely on the earlier listing excerpt as proof that the files remain accessible.
- CHIRPS v2 daily is derived by temporally distributing pentad CHIRPS2 amounts with CFSv2 daily precipitation. Gauge blending is at pentad/monthly levels, not daily. Daily event timing therefore is model-disaggregated and should be treated as derived timing, not independent daily observations.
- CHIRPS v2 is scheduled to retire after December 2026. Project's previously established monthly CHIRPS-v3 data cannot be silently mixed with v2 daily.
- CHIRPS v3 daily is also derived, using ERA5 (`rnl`) or IMERG Late V07 (`sat`) to disaggregate pentadal totals. Since the project has already investigated IMERG, an IMERG-based daily distribution would introduce direct dependence for a CHIRPS-v3 satellite daily timing analysis. A v3 `rnl` alternative is conceptually more independent of IMERG, but its daily totals are still disaggregated, not independently gauge blended.

## Endpoint status

- CHC monthly NetCDF archive URL previously cited in this document returned HTTP 404 from the project workstation when rechecked. The root `global_daily/netcdf/p05/` and guessed annual NetCDF paths also returned HTTP 404. This does not prove that the product is unavailable elsewhere; it means direct CHC NetCDF retrieval is not yet established.
- NOAA ERDDAP metadata is verified for dataset `chirps20GlobalDailyP05`: variable `precip` (float, mm/day), dimensions `time`, `latitude`, `longitude`, latitude range -49.975 to 49.975 at 0.05 degrees, longitude -179.975 to 179.975 at 0.05 degrees, fill value -9999. The published metadata reports 4,572 time coordinates from 1984-01-01 to 2026-06-30, with an average spacing of 3 days 9 hours 29 minutes, not one day. This is a critical temporal-completeness warning for an event study.
- A constrained ERDDAP NetCDF request returned HTTP 200 and a readable 9,088-byte NetCDF pilot for the Syria bounding box (22 latitude x 30 longitude cells), but the requested 2001-10-01 through 2001-10-03 interval contained only one time coordinate, 2001-01-01, rather than the requested dates. A subsequent October-month request returned HTTP 503. The successful HTTP response therefore proves endpoint access and file readability only; it does not validate the time selector or daily continuity.
- The pilot contains 632 finite values and 28 fill values over its single time slice; these are not a full three-day time series and must not be used for event metrics.

## Next acquisition steps

1. Resolve the CHC archive path from a current official index or obtain a provider-confirmed file URL; do not bulk download while direct requests return 404.
2. Diagnose NOAA ERDDAP time-axis sparsity and the unexpected returned timestamp with a minimal, low-frequency exact-date query; confirm whether the ERDDAP dataset is suitable for daily continuity.
3. If a valid source is identified, retrieve a short consecutive date range and verify exact expected date count, monotonic daily increments, grid, nodata and precipitation range.
4. Cross-check selected dates and cells against direct CHC source files if accessible.
5. Only after temporal completeness is demonstrated, estimate storage/bandwidth and download the agreed analysis period.
6. No daily event metrics are reportable until these data checks succeed.

## Sources

- CHC daily v2 readme: https://data.chc.ucsb.edu/products/CHIRPS-2.0/README-CHIRPS2-Daily.txt
- CHC daily v2 NetCDF directory previously cited (returned HTTP 404 on workstation recheck): https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/netcdf/p05/by_month/
- CHC daily v3 readme: https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/readme.txt
- CHC CHIRPS v3 overview: https://www.chc.ucsb.edu/data/chirps3
- NOAA ERDDAP v2 data form and metadata: https://upwell.pfeg.noaa.gov/erddap/griddap/chirps20GlobalDailyP05.html
- NOAA ERDDAP v2 dataset metadata: https://upwell.pfeg.noaa.gov/erddap/info/chirps20GlobalDailyP05/index.html

