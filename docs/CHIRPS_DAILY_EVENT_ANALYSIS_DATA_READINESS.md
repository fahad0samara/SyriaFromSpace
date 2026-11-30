# Daily CHIRPS Event Analysis: Data Readiness and Design

## Status

**BLOCKED_PENDING_DAILY_DATA**. The project currently has processed CHIRPS monthly rasters, not a locally verified daily time series. Event counts, duration, wet-day frequency, event intensity, and daily threshold metrics are not derived from monthly totals.

## Data choice

Use CHIRPS daily version 2 first for compatibility with the project's established CHIRPS v2 monthly analytical series, subject to verified download and product availability. Record source/version, file naming, units (mm/day), dates, checksums, spatial bounds, and missing days. CHIRPS v3 daily is a separate alternative and should not be silently mixed with v2. Avoid Google Earth Engine in this workflow.

## Study window and proposed methods

Initial window: October 2001 through April 2025, allowing wet-season comparisons aligned with existing analyses. Full calendar-day coverage should be retained for sensitivity checks, not just wet-season days.

Preliminary event definitions to test rather than assume:
- Wet day: >=1 mm/day; sensitivity >=0.1 and >=5 mm/day.
- Event separation: a consecutive wet-day run, with zero wet-day gaps initially; sensitivity to one-day gap bridging.
- Event magnitude: sum of daily rainfall over event days.
- Event duration: count of event days, and elapsed span separately if gap bridging is used.
- Event peak: maximum daily amount within event.
- Event frequency, event totals, contribution of top events, wet-day frequency, and dry-spell duration.

Analyze at pixel level where valid daily raster support is consistent; summarize spatially with appropriate area weighting and regional masks. Avoid interpreting satellite estimates as gauge truth or events as impacts without independent data.

## Data acquisition probe

An official CHC directory pattern documented by the CHC downloader is `https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/sat/<year>/`, but a remote directory probe in this session returned HTTP 404. Treat the URL as unverified and do not initiate a bulk download. CHC and NOAA ERDDAP discovery paths remain candidates. A small dated, spatially clipped sample must be validated before bulk acquisition.

## Requirements before analysis

1. Verify actual endpoint and product/version.
2. Download a short pilot interval only.
3. Check CRS, grid, units, dates, nodata, and spatial coverage against Syria boundary.
4. Check for missing/duplicate dates and validate raster values.
5. Estimate download/storage costs from pilot and make a reproducible manifest.
6. Proceed only after the pilot is repeatable.

## References

- UCSB CHC CHIRPS product page: https://chc.ucsb.edu/data/chirps/
- NOAA ERDDAP daily CHIRPS dataset: https://upwell.pfeg.noaa.gov/erddap/griddap/chirps20GlobalDailyP05.html
- CHC downloader documentation: https://github.com/chc-ucsb/chc-data-download
