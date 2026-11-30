# Daily precipitation events: source verification update

## Verified archive and dataset facts (2026-11-30)

- CHIRPS v2 daily archive exists as monthly NetCDF files under `https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/netcdf/p05/by_month/`, file pattern `chirps-v2.0.YYYY.MM.days_p05.nc` (monthly global files are approximately 70-110 MiB in observed listing excerpts). Annual files are approximately 1 GiB and are not preferred for spatial extraction.
- CHIRPS v2 daily is derived by temporally distributing pentad CHIRPS2 amounts with CFSv2 daily precipitation. Gauge blending is at pentad/monthly levels, not daily. Daily event timing therefore is model-disaggregated and should be treated as derived timing, not independent daily observations.
- CHIRPS v2 is scheduled to retire after December 2026. Project's previously established monthly CHIRPS-v3 data cannot be silently mixed with v2 daily.
- CHIRPS v3 daily is also derived, using ERA5 (`rnl`) or IMERG Late V07 (`sat`) to disaggregate pentadal totals. Since the project has already investigated IMERG, an IMERG-based daily distribution would introduce direct dependence for a CHIRPS-v3 satellite daily timing analysis. A v3 `rnl` alternative is conceptually more independent of IMERG, but its daily totals are still disaggregated, not independently gauge blended.

## Endpoint status

- Verified archive index for monthly v2 NetCDF: `https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/netcdf/p05/by_month/`.
- A guessed 2001.10 monthly filename and an earlier guessed v3 directory path were not verified (probe returned 404). Do not bulk download based on these guesses.
- NOAA ERDDAP exposes the daily v2 dataset `chirps20GlobalDailyP05` with precip in mm/day and geographic/time subsetting. The exact constrained NetCDF pilot URL is not yet confirmed by a completed request.

## Next acquisition steps

1. Retrieve the actual archive index programmatically and parse files by date; avoid relying on guessed availability.
2. Select an available month with a known file, pilot download one monthly NetCDF, check size/checksum, inspect axes/units/attributes.
3. Extract Syria bounding box, then clip to the authoritative boundary; validate date count, grid, nodata and precipitation range.
4. Test NOAA ERDDAP subset URL and compare pilot values with direct CHC file for identical coordinates/dates.
5. Estimate storage and bandwidth; request/download only October-April if project scope remains winter events, but retain calendar daily time-series for seasonal dry spells if practical.
6. No event metrics are reportable until these data checks succeed.

## Sources

- CHC daily v2 readme: https://data.chc.ucsb.edu/products/CHIRPS-2.0/README-CHIRPS2-Daily.txt
- CHC monthly v2 archive index: https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/netcdf/p05/by_month/
- CHC daily v3 readme: https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/readme.txt
- CHC CHIRPS v3 overview: https://www.chc.ucsb.edu/data/chirps3
- NOAA ERDDAP v2: https://coastwatch.pfeg.noaa.gov/erddap/griddap/chirps20GlobalDailyP05.html
