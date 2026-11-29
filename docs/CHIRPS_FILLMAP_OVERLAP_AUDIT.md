# CHIRPS v3 ERA5 fill-mask overlap audit

## Purpose and scope

This targeted diagnostic tests whether the monthly CHIRPS v3 extreme pixels previously identified in Syria coincide with CHC's official monthly ERA5 gap-fill mask. It samples 15 months: December 2012; October 2002–April 2003; and October 2018–April 2019. It uses the 7,428 valid pixels in the existing COD-AB Syria monthly clip.

## Source and interpretation

CHC's official CHIRPS v3 diagnostics README states that gaps or erroneous infrared satellite data in CHIRP are filled with unbiased ECMWF ERA5 precipitation, at pentad scale, and that this affects CHIRP and CHIRPS 1981–2022. The fill-map GeoTIFFs expose the monthly accumulation of the fill diagnostic. This audit records the values as published and does not infer a physical rainfall quantity from mask values.

Official directory: https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/fillmaps/monthly/
README: https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics/readme.txt

## Results

In the 15 tested months, every valid pixel in the Syria analysis raster had mask value 0 (0 of 7,428 pixels nonzero, or 0.0%); all sampled monthly maximum pixels and their 25×25 pixel neighborhoods also had mask value 0. This is a targeted result for the selected months and spatial grid, not a complete analysis of the CHIRPS time series or a statement that ERA5 fill cannot affect other periods.

This result makes ERA5 gap-fill less likely to be a direct explanation for the sampled extreme values. It does not validate CHIRPS values, prove product error, or resolve discrepancies with IMERG/reanalysis. The extreme values remain unmodified.

## Reproducibility

- Script: `src/analyze_chirps_fillmap_overlap.py`
- Summary: `outputs/reports/chirps_v3_fillmap_overlap_monthly.csv`
- Official source rasters are retained locally under `data/external/chirps_v3_diagnostics/fillmaps/` and are not committed.

Run from the repository root using the project's Python environment: `.venv\\Scripts\\python.exe src\\analyze_chirps_fillmap_overlap.py`.
