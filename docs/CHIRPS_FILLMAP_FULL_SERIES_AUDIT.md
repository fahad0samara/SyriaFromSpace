# CHIRPS v3 full winter-series ERA5 fill-mask audit

This audit matched CHIRPS v3 monthly winter rasters available in the Syria processing folder (168 Oct-Apr month files) to the official CHC monthly ERA5 fill-mask GeoTIFFs.

- **150 of 168** months were successfully matched to official fill-mask files, covering the available diagnostics through 2022.
- **18 missing files** (months in 2023-2025 winter seasons) returned HTTP 404. This is expected in light of CHC documentation that ERA5 gap-fill diagnostics apply to CHIRP/CHIRPS through 2022; after 2022, gaps are not filled in this way. These months are not interpreted as zeros or as successful mask checks.
- For the 150 matched months, all **7,428 valid pixels** in the clipped Syria grid had mask value 0; there were no nonzero mask cells anywhere in the clip, including the maximum-rainfall pixel neighborhood.
- The high monthly maxima (>500 mm) among the matched winters were not spatially coincident with nonzero mask values, including the December 2012 maximum (1,027.5 mm).

This decreases the likelihood that ERA5 gap filling directly explains the investigated CHIRPS monthly high-value pixels in the covered periods. It is **not validation** of CHIRPS, does not establish the meaning of mask code 0 beyond the official diagnostic context, and does not resolve differences from IMERG or reanalysis. The 18 post-2022 months are unavailable in this diagnostic audit and are excluded, not treated as no-fill months.

Outputs: `outputs/reports/chirps_v3_fillmap_full_monthly.csv`, `chirps_v3_fillmap_full_manifest.csv`, and `chirps_v3_fillmap_full_errors.csv`. Retrieval/analysis script: `src/analyze_chirps_fillmap_full_series.py`. Source diagnostics retained locally under `data/external/chirps_v3_diagnostics/fillmaps/full_series/` and are not committed.

Source: CHC CHIRPS v3 diagnostics documentation https://www.chc.ucsb.edu/data/chirps3/diagnostics
