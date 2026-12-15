# Same-basename collision review — 2026-12-14

## Scope and decision

This review interprets all 28 same-basename/different-content groups in `catalog/duplicate_and_link_classification.json`. A matching filename is not evidence that files are duplicates. No file was moved, overwritten, or deleted.

- Groups reviewed: 28

## `readme.md`

- Files: 63 | distinct hashes: 63
- Classification: Intentional documentation files. Each README describes its own directory; different content is required.

- `README.md`
- `data/README.md`
- `data/external/README.md`
- `data/external/chirps_v3_daily_rnl_syria/README.md`
- `data/external/chirps_v3_daily_rnl_syria_pilot/README.md`
- `data/external/chirps_v3_diagnostics/README.md`
- `data/external/chirps_v3_diagnostics/country_counts/README.md`
- `data/external/chirps_v3_diagnostics/country_maps/README.md`
- `data/external/chirps_v3_diagnostics/fillmaps/README.md`
- `data/external/chirps_v3_diagnostics/qc_maps/README.md`
- `data/external/chirps_v3_diagnostics/station_density/README.md`
- `data/external/chirps_v3_diagnostics/stations_used_monthly/README.md`
- `data/external/copernicus_dem_glo30_extremes/README.md`
- `data/external/gpm_imerg_final_v07b/README.md`
- `data/external/hdx_cod_ab_syr/README.md`
- `data/external/hdx_syria_populated_places/README.md`
- `data/external/hotosm_syria_populated_places_2026/README.md`
- `data/external/nasa_power_merra2_monthly_syria/README.md`
- `data/processed/README.md`
- `data/processed/chirps_codab_monthly/README.md`
- `data/processed/chirps_codab_winter/README.md`
- `data/processed/chirps_winter/README.md`
- `data/processed/modis_codab_monthly/README.md`
- `data/processed/modis_codab_winter/README.md`
- `data/processed/modis_national/README.md`
- `data/processed/modis_winter/README.md`
- `data/processed/spatial_ndvi_trends/README.md`
- `data/processed/worldcover2021_modis_grid/README.md`
- `data/raw/README.md`
- `data/raw/modis_lst_laads/README.md`
- `data/raw/modis_lst_laads_test/README.md`
- `docs/README.md`
- `national_database/README.md`
- `national_database/api/README.md`
- `national_database/architecture_v1_0/README.md`
- `national_database/data/README.md`
- `national_database/data/catalog/README.md`
- `national_database/docs/README.md`
- `national_database/processing/README.md`
- `outputs/README.md`
- `outputs/animations/README.md`
- `outputs/atlas/README.md`
- `outputs/atlas/governorate_profiles/README.md`
- `outputs/figures/README.md`
- `outputs/figures/modis_lst/README.md`
- `outputs/figures/monthly_climate_vegetation/README.md`
- `outputs/maps/README.md`
- `outputs/reports/README.md`
- `outputs/reports/chirps_v3_rnl_daily_events/README.md`
- `outputs/sentinel2_validation_2024_25/README.md`
- `outputs/sentinel2_validation_2024_25/deprecated_uncorrected_offset/README.md`
- `outputs/sentinel2_validation_2024_25/full_polygon_top3/Al-Hasakeh_C017/README.md`
- `outputs/sentinel2_validation_2024_25/full_polygon_top3/Aleppo_C002/README.md`
- `outputs/sentinel2_validation_2024_25/full_polygon_top3/Hama_C003/README.md`
- `outputs/sentinel2_validation_2024_25/full_polygon_top3/README.md`
- `outputs/sentinel2_validation_2024_25/scaleup_top10/README.md`
- `outputs/social_linkedin/README.md`
- `src/README.md`
- `tests/README.md`
- `tools/README.md`
- `tools/audit/README.md`
- `web/README.md`
- `web/assets/README.md`

## `daily_dates.csv`

- Files: 2 | distinct hashes: 2
- Classification: Canonical CHIRPS daily RNL package versus three-day pilot. The pilot is test-only; the files are not interchangeable. Keep both until all references are explicitly reviewed.

- `data/external/chirps_v3_daily_rnl_syria/daily_dates.csv`
- `data/external/chirps_v3_daily_rnl_syria_pilot/daily_dates.csv`

## `daily_manifest.csv`

- Files: 2 | distinct hashes: 2
- Classification: Canonical CHIRPS daily RNL package versus three-day pilot. The pilot is test-only; the files are not interchangeable. Keep both until all references are explicitly reviewed.

- `data/external/chirps_v3_daily_rnl_syria/daily_manifest.csv`
- `data/external/chirps_v3_daily_rnl_syria_pilot/daily_manifest.csv`

## `daily_precipitation_mm.npy`

- Files: 2 | distinct hashes: 2
- Classification: Canonical CHIRPS daily RNL package versus three-day pilot. The pilot is test-only; the files are not interchangeable. Keep both until all references are explicitly reviewed.

- `data/external/chirps_v3_daily_rnl_syria/daily_precipitation_mm.npy`
- `data/external/chirps_v3_daily_rnl_syria_pilot/daily_precipitation_mm.npy`

## `metadata.json`

- Files: 3 | distinct hashes: 3
- Classification: Different dataset-family metadata (canonical CHIRPS RNL, CHIRPS pilot, and HOTOSM populated places). Distinct schemas/coverage; never consolidate by basename.

- `data/external/chirps_v3_daily_rnl_syria/metadata.json`
- `data/external/chirps_v3_daily_rnl_syria_pilot/metadata.json`
- `data/external/hotosm_syria_populated_places_2026/metadata.json`

## `v3.stn_density.2002.10.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2002.10.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2002.10.tif`

## `v3.stn_density.2002.11.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2002.11.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2002.11.tif`

## `v3.stn_density.2002.12.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2002.12.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2002.12.tif`

## `v3.stn_density.2003.01.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2003.01.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2003.01.tif`

## `v3.stn_density.2003.02.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2003.02.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2003.02.tif`

## `v3.stn_density.2003.03.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2003.03.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2003.03.tif`

## `v3.stn_density.2003.04.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2003.04.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2003.04.tif`

## `v3.stn_density.2012.12.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2012.12.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2012.12.tif`

## `v3.stn_density.2018.10.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2018.10.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2018.10.tif`

## `v3.stn_density.2018.11.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2018.11.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2018.11.tif`

## `v3.stn_density.2018.12.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2018.12.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2018.12.tif`

## `v3.stn_density.2019.01.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2019.01.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2019.01.tif`

## `v3.stn_density.2019.02.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2019.02.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2019.02.tif`

## `v3.stn_density.2019.03.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2019.03.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2019.03.tif`

## `v3.stn_density.2019.04.tif`

- Files: 2 | distinct hashes: 2
- Classification: Intentional diagnostic parameter variants: p05 versus p25 station-density outputs for the same month. Preserve both threshold variants and their folder semantics.

- `data/external/chirps_v3_diagnostics/station_density/p05/v3.stn_density.2019.04.tif`
- `data/external/chirps_v3_diagnostics/station_density/p25/v3.stn_density.2019.04.tif`

## `index.html`

- Files: 2 | distinct hashes: 2
- Classification: Different application entry points: national_database API UI versus the public web portal. Keep separate.

- `national_database/api/index.html`
- `web/index.html`

## `terrain_0p5deg_cell_relative_bias_vs_slope.png`

- Files: 2 | distinct hashes: 2
- Classification: Canonical analysis figure under outputs/ plus web delivery copy. Existing pixel-level audit reports identical decoded pixels despite differing PNG metadata bytes; retain both paths for the current site build. Do not edit the web copy manually.

- `outputs/figures/terrain_0p5deg_cell_relative_bias_vs_slope.png`
- `web/assets/terrain_0p5deg_cell_relative_bias_vs_slope.png`

## `terrain_0p5deg_cell_slope_p90_vs_precip_ratio.png`

- Files: 2 | distinct hashes: 2
- Classification: Canonical analysis figure under outputs/ plus web delivery copy. Existing pixel-level audit reports identical decoded pixels despite differing PNG metadata bytes; retain both paths for the current site build. Do not edit the web copy manually.

- `outputs/figures/terrain_0p5deg_cell_slope_p90_vs_precip_ratio.png`
- `web/assets/terrain_0p5deg_cell_slope_p90_vs_precip_ratio.png`

## `terrain_0p5deg_cell_slope_seasonal_association.png`

- Files: 2 | distinct hashes: 2
- Classification: Canonical analysis figure under outputs/ plus web delivery copy. Existing pixel-level audit reports identical decoded pixels despite differing PNG metadata bytes; retain both paths for the current site build. Do not edit the web copy manually.

- `outputs/figures/terrain_0p5deg_cell_slope_seasonal_association.png`
- `web/assets/terrain_0p5deg_cell_slope_seasonal_association.png`

## `terrain_0p5deg_cell_slope_vs_precip_ratio.png`

- Files: 2 | distinct hashes: 2
- Classification: Canonical analysis figure under outputs/ plus web delivery copy. Existing pixel-level audit reports identical decoded pixels despite differing PNG metadata bytes; retain both paths for the current site build. Do not edit the web copy manually.

- `outputs/figures/terrain_0p5deg_cell_slope_vs_precip_ratio.png`
- `web/assets/terrain_0p5deg_cell_slope_vs_precip_ratio.png`

## `terrain_0p5deg_cell_tri_vs_precip_ratio.png`

- Files: 2 | distinct hashes: 2
- Classification: Canonical analysis figure under outputs/ plus web delivery copy. Existing pixel-level audit reports identical decoded pixels despite differing PNG metadata bytes; retain both paths for the current site build. Do not edit the web copy manually.

- `outputs/figures/terrain_0p5deg_cell_tri_vs_precip_ratio.png`
- `web/assets/terrain_0p5deg_cell_tri_vs_precip_ratio.png`

## `terrain_0p5deg_copernicus_slope_median_deg_map.png`

- Files: 2 | distinct hashes: 2
- Classification: Canonical analysis figure under outputs/ plus web delivery copy. Existing pixel-level audit reports identical decoded pixels despite differing PNG metadata bytes; retain both paths for the current site build. Do not edit the web copy manually.

- `outputs/figures/terrain_0p5deg_copernicus_slope_median_deg_map.png`
- `web/assets/terrain_0p5deg_copernicus_slope_median_deg_map.png`

## `terrain_0p5deg_nasadem_slope_median_deg_map.png`

- Files: 2 | distinct hashes: 2
- Classification: Canonical analysis figure under outputs/ plus web delivery copy. Existing pixel-level audit reports identical decoded pixels despite differing PNG metadata bytes; retain both paths for the current site build. Do not edit the web copy manually.

- `outputs/figures/terrain_0p5deg_nasadem_slope_median_deg_map.png`
- `web/assets/terrain_0p5deg_nasadem_slope_median_deg_map.png`

## Operational conclusion

- The 28 groups are explained by different roles, processing parameters, dataset families, or web-delivery requirements; they are not a deletion queue.
- The three CHIRPS pilot data files are the only obvious same-family test-versus-production candidates, but they must remain until script/page references and pilot purpose are closed out.
- The 15 station-density pairs are p05/p25 parameter variants, not redundant duplicates.
- The seven terrain PNG pairs are deployment copies with pixel-equivalent content; use `tools/audit/build_web_asset_deployment.py` for future refreshes.
- The two `index.html` files are separate application roots.
- No original data or application files were changed by this review.
