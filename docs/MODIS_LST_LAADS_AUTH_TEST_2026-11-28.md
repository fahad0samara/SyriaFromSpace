# MODIS LST LAADS Authentication Test ? 2026-11-28

**Status:** Credential storage verified; archive authorization partially verified; MOD11A2 granule download is blocked pending the LAADS product-license/login flow.

## Tests performed

- Local Windows Credential Manager lookup: `LAADS_EDL_TOKEN_CONFIGURED` (token value was not displayed, logged, or written to project files).
- Authenticated request to the LAADS archive README: HTTP 200, `application/octet-stream`, 35,552 bytes. This confirms that the stored bearer token is accepted by at least one LAADS archive endpoint.
- Public directory listing for MOD11A2/2023/001: HTTP 200. The listing includes the expected h20v05 and h21v05 granules for 2023 day 001.
- Direct request for `MOD11A2.A2023001.h20v05.061.2023014235937.hdf`: HTTP 303 to `/profiles/licenses/archive/...`, then HTTP 302 to the Earthdata OAuth login route. The response body was an Earthdata Login HTML page, not an HDF file.
- The returned HTML was detected by its file signature and deleted; no invalid HDF remains in the raw-data folder.

## Interpretation and next requirement

The bearer token is present and accepted for the archive README endpoint, but that alone does not prove authorization for MOD11A2 granule downloads. The granule request is routed through LAADS' profile/license flow and then to Earthdata OAuth. The active browser tab inspected during this test displayed a logged-out Earthdata state. Complete the NASA/LAADS browser login and any product-specific terms/authorization prompt, then repeat the one-granule test. Do not launch bulk downloads until the test returns a genuine HDF file and its HDF4 subdatasets can be opened and validated.

## Integrity and scope

- No token value, password, or session cookie is stored in this report.
- No 24-winter LST processing was started.
- No website assets, manuscript files, Git commits, or deployments were changed.


## Subsequent successful HDF4 validation (2026-11-28)

- The stored EDL bearer token successfully downloaded the 2023 DOY 001 h20v05 and h21v05 MOD11A2 granules (HTTP 200); both returned genuine HDF4 signatures.
- PyHDF 0.11.7 opened both granules and enumerated all 12 SDS layers.
- The 2008 DOY 281 h20v05 and h21v05 granules were also downloaded; byte counts matched LAADS metadata and PyHDF opened all 12 SDS layers.
- `pyhdf==0.11.7` was installed in the project virtual environment and added to `requirements.txt`.
- Full archive inventory and streaming governorate processing are documented in `MODIS_LST_LAADS_INVENTORY_2001_2025.md` and `MODIS_LST_8DAY_PROCESSING_METHOD.md`.
