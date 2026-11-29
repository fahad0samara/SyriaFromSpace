# MODIS LST Data-Access Audit — Full 2001–2025 Series

**Status:** The initial Planetary Computer source-readiness audit below is historical and has been superseded by the successful NASA LAADS archive inventory and full-period processing completed on 28–29 November 2026.

## Final LAADS acquisition result

The 24 winter seasons from 2001–02 through 2024–25 require 648 MOD11A2 composite dates and 1,296 tile granules for h20v05 and h21v05.

- LAADS archive inventory: 1,294 granules found.
- Paired dates: 647 / 648.
- Missing tile records: 2, both on 2022-10-16.
- Full date-level governorate metrics: 9,072 rows (648 dates × 14 governorates).
- Status counts: 9,058 COMPLETE and 14 MISSING_BOTH_TILES.
- No interpolation or substitute date was applied.

See MODIS_LST_LAADS_INVENTORY_2001_2025.md and MODIS_LST_8DAY_PROCESSING_METHOD.md for the inventory, processing, QA policy, and final output paths.

## Historical source-readiness findings

### Microsoft Planetary Computer

The initial modis-11A2-061 catalogue query returned 1,247 Terra tile-items and 612 unique winter composite dates, not the required 648. The latest date in that catalogue snapshot was 2024-03-05, and 2024–25 was absent. Some date groups contained duplicate versions requiring deterministic resolution. That catalogue snapshot was therefore not treated as a complete archive.

### INPE STAC

The INPE Brazil Data Cube STAC catalogue included a MOD11A2.061 COG collection, but the Syria-region test queries returned no items for the sampled periods. It was not used as a replacement source.

### NASA LAADS / Earthdata

The full inventory was subsequently completed through NASA LAADS DAAC Collection 6.1. Granules were selected by exact composite start date and the two required tile IDs. Duplicate adjacent-year results were removed by matching the filename date code exactly. A direct archive-directory fallback resolved one API search response that had returned HTTP 404 despite the granules being present.

The processor streams each date's two HDF granules through PyHDF, extracts the required SDS layers, and removes temporary HDF files after processing. Authentication credentials remain local and are not stored in the repository.

## Scientific interpretation limits

MOD11A2 provides 8-day land-surface temperature and emissivity at nominal 1 km. It is not 2-m air temperature. Product QA, strict QA, detailed-review QA, and clear-sky flags are separate diagnostics. A missing composite date is retained as missing rather than interpolated.

The series is descriptive remote-sensing evidence. It does not independently validate air temperature, human heat exposure, agricultural impacts, or causal relationships.

## References

- NASA LAADS MOD11A2 product page: https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/products/MOD11A2/
- NASA LAADS archive: https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/61/MOD11A2/
- NASA Earthdata DOI record: https://doi.org/10.5067/MODIS/MOD11A2.061
- LAADS download using EDL tokens: https://ladsweb.modaps.eosdis.nasa.gov/learn/download-files-using-edl-tokens/
- LAADS API V2 documentation: https://ladsweb.modaps.eosdis.nasa.gov/tools-and-services/api-v2/user-guide/
