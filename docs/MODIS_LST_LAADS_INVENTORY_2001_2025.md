# MODIS Terra LST (MOD11A2.061) ? LAADS Archive Inventory

**Audit date:** 2026-11-28  
**Study period:** 24 winter seasons, 2001?02 through 2024?25  
**Product:** MODIS Terra MOD11A2 Collection 6.1, 8-day, nominal 1 km  
**Tiles used:** h20v05 and h21v05

## Inventory result

| Item | Result |
|---|---:|
| Expected composite start dates | 648 |
| Expected tile granules | 1,296 |
| Granules found | 1,294 |
| Dates with both tiles | 647 / 648 |
| Missing tile records | 2 |
| Remaining duplicate tile groups after date-code filtering | 0 |
| Total expected download volume | 8,646,749,787 bytes (8.647 GB; 8.053 GiB) |

The only missing date is **2022-10-16 (2022 DOY 289)**. Neither h20v05 nor h21v05 has a matching MOD11A2.061 granule in the LAADS archive directory for that date. The inventory records both absences explicitly; no substitute date is silently inserted.

A spatial archive search for 2008-10-07 returned HTTP 404, but the direct LAADS directory listing `/allData/61/MOD11A2/2008/281/` returned both expected tile granules. The inventory was repaired from that directory listing and rechecked successfully.

## Year-boundary handling

An initial 7-day search window around each composite start also returned the next year's DOY 001 granule for the previous year's DOY 361 window. This created 48 apparent duplicate date/tile groups. These were not duplicate production versions: they were adjacent annual composite identifiers returned because the query window crossed 1 January. The finalized inventory retains only filenames whose `Ayyyyddd` identifier exactly matches the expected composite start date. The finalized duplicate count is zero.

## File and reader validation

- 2023 DOY 001: h20v05 and h21v05 downloaded successfully; HDF4 signature verified; PyHDF opened all 12 SDS layers; each LST layer is 1200 ? 1200 with scale factor 0.02 K.
- 2008 DOY 281: both tile files downloaded; byte counts matched LAADS archive metadata; PyHDF opened all 12 SDS layers and confirmed the 1200 ? 1200 LST arrays and 0.02 K scale.
- `pyhdf==0.11.7` was installed in the project virtual environment and added to `requirements.txt`. Rasterio's bundled GDAL did not expose an HDF4 driver, so PyHDF is the selected HDF4 reader.

## Reproducible outputs

- Inventory: `outputs/reports/mod11a2_laads_inventory_2001_2025.csv`
- Summary: `outputs/reports/mod11a2_laads_inventory_2001_2025.json`
- Per-date API response cache: `outputs/reports/mod11a2_laads_inventory_cache.jsonl`
- Inventory script: `src/inventory_laads_mod11a2.py`
- Streaming processor: `src/process_lst_8day_governorate_series.py`

The archive search used LAADS API-V2 with a Syria bounding box and exact date windows, followed by direct archive-directory fallback for the one failed search response. LAADS API-V2 supports temporal and geographic search constraints and file/directory archive access; see the official [API-V2 user guide](https://ladsweb.modaps.eosdis.nasa.gov/tools-and-services/api-v2/user-guide/) and [API-V2 specification](https://ladsweb.modaps.eosdis.nasa.gov/tools-and-services/api-v2/specs/).

## Storage decision

The expected HDF archive volume is approximately 8.65 GB, while the device had approximately 9.4 GB free at inventory time. Keeping all HDF files locally would leave inadequate room for intermediate processing. The processing workflow therefore downloads the two tile granules for one date into a temporary directory, reads and aggregates the required SDS layers, and removes the temporary files after that date. Only small CSV/JSON outputs and two validation samples are retained.

