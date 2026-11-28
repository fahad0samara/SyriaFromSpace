# MODIS LST Data-Access Audit — Full 2001–2025 Series

**Status:** Source-readiness audit only. No full-period LST series has been generated and no source gaps have been imputed.

## Required coverage

The intended diagnostic period is October 2001–April 2025, restricted to the 24 October–April winter seasons and all 14 COD-AB ADM1 governorates. A complete winter contains 27 MOD11A2 8-day composite dates. The target is 648 dates × two MODIS tiles per date.

## Microsoft Planetary Computer audit

The collection modis-11A2-061 was queried over the full time range and Syria-region bounding box. After selecting the winter composite dates:

- 1,247 Terra tile-items were returned.
- 612 unique composite dates were present, not the required 648.
- Latest available composite date in this catalogue query: 2024-03-05.
- Only 23 winter labels were represented; 2024–25 was absent.
- 2022–23 contained only 19 dates and 2023–24 only 21 dates.
- Some date groups contained 3 or 4 records rather than two, reflecting duplicate granule versions. The intended h20v05 and h21v05 tile IDs can be identified, but duplicates must be resolved by granule version/production metadata before processing.

Conclusion: this catalogue snapshot is not a complete source for the required period. Do not treat it as a complete 24-winter archive.

## INPE STAC audit

The INPE Brazil Data Cube STAC catalogue includes a MOD11A2.061 COG collection, but a search for the Syria bounding box returned no items for the test periods. This collection is therefore not a valid replacement source for the Syrian study area.

## NASA LAADS / Earthdata route

The NASA LAADS archive lists MOD11A2 Collection 6.1 directories from 2000 through 2026. NASA's scripted-download guidance specifies an Earthdata Download (EDL) token for authorized HTTP downloads. The token is a personal credential and must not be embedded in scripts or committed to Git. NASA documentation states EDL tokens expire after a limited period and must be regenerated.

A local environment check found no configured Earthdata username/password environment variables, no Earthdata entry in the user's .netrc, and no installed earthaccess package. No credential values were read or exposed.

## Decision

1. Retain the two-winter, all-14-governorate QA diagnostics as completed pilot evidence.
2. Do not run the 24-winter build from the incomplete Planetary Computer inventory.
3. Use NASA LAADS MOD11A2.061 as the authoritative full archive after Earthdata authentication is configured locally.
4. Store the token only in a local environment variable or secure credential store; scripts should read it at runtime. Never put it in source code, CSV, Markdown, Git history, or ChatGPT messages.
5. Rebuild the inventory by selecting exactly h20v05 and h21v05 for each winter composite date, resolving multiple production versions deterministically, and auditing all 648 dates before any large download.
6. If authentication cannot be configured, mark the full-period LST component as unavailable rather than fabricating or interpolating observations.

## References

- NASA LAADS MOD11A2 product page: https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/products/MOD11A2/
- NASA LAADS archive: https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/61/MOD11A2/
- LAADS download using EDL tokens: https://ladsweb.modaps.eosdis.nasa.gov/learn/download-files-using-edl-tokens/
- LAADS API V2 documentation: https://ladsweb.modaps.eosdis.nasa.gov/tools-and-services/api-v2/user-guide/
- INPE BDC STAC documentation: https://data.inpe.br/docs/stac/
