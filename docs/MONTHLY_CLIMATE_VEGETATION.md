# Monthly climate–vegetation analysis (Syria)

## Data and period
Monthly CHIRPS v3 precipitation (mm/month) and MODIS Terra MOD13Q1.061 NDVI were summarized for 14 COD-AB ADM1 governorates from October 2001 through April 2025 (168 months). Winter seasons are October–April. MODIS monthly NDVI is a weighted average of QA-valid 16-day composites, not a reconstruction of daily NDVI. STAC end timestamps are converted to half-open intervals by adding one second; alternate processing versions for the same tile/acquisition start are deduplicated by retaining the latest-created item. Where adjacent composite intervals overlap, the shared interval is split at its midpoint so no calendar instant contributes more than once. CHIRPS governorate means use cosine(latitude) cell-area weights on the EPSG:4326 grid.

## Quality control
Paired analyses retain monthly records with MODIS valid-pixel share ≥90% and CHIRPS valid-cell share ≥99%. Seasonal summaries require at least 6 of 7 winter months after this paired filter. The raw monthly table is retained separately and includes all 2,352 governorate-month records; it is not itself a fully quality-filtered analysis table.

## Outputs
- `monthly_governorate_winter_seasons.csv`: governorate × winter season values and valid-month counts.
- `monthly_governorate_winter_summary.csv`: climatological summaries and descriptive linear slopes.
- `map_mean_winter_ndvi.png` and `map_mean_winter_precipitation.png`: COD-AB ADM1 maps.
- `rainfall_ndvi_lag_heatmap.png`: within-winter Pearson correlations at 0, 1 and 2 month rainfall lags.
- `governorate_winter_ndvi_timeseries.png`: governorate seasonal NDVI trajectories.
- `modis_monthly_temporal_weight_audit.csv` and its JSON summary: post-rebuild QA of all 336 MODIS monthly temporal-weight rasters.

## Interpretation and limitations
These are descriptive remote-sensing summaries, not a calibrated hydrological model. Correlations do not establish causation. Lag correlations are calculated within each winter season and do not bridge the April–October dry-season gap. Seasonal trends are unadjusted descriptive linear slopes, without significance testing or causal attribution. COD-AB boundaries are an analytical reference, not legal boundaries. CHIRPS is gridded precipitation, not station observations; MODIS NDVI is a vegetation proxy, not direct biomass or crop yield. Sparse valid MODIS coverage can reduce seasonal sample counts in some governorates; consult the valid-month field before comparing them.
