# MODIS Terra LST ? 8-Day Governorate Processing Method

**Product:** MOD11A2.061 (Terra), 8-day, nominal 1 km  
**Boundary:** HDX/OCHA COD-AB v02 ADM1, 14 Syrian governorates  
**Tiles:** h20v05 and h21v05  
**Status:** Full-period processing is running; 2024?25 and 2017?18 validation seasons are complete.

## Spatial processing

The COD-AB ADM1 GeoJSON is read in EPSG:4326 and transformed to the MODIS sinusoidal grid using the product's spherical Earth radius (6,371,007.181 m). Each tile is 1200 ? 1200 pixels with a nominal pixel size of approximately 926.625 m. Governorate masks use pixel-centre inclusion (`all_touched=False`). Pixel observations are pooled across h20v05 and h21v05; no fractional-pixel weighting is applied.

Tile georeferencing is checked against the HDF `StructMetadata.0` upper-left coordinates before any data are processed. The processor rejects unexpected tile origins, SDS counts, or array dimensions.

## LST values and validity

`LST_Day_1km` and `LST_Night_1km` are read as raw unsigned 16-bit arrays. Raw values in the product valid range 7500?65535 are retained and converted using the scale factor 0.02 K/unit, then converted to degrees Celsius. Fill value 0 is excluded. LST is land-surface skin temperature, not 2-m air temperature.

## Two separate QA pathways

The raw QC arrays are read without applying a nodata mask. In particular, QC value 0 is a valid best-quality flag and must not be converted to 255 or treated as nodata.

- **Strict QA:** mandatory QA bits 0?1 = `00`; data-quality bits 2?3 = `00`; emissivity-error bits 4?5 = `00` or `01`; LST-error bits 6?7 = `00` or `01`.
- **Detailed-QA review (sensitivity pathway):** mandatory QA bits 0?1 = `00` or `01`, while data-quality bits remain `00`, emissivity-error bits remain `00` or `01`, and LST-error bits remain `00` or `01`.

The two pathways are reported separately. The number of valid-LST pixels recovered specifically through mandatory QA class `01` is also retained. Review-path pixels are not relabelled as strict-quality pixels.

## Clear-sky flags

`Clear_sky_days` and `Clear_sky_nights` are 8-bit flags representing clear-sky days/nights with valid LST retrievals during the 8-day period. The value 0 is the fill value and is excluded, not interpreted as zero clear days. For nonzero flags, the number of set bits is calculated; the reported mean is the mean number of flagged clear-sky days/nights among valid flagged pixels. These flags supplement QC and do not replace it.

## Date-level governorate metrics

For each composite date and governorate, the output records:

- geometric inside-pixel count and valid-LST availability percentage;
- valid-LST, strict-QA, detailed-review and QA=01 recovered pixel counts;
- strict-QA and detailed-review acceptance percentages among valid LST pixels;
- strict and review mean/median daytime and nighttime LST (?C);
- clear-sky flagged-pixel counts and mean set-bit counts;
- source status and number of available tile granules.

Missing archive dates are represented explicitly. The inventory identifies one date (2022-10-16) missing both tile granules. It will produce governorate rows with `MISSING_BOTH_TILES`, zero valid observations and no LST estimate rather than interpolating or silently dropping the date.

## Aggregation and interpretation

Seasonal LST means are calculated as the mean of valid date-level governorate means, consistent with the earlier two-winter pilot. Seasonal QA and availability percentages should be calculated from pooled counts (sum accepted / sum valid, or sum valid / sum inside), not by taking an unweighted mean of date-level percentages. Strict and review pathways remain separate in all summaries.

MOD11A2 is an 8-day composite derived from daily MOD11A1 observations; its composite QA is not proof that every daily input was independently filtered by the same strict QA rule. Clear-sky flags and composite QA are therefore interpreted as product-level quality indicators, not as a complete reconstruction of daily cloud conditions.

This analysis is descriptive. It does not establish causal effects of surface temperature on rainfall, vegetation, drought, or human heat stress. No air-temperature or health-risk inference is made from LST alone.

## Reproducibility

- Processor: `src/process_lst_8day_governorate_series.py`
- Post-processing analysis: `src/analyze_lst_governorate_series.py` (seasonal summaries, OLS/Theil?Sen descriptive trends, full-period standardized anomalies, and descriptive associations with existing NDVI/precipitation series).
- Inventory: `outputs/reports/mod11a2_laads_inventory_2001_2025.csv`
- Incremental cache: `outputs/reports/modis_lst_8day_governorate_metrics_cache.csv`
- Final table: `outputs/reports/modis_lst_8day_governorate_metrics.csv`
- Manifest: `outputs/reports/modis_lst_8day_governorate_metrics_manifest.json`
- Planned full-period analysis outputs: `modis_lst_governorate_winter_summary.csv`, `modis_lst_governorate_trends.csv`, `modis_lst_governorate_winter_anomalies.csv`, `modis_lst_climate_vegetation_merged.csv`, and `modis_lst_ndvi_precip_correlations.csv`.
- HDF4 reader: PyHDF 0.11.7 (`requirements.txt`)

Granules are streamed one composite date at a time into a temporary directory and deleted after processing. The NASA Earthdata bearer token is retrieved from Windows Credential Manager and is never written to project source, logs, or reports.

