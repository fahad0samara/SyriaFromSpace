# Terrain association of CHIRPS monthly extreme pixels

A focused terrain analysis sampled Copernicus DEM GLO-30 (public 30 m DSM tiles) at the location of CHIRPS cells that crossed 500 mm monthly precipitation in the 168-month series. Four 1-degree tiles were downloaded (N34/N35 x E035/E036), with SHA-256 manifest; raw tiles remain local and are not committed. This expanded coverage to all 206 threshold-crossing cells.

All 206 CHIRPS cells crossing 500 mm were matched to the sampled DEM tile coverage. The full matched set had mean elevation 494.8 m and mean calculated slope 15.0 degrees. By recurrence:

| Months crossing 500 mm | Matched cells | Mean elevation (m) | Median elevation (m) | Mean slope (degrees) |
|---|---:|---:|---:|---:|
| 1 | 84 | 311.9 | 223.7 | 10.5 |
| 2-4 | 74 | 437.2 | 397.8 | 17.5 |
| 5Ã¢â‚¬â€œ8 | 37 | 717.6 | 743.9 | 19.8 |
| 9Ã¢â‚¬â€œ16 | 11 | 1,090.4 | 1,136.4 | 15.1 |

Spearman rank correlation across all 206 matched cells: recurrence vs elevation **0.566**, recurrence vs slope **0.379**. These are descriptive associations for selected threshold-crossing pixels only, not a test across all basin cells or independent validation. All 206 threshold cells are represented in terrain summaries.

This pattern is consistent with the high-value cells clustering in mountainous/coastal terrain, but does not determine whether the high precipitation estimates are accurate, biased, or caused by orographic effects. Copernicus GLO-30 is a DSM (canopy/buildings may affect heights), and slope calculations here are an approximate local derivative of the 30 m elevation grid; sampled slopes were not reprojected to a metric CRS. Use the association as a diagnostic and avoid causal or validation claims.

Figure: `outputs/figures/chirps_extreme_pixels_terrain_overlay.png`. Data: `chirps_extreme_pixel_dem_samples.csv`, `chirps_extreme_pixel_top30_dem.csv`, `copernicus_dem_extreme_pixel_tile_manifest.csv`. Script: `src/analyze_chirps_extreme_pixel_dem.py`. Source tile data retained locally under `data/external/copernicus_dem_glo30_extremes/` and excluded from repository.

Copernicus DEM documentation: https://doi.org/10.5270/esa-c5d3d65. Product is a digital surface model and GLO-30 public tile access is free under Copernicus terms.

## Local grid-cell context and a necessary qualification

To avoid interpreting only the 206 threshold-crossing cells, the analysis was expanded to every CHIRPS grid cell that could be sampled inside the four downloaded Copernicus tiles. This yielded 712 cells: 206 with at least one month >=500 mm and 506 without such a month. This is a local tile-coverage comparison, not a countrywide or basinwide sample.

| Group | Cells | Mean elevation (m) | Median elevation (m) | Mean slope (degrees) | Median slope (degrees) |
|---|---:|---:|---:|---:|---:|
| At least one month >=500 mm | 206 | 471.3 | 414.0 | 14.9 | 12.7 |
| No month >=500 mm | 506 | 551.4 | 445.0 | 4.1 | 2.1 |

Within this restricted sample, the high-rainfall group had a lower mean elevation but substantially higher slope. Unadjusted two-sided Mann-Whitney tests gave p=0.0053 for elevation and p=7.26e-39 for slope. These p-values are descriptive only: nearby raster cells are spatially autocorrelated, the four-tile window is geographically restricted, and no spatially blocked inference or multiple-testing adjustment was performed.

A key distinction emerged: across all 712 sampled cells, the maximum monthly CHIRPS value was negatively associated with elevation (Spearman rho=-0.354), while among the 206 cells already crossing 500 mm, recurrence frequency was positively associated with elevation (rho=0.566). Thus the data do not support a simplistic statement that higher elevation uniformly produces higher extreme monthly totals. Instead, the threshold-crossing cells are markedly steeper on average, and the subset with repeated threshold crossings tends to occur at higher elevations. Neither relationship establishes physical causation or product accuracy.

The grid context table is `outputs/reports/chirps_terrain_all_grid_cells.csv`; the plot is `outputs/figures/chirps_terrain_grid_context.png`; script: `src/analyze_chirps_terrain_grid_context.py`.

## Exploratory nearby-control matching

A further local comparison paired each high-rainfall cell with a distinct non-threshold cell within 15 km and within 250 m elevation difference. A greedy nearest-candidate procedure produced 59 unique pairs from the 206 high-rainfall cells; the median pair separation was 4.58 km (maximum 14.82 km), and median absolute elevation difference was 83.7 m. This is a constrained exploratory subset, not a representative matched sample of all 206 events.

| Paired metric | High-rainfall cell median | Nearby control median | Median paired difference | Paired Wilcoxon p-value |
|---|---:|---:|---:|---:|
| Slope (degrees) | 7.47 | 4.32 | +0.93 | 0.0226 |
| Maximum monthly CHIRPS (mm) | 538.2 | 463.6 | +78.2 | 2.39e-11 |

The slope difference persists in this limited nearby/elevation-constrained subset, but the effect is smaller than the unadjusted all-cell comparison. The CHIRPS maximum remains higher in the event cells, as expected from how the groups were defined. The matching is greedy rather than globally optimal, only 59 of 206 event cells found a distinct control under both constraints, and spatial dependence remains. P-values should therefore be read as descriptive, not as spatially independent inferential evidence. A separate nearest-neighbour sensitivity allowing control reuse (206 pairs) is retained in `chirps_extreme_nearest_controls_with_replacement.csv`; because controls can repeat and median separation is 11.1 km, it is not treated as independent confirmation.

Outputs: `chirps_extreme_spatial_matched_controls.csv` and `chirps_extreme_nearest_controls_with_replacement.csv`. Scripts: `src/analyze_chirps_spatial_matched_controls.py` and `src/analyze_chirps_nearest_controls_sensitivity.py`.



## Spatial CHIRPSâ€“IMERG comparison over selected extreme-period months

A matched-grid comparison was extended beyond the three previously sampled maximum cells. For the 15 months already downloaded for the three extreme episodes (October 2002â€“April 2003, December 2012, and October 2018â€“April 2019), CHIRPS and GPM IMERG Final V07B were sampled at 712 CHIRPS grid-cell centres covered by the four Copernicus tiles. This produced 10,680 cell-month pairs. IMERG precipitation rate (mm h-1) was multiplied by exact calendar-month hours to obtain monthly accumulation. Each CHIRPS cell was compared with the nearest 0.1-degree IMERG grid cell; this is not a same-resolution or gauge validation.

Across all pairs, Pearson r=0.819 and Spearman rho=0.822. The overall median CHIRPS/IMERG ratio was 1.026 (90th percentile 2.023). The relationship differed substantially by whether a CHIRPS cell had ever crossed 500 mm in the full 168-month CHIRPS record:

| Cell group | Cell-month pairs | Mean CHIRPS (mm) | Mean IMERG (mm) | Median ratio | Median CHIRPSâˆ’IMERG (mm) | Positive-difference share |
|---|---:|---:|---:|---:|---:|---:|
| Never >=500 mm | 7,590 | 105.7 | 119.6 | 0.861 | -11.5 | 34.6% |
| Ever >=500 mm | 3,090 | 277.3 | 168.3 | 1.650 | +75.3 | 94.3% |

The selected high-rainfall cells therefore show a materially larger CHIRPS-to-IMERG ratio in these 15 months than the other cells in the local comparison window. However, this is a deliberately selected time window centred on known CHIRPS extremes, not an independent validation sample. Both products have different spatial resolutions, retrieval and gauge-adjustment procedures, and spatial errors; the nearest-grid-cell comparison is approximate. The 10,680 pairs are also not independent because cells are spatially autocorrelated and repeated across 15 months. No inferential p-values are reported for this descriptive comparison. IMERG gauge-relative weighting medians were similar between groups (73% vs 74%); this field is product metadata, not a station validation score.

The monthly medians vary by month, so the aggregate contrast should not be read as a constant multiplicative bias. The full cell-month table is `outputs/reports/chirps_imerg_spatial_comparison_15months.csv`; figure: `outputs/figures/chirps_imerg_spatial_15months.png`; script: `src/compare_chirps_imerg_spatial_15months.py`.

### Month-by-month consistency check

To reduce the visual dominance of the 10,680 cell-month observations, the ratio contrast was also summarized separately for each calendar month. The median CHIRPS/IMERG ratio in the cells that had ever crossed 500 mm was higher than the median in the other cells in **all 15 of 15 selected months**. The median across-month difference between these two group medians was 0.843 ratio units. This consistency is useful descriptive evidence that the group contrast is not driven by just one extreme month. It is still conditional on the deliberately selected 15-month episode set; the months are not a random independent sample, and this does not establish which product is closer to truth.

Monthly group summaries: `outputs/reports/chirps_imerg_monthly_group_summary.csv`; figure: `outputs/figures/chirps_imerg_monthly_group_ratios.png`.

## Syria-wide CHIRPSâ€“IMERG comparison across the selected extreme episodes

The earlier 712-cell comparison was limited to the local footprint of the four Copernicus DEM tiles. To avoid that geographic restriction, the same 15 already-downloaded IMERG months were re-evaluated across the complete valid CHIRPS Syria grid. The national grid contains 7,428 valid CHIRPS cell centres, including all 206 cells that crossed 500 mm in at least one of the 168 monthly CHIRPS rasters. Each CHIRPS centre was paired with its nearest 0.1-degree IMERG cell. The result is **111,420 cell-month pairs** (7,428 cells Ã— 15 months).

| Cell group | Cells | Cell-month pairs | Median CHIRPS (mm) | Median IMERG (mm) | Median ratio | Median difference (mm) | Positive-difference share |
|---|---:|---:|---:|---:|---:|---:|---:|
| Never >=500 mm in 168-month CHIRPS record | 7,222 | 108,330 | 38.1 | 49.7 | 0.859 | -6.9 | 37.5% |
| At least one month >=500 mm | 206 | 3,090 | 240.2 | 174.1 | 1.650 | +75.3 | 94.3% |

Across all 111,420 pairs, Pearson r=0.790 and Spearman rho=0.721. The median CHIRPS/IMERG ratio was 0.859 in the non-threshold group and 1.650 in the threshold group. The threshold-group median ratio exceeded the non-threshold-group median in **15 of 15 months**; the median month-specific difference between the two group medians was 0.952 ratio units. Median IMERG gauge-relative weighting was 73% in the threshold group and 64% in the non-threshold group. This metadata does not constitute a validation score or station-density measure.

This national-grid result supersedes the 712-cell local-footprint analysis as the broader spatial comparison for these same selected months. It confirms that the contrast is not merely an artefact of restricting the sample to the DEM tile footprint. However, the time window remains deliberately selected around known CHIRPS extremes, so this is still not an independent temporal validation. Cell-months are spatially and temporally dependent; no p-values are used. The products differ in native resolution and algorithms, and nearest-cell matching is approximate. The result identifies a strong product disagreement concentrated in cells with recurrent CHIRPS extremes; it does **not** determine which product is closer to observed rainfall.

Outputs: `outputs/reports/chirps_imerg_spatial_comparison_15months_full_syria.csv` (cell-month table), `outputs/reports/chirps_imerg_monthly_group_summary_full_syria.csv`, and `outputs/reports/chirps_imerg_per_cell_summary_full_syria.csv`. Figures: `outputs/figures/chirps_imerg_syriawide_15months.png` and `outputs/figures/chirps_imerg_syriawide_ratio_groups.png`. Reproducible scripts: `src/compare_chirps_imerg_full_syria_15months.py` and `src/plot_chirps_imerg_syriawide.py`.

## Spatial-dependence and month-level robustness checks

The 111,420 cell-month pairs are not independent observations. Adjacent CHIRPS cells share spatial structure, and each grid cell is observed repeatedly. To avoid treating the raw pair count as an inferential sample size, the comparison was additionally summarized by month and by spatial blocks.

### Month-level consistency

For each of the 15 selected months, the median CHIRPS/IMERG ratio was calculated separately for cells that had ever exceeded 500 mm in the full 168-month CHIRPS record and for all other cells. The extreme-cell group's median ratio was higher in **15/15 months**. The median month-specific gap between the two group medians was 0.952 ratio units. The median month-specific gap in CHIRPS-minus-IMERG differences was +73.8 mm. These 15 months are the temporal units available here, but they are selected extreme-period months and are not a random or independent climatological sample.

### Spatial block bootstrap and scale sensitivity

Grid-cell observations were aggregated into geographic blocks, and the distribution of block-level median ratios was compared between the two groups. A reproducible 10,000-replicate bootstrap resampled spatial blocks within each group (seed 20261129). The estimated difference in median block-level ratio (extreme minus non-extreme) remained positive across four block widths:

| Block width | Blocks containing extreme cells | Blocks containing non-extreme cells | Blocks containing both groups | Difference in median block ratio | 95% spatial-block bootstrap interval |
|---:|---:|---:|---:|---:|---:|
| 0.10Â° | 67 | 1,882 | 20 | 0.750 | 0.638 to 0.809 |
| 0.25Â° | 17 | 338 | 11 | 0.722 | 0.545 to 0.901 |
| 0.50Â° | 6 | 100 | 6 | 0.686 | 0.495 to 0.867 |
| 1.00Â° | 4 | 34 | 4 | 0.676 | 0.504 to 0.850 |

The block bootstrap is a spatial heterogeneity/sensitivity diagnostic, not a formal confidence interval for the wider climate or product population. Block sizes are approximate geographic degrees, not equal-area projected cells. At 0.5Â° and 1.0Â°, only six and four blocks respectively contain extreme cells, so those coarser results are especially sensitive to a small number of spatial clusters. The bootstrap does not remove the selected-month limitation, product algorithm differences, nearest 0.1Â° IMERG-cell matching, or possible systematic errors in either product. No p-values or claims of statistical validation are made.

The consistent sign across months and block widths supports the descriptive finding that CHIRPS/IMERG disagreement is concentrated in the subset of cells with recurrent high CHIRPS totals. It still cannot establish which rainfall product is more accurate. An independently selected time sample and independent gauge observations are needed for that.

New reproducible scripts: `src/analyze_chirps_imerg_spatial_block_robustness.py`, `src/analyze_chirps_imerg_block_size_sensitivity.py`, and `src/plot_chirps_imerg_robustness.py`. Tables: `outputs/reports/chirps_imerg_monthly_contrast_full_syria.csv`, `outputs/reports/chirps_imerg_spatial_block_contrast_full_syria.csv`, `outputs/reports/chirps_imerg_spatial_block_bootstrap_summary.csv`, and `outputs/reports/chirps_imerg_spatial_block_size_sensitivity.csv`. Figures: `outputs/figures/chirps_imerg_monthly_ratio_gap.png` and `outputs/figures/chirps_imerg_block_size_sensitivity.png`.

## Extended temporal comparison with NASA POWER MERRA-2 (168 months)

Because acquiring additional IMERG monthly files from the archive mirror was unreliable, a separate full-period comparison was added using NASA POWER's monthly point API and its `PRECTOTCORR` parameter. The API response identifies **MERRA-2** as the source and reports the parameter in mm/day. Values were converted to monthly accumulations by multiplying by the number of calendar days in each month. Source endpoint: `https://power.larc.nasa.gov/api/temporal/monthly/point` (request parameters: `PRECTOTCORR`, `community=AG`, 2001â€“2025). The downloaded point responses are retained locally for reproducibility but are not committed to the repository.

A regular 0.5-degree latitude/longitude sampling lattice was intersected with the CHIRPS raster footprint, yielding **76 sample locations**. At those locations, CHIRPS was sampled for the **168 available monthly layers from October 2001 through April 2025** (seven months per hydrological year; October-April only), producing **12,768 matched point-month pairs**. This is not a continuous 12-month-per-year record: May-September CHIRPS layers are not present in this comparison archive, so no dry-season or full-calendar-year conclusions are drawn. The comparison uses point samples, not a complete area-weighted national average; the sampling lattice is coarse relative to the CHIRPS grid, and POWER/MERRA-2 is a different, coarser gridded meteorological product.

Across the 168 available October-April monthly layers, the median of the monthly cross-location Pearson correlations was **0.697** and the median Spearman correlation was **0.649**. The median point-month CHIRPS/MERRA-2 ratio was **1.197**, and the median monthly cross-location ratio was above 1 in **61.3% of months**. These are descriptive summaries; the repeated point-month pairs are spatially and temporally dependent, so no p-values are interpreted.

The 15 previously selected extreme-period months were compared with the other 153 months at the same 76 locations:

| Period | Point-month pairs | Median CHIRPS (mm) | Median MERRA-2 (mm) | Median CHIRPS/MERRA-2 ratio | Median difference (mm) | CHIRPS higher share |
|---|---:|---:|---:|---:|---:|---:|
| 15 selected extreme-period months | 1,140 | 38.93 | 35.10 | 1.241 | +7.03 | 63.0% |
| Other 153 months | 11,628 | 22.84 | 18.98 | 1.195 | +3.13 | 57.4% |

The difference between these two period-level median ratios is modest (1.241 versus 1.195). This suggests that CHIRPS being somewhat higher than MERRA-2 at the sampled locations is not confined to the 15 previously selected extreme-period months. It does not validate the specific extreme CHIRPS pixels.

As a broader spatial sensitivity check, the 16 locations in the top 20% of sampled points ranked by their 168-month median CHIRPS precipitation had a median climatological CHIRPS/MERRA-2 ratio of **1.492**, compared with **1.162** for the other 60 locations. This grouping is defined from CHIRPS itself and is descriptive, not an independent event classification. Only two of the 76 coarse sample locations crossed 500 mm in any CHIRPS month; this illustrates why the coarse point lattice cannot represent the full population of 206 high-resolution extreme CHIRPS cells identified in the raster recurrence analysis.

**Interpretation:** this adds a second, temporally complete gridded comparison to the IMERG analysis. It shows moderate month-by-month spatial co-variation and a modest overall CHIRPS-high tendency at the sampled locations, with a larger ratio in the wetter CHIRPS climatological sample. MERRA-2 is not ground truth, and neither this comparison nor the IMERG comparison establishes which product is more accurate. Independent gauge observations and a broader, spatially representative validation design remain necessary.

Reproducible scripts: `src/download_nasa_power_merra2_syria_grid.py`, `src/compare_chirps_nasa_power_merra2_monthly.py`, `src/analyze_chirps_nasa_power_merra2_temporal_robustness.py`, and `src/plot_chirps_nasa_power_merra2.py`. Tables: `outputs/reports/nasa_power_merra2_monthly_syria_grid.csv`, `outputs/reports/chirps_nasa_power_merra2_point_month_comparison.csv`, `outputs/reports/chirps_nasa_power_merra2_monthly_group_summary.csv`, `outputs/reports/chirps_nasa_power_merra2_point_climatology.csv`, and `outputs/reports/chirps_nasa_power_merra2_monthly_metrics.csv`. Figures: `outputs/figures/chirps_nasa_power_merra2_spatial_scatter.png` and `outputs/figures/chirps_nasa_power_merra2_monthly_series.png`.



## Hydrological wet-season comparison (October-April)

The 168 CHIRPS layers in the paired archive represent seven months per hydrological year, not a complete calendar-month sequence. To compare like-for-like seasonal accumulation, October-December of year *t* were combined with January?April of year *t+1*. This yields 24 complete wet seasons (2001-02 through 2024-25), each paired at the same 76 coarse sample locations: **1,824 point-season totals**. No May-September data are available in this CHIRPS comparison archive, so a dry-season comparison is not possible from these files.

Across the 24 seasons, the median seasonal spatial Pearson correlation was **0.792** (range **0.560 to 0.930**) and the median Spearman correlation was **0.812**. Across the 1,824 point-season pairs, the median CHIRPS/MERRA-2 seasonal-total ratio was **1.197**, the median CHIRPS-minus-MERRA-2 difference was **+29.2 mm**, and CHIRPS was higher in **64.1%** of point-seasons. The direction and magnitude were not stable across years: the median seasonal ratio ranged from **0.598** (2020) to **2.022** (2010), and some seasons had median ratios below 1 (including 2015, 2020-21, and 2023-25). Thus the overall CHIRPS-high tendency is not universal and should not be applied as a fixed correction factor.

The seasonal correlation describes spatial pattern agreement across the 76 sample locations within each season; it is not a temporal correlation, validation statistic, or estimate of national rainfall accuracy. The locations are a coarse regular sampling lattice intersected with the CHIRPS footprint, not an area-weighted sample. Both products are gridded estimates with different resolutions and algorithms, and neither is treated as ground truth. The results remain descriptive and cannot establish which product is more accurate.

Seasonal outputs: `outputs/reports/chirps_merra2_wet_season_point_totals.csv` and `outputs/reports/chirps_merra2_wet_season_metrics.csv`. Figure: `outputs/figures/chirps_merra2_wet_season_diagnostics.png`. Reproducible scripts: `src/analyze_chirps_nasa_power_merra2_seasonal.py` and `src/plot_chirps_nasa_power_merra2_seasonal.py`.


## Three-product comparison at common locations: CHIRPS, IMERG and MERRA-2

A common-location comparison was constructed to examine how the three gridded precipitation products relate spatially over the **15 months** for which the full-Syria CHIRPS-IMERG comparison is available. The 15 months are a selected set concentrated in previously identified CHIRPS high-precipitation periods (October 2002-April 2003, December 2012, and October 2018-April 2019); they are not a random or continuous sample of the 2001-2025 record. The comparison therefore tests cross-product spatial consistency for these selected months only.

The common panel contains **76 locations x 15 months = 1,140 point-month triplets**. These are the same 0.5-degree sampling-lattice locations used in the CHIRPS-POWER/MERRA-2 analysis. For each location, the nearest CHIRPS grid-cell centre in the full-Syria IMERG comparison was selected; the maximum centre-to-sample distance was **0.0354 degrees**. A strict join check confirmed that the CHIRPS values in the two source tables were identical at all 1,140 matched records (maximum absolute difference 0). IMERG values were inherited from the existing CHIRPS-grid comparison, in which the nearest IMERG grid cell had been sampled; MERRA-2 monthly precipitation was converted from mm/day to monthly accumulation using calendar-month length.

### Pairwise spatial pattern agreement

For each month, Pearson and Spearman correlations were calculated across the 76 locations. The median of the 15 monthly Pearson correlations was **0.852** for CHIRPS-IMERG (range **0.565-0.956**), **0.715** for CHIRPS-MERRA-2 (range **0.180-0.920**), and **0.842** for IMERG-MERRA-2 (range **0.669-0.944**). Median monthly Spearman correlations were **0.799**, **0.669**, and **0.857**, respectively. The CHIRPS-MERRA-2 spatial relationship was notably weaker in November 2018 (Pearson r **0.180**), illustrating that spatial agreement varies materially by month.

The median across months of each pair's monthly median precipitation ratio was **0.857** (CHIRPS/IMERG), **1.145** (CHIRPS/MERRA-2), and **1.517** (IMERG/MERRA-2). These ratios are descriptive comparisons of product magnitudes, not calibration coefficients. The product medians across all 1,140 point-month records were **38.9 mm** for CHIRPS, **50.5 mm** for IMERG, and **35.1 mm** for MERRA-2. The products therefore do not share a stable magnitude ordering across all months and locations.

### Three-product spatial signal

To compare spatial patterns without treating absolute magnitudes as interchangeable, each product's value at each location was divided by that product's own 76-location spatial median for the same month. In **395/1,140 (34.6%)** point-months, all three products placed the location above their respective monthly spatial medians; in **394/1,140 (34.6%)**, all three placed it at or below their respective medians; the remaining **351/1,140 (30.8%)** had a mixed signal. Across locations, the most frequent class over the 15 selected months was the all-three-below class at 32 locations, all-three-above at 30 locations, and mixed at 14 locations. This is a relative spatial-ranking diagnostic, not a rainfall event verification or a measure of absolute agreement.

### Interpretation and limits

The analysis supports a qualified conclusion: CHIRPS and IMERG generally show stronger spatial correspondence with each other than CHIRPS and MERRA-2 do in this particular common-location subset, while IMERG and MERRA-2 also show substantial spatial rank correspondence. Nevertheless, monthly pairwise correlations and median ratios vary, and roughly 31% of point-months have a mixed above/below-median signal. No product can be designated as correct from this comparison. The three products have different algorithms, spatial resolutions, input data and temporal processing. MERRA-2 is a reanalysis, IMERG is a satellite precipitation estimate with gauge-related adjustment, and CHIRPS is a satellite-gauge blended product; none is independent ground truth here.

The 15 months were selected around CHIRPS extremes, the 76 locations form a coarse regular sampling lattice rather than an area-weighted national sample, and repeated locations/months are dependent. The full-Syria IMERG analysis and the coarse common-location comparison also answer different spatial questions. No p-values, confidence claims, causal interpretations, or national bias correction are warranted. Independent rain-gauge observations and broader temporally representative sampling would be needed for validation.

Reproducible scripts: `src/analyze_chirps_imerg_merra2_three_product_consensus.py` and `src/plot_chirps_imerg_merra2_three_product_consensus.py`. Outputs: `outputs/reports/chirps_imerg_merra2_three_product_point_month.csv`, `outputs/reports/chirps_imerg_merra2_three_product_monthly_metrics.csv`, `outputs/reports/chirps_imerg_merra2_three_product_pair_summary.csv`, and `outputs/reports/chirps_imerg_merra2_three_product_location_summary.csv`, and `outputs/reports/chirps_imerg_merra2_three_product_value_summary.csv`. Figures: `outputs/figures/chirps_imerg_merra2_three_product_monthly_agreement.png` and `outputs/figures/chirps_imerg_merra2_three_product_spatial_consensus.png`.


## IMERG spatial interpolation sensitivity

The three-product common-location analysis was further checked for sensitivity to how the 0.1-degree IMERG grid is sampled. The original comparison inherited IMERG values sampled at the nearest IMERG grid cell to each selected CHIRPS 0.05-degree cell centre. The 76 CHIRPS/MERRA-2 sample coordinates lie on a 0.5-degree lattice and are offset from the CHIRPS cell centres by approximately **0.0354 degrees**. To isolate this grid-registration effect, IMERG was re-extracted directly from the original V07B HDF5 monthly files at the 76 sample coordinates using (1) nearest-neighbour extraction at the 0.5-degree sample coordinate and (2) bilinear interpolation from the four surrounding IMERG grid cells. Both use the original IMERG monthly mean precipitation rate (mm/hr) multiplied by calendar-month hours to produce monthly accumulation (mm). The legacy CHIRPS-cell-centre nearest-neighbour values were retained as a third comparator.

Across the 15 months, the median monthly spatial Pearson correlation for CHIRPS-IMERG was **0.872** with nearest-neighbour sampling at the 0.5-degree locations and **0.873** with bilinear interpolation, compared with **0.852** under the original CHIRPS-cell-centre sampling. The corresponding IMERG-MERRA-2 median monthly Pearson correlations were **0.822**, **0.830**, and **0.842**. Median monthly CHIRPS/IMERG ratios were **0.904**, **0.892**, and **0.857**, respectively; median monthly IMERG/MERRA-2 ratios were **1.474**, **1.495**, and **1.517**. These shifts are modest relative to the month-to-month variability, and the broad pairwise spatial correspondence remains.

At point-month level, bilinear IMERG differed from the legacy CHIRPS-cell-centre nearest-neighbour value by a median absolute **2.16 mm** (95th percentile **10.42 mm**); direct nearest-neighbour extraction at the 0.5-degree sample coordinates differed by a median absolute **2.23 mm**. Bilinear and direct-nearest values at the 0.5-degree sample coordinates differed by a median absolute **1.49 mm**. This confirms that grid registration and interpolation affect individual values, but do not overturn the broad cross-product spatial-pattern result. Bilinear interpolation is not assumed to be more accurate; it is a sampling sensitivity alternative, not validation.

The sensitivity analysis still uses the same selected 15 months and 76 locations. It does not remove selection bias, spatial dependence, differences in product algorithms/resolutions, or the absence of independent ground observations.

Reproducible script: `src/analyze_imerg_interpolation_sensitivity.py`; plotting script: `src/plot_imerg_interpolation_sensitivity.py`. Outputs: `outputs/reports/chirps_imerg_merra2_imerg_interpolation_sensitivity.csv`, `outputs/reports/chirps_imerg_merra2_imerg_interpolation_sensitivity_summary.csv`, and the three method-specific monthly metric CSVs. Figure: `outputs/figures/imerg_interpolation_sensitivity_three_product.png`.


## Geographic coverage of the 76-location three-product sample

The geographic representativeness of the 76-location, 0.5-degree common sample was audited against the HDX COD-AB Syria ADM1 governorate boundaries. Each unique sample coordinate was assigned to the polygon containing it (`within` predicate); all 76 locations were assigned exactly once and none fell outside the ADM1 polygons. The resulting coverage is strongly uneven: 12 of 14 governorates contain at least one sample location, while Damascus and Quneitra contain none. Homs contains 16 locations (21.1% of the sample); Deir-ez-Zor and Rural Damascus contain 11 each; Aleppo 9; Al-Hasakeh 8; Ar-Raqqa 7; Hama 4; As-Sweida and Idleb 3 each; Dar'a 2; and Lattakia and Tartous 1 each.

The 15-month panel therefore corresponds to 240 records in Homs, 165 each in Deir-ez-Zor and Rural Damascus, 135 in Aleppo, 120 in Al-Hasakeh, 105 in Ar-Raqqa, 60 in Hama, 45 each in As-Sweida and Idleb, 30 in Dar'a, and 15 each in Lattakia and Tartous; Damascus and Quneitra have no records. These are repeated observations at the same fixed coordinates, not independent governorate samples. A governorate with one or two locations cannot support a meaningful within-governorate spatial correlation or a stable product comparison. Even governorates with more locations remain represented by a sparse, regular lattice rather than a probability sample.

The nearest-neighbour spacing among the 76 sample coordinates is approximately 48.2 km (EPSG:6933 projected distance), consistent with the nominal 0.5-degree sampling lattice. This regular spacing does not imply equal area representation or complete coverage of local terrain and rainfall gradients. In particular, the two unsampled governorates and the one- or two-location coastal/Dar'a representation make a detailed 14-governorate comparison unsuitable. The current three-product results should remain a national-scale, coarse-lattice diagnostic for the selected 15 months, not governorate-level validation or a governorate ranking. No attempt was made to infer missing governorate values or interpolate the sample.

Coverage table: `outputs/reports/three_product_sample_governorate_coverage.csv`; point spacing table: `outputs/reports/three_product_sample_location_spacing.csv`; map: `outputs/figures/three_product_sample_governorate_coverage.png`. Reproducible script: `src/analyze_three_product_sample_coverage.py`. Boundaries are the project COD-AB v02 ADM1 analytical polygons; they are used here for spatial assignment and do not imply a legal sovereignty claim.

## Initial local-archive DEM coverage audit (superseded by the cloud-catalog extension)

The initial local-only coverage audit screened a proposed elevation-stratified sensitivity analysis against the Copernicus GLO-30 files then retained in the project. The local archive contains four DSM tiles (N34/E035, N34/E036, N35/E035, and N35/E036). Only **6 of the 76** fixed 0.5-degree CHIRPS/MERRA-2 sample locations fall within those tile footprints (**7.9%**); the remaining 70 locations are not covered by the available DEM files. This was a coverage audit, not an elevation analysis; it describes the four-tile local archive at that stage, not the subsequently expanded cloud-accessible coverage.

Because the DEM subset is geographically incomplete and the six covered points cannot represent the full sampling lattice, no elevation quartiles, elevationâ€“precipitation correlations, or terrain-stratified product comparisons were calculated. The Copernicus DSM also represents a surface model and may include vegetation and built structures rather than bare-earth elevation. Expanding the DEM archive to cover all 76 locations (or selecting a consistently available independent terrain product) would be required before such an analysis could be considered. No missing elevations were inferred or interpolated.

Coverage table: `outputs/reports/three_product_sample_dem_tile_coverage.csv`; summary: `outputs/reports/three_product_sample_dem_coverage_summary.csv`. Reproducible audit: `src/audit_three_product_dem_coverage.py`.


## Full-sample Copernicus DEM GLO-30 coverage and elevation sensitivity

### Data access and sampling

The initial local-file audit above was superseded by a complete STAC search of the Microsoft Planetary Computer `cop-dem-glo-30` collection. The collection search returned all 26 one-degree Copernicus DEM GLO-30 tiles required by the fixed 76-location, 0.5-degree CHIRPS/MERRA-2 sampling lattice. Values were read from cloud-optimised GeoTIFF assets using signed, byte-range requests; no full raw tiles were downloaded or committed. The resulting elevation table covers **76/76 locations (100%)**.

Each location was assigned the value of the native 1-arcsecond (~30 m) DSM pixel containing its coordinate. No spatial interpolation, void filling, or elevation imputation was applied. Elevations range from **161.6 to 2,098.9 m**, with a median of **437.7 m**. The six locations that overlap the four previously retained local tiles were independently sampled from the cloud collection and matched their local raster values exactly (maximum absolute difference **0.0 m**). This is a pixel-value consistency check for those six overlaps, not independent validation of the DEM itself.

Copernicus DEM GLO-30 is a digital surface model (DSM), not a bare-earth digital terrain model; vegetation and built structures may affect the reported surface height. The product is based on TanDEM-X observations and is distributed in 1-arcsecond tiles. Product documentation and access conditions should be consulted for any reuse or redistribution.

### Exploratory elevation association

The elevation values were joined to the existing 24 wet-season point panels (2001â€“02 through 2024â€“25), yielding 1,824 point-season records. To avoid treating 24 repeated seasonal observations at a location as 24 independent spatial sites, the primary association analysis first reduced each location to its 24-season median CHIRPS/MERRA-2 ratio and median precipitation difference, then compared those 76 location summaries with DSM elevation.

The location-level Spearman association was close to zero for both the median ratio (**rho = 0.040**) and median difference (**rho = 0.088**). Excluding the single highest-elevation sample point (36.5Â°E, 34.0Â°N; 2,098.9 m) did not materially change these values (rho = **0.036** for median ratio; **0.063** for median difference). The Theilâ€“Sen descriptive slopes were approximately **+0.009 ratio units per 100 m** and **+1.68 mm in median difference per 100 m**; these are descriptive slopes, not causal effects.

For a simple grouped view, the 76 locations were divided into four equal-count elevation groups (19 locations each). Median CHIRPS/MERRA-2 ratios were **1.186**, **1.141**, **1.158**, and **1.304** from the lowest to highest elevation quartile, respectively. This is not a monotonic gradient. The median seasonal Spearman coefficient across the 24 individual wet seasons was **0.031**, ranging from **-0.350 to +0.376**; 14 seasons were positive and 10 negative. The sign and strength varied between seasons rather than showing a stable elevation relationship.

The appropriate interpretation is therefore **no clear monotonic elevation association in this 76-location sample**. The slightly higher median ratio in the highest quartile is not sufficient evidence of an orographic product bias: the quartile includes the highest-elevation site, the sample is a coarse regular lattice rather than an area-weighted national sample, nearby sites and seasons are spatially/temporally dependent, and MERRA-2 is a reanalysis comparator rather than ground truth. These analyses do not validate either precipitation product, establish a causal terrain effect, or replace gauge-based evaluation.

### Reproducibility outputs

- Builder: `src/build_three_product_sample_copdem_elevation.py` (requires `planetary-computer`, `requests`, and `rasterio`; queries STAC and reads COG byte ranges without bulk tile downloads)
- Analysis: `src/analyze_chirps_merra2_elevation_association.py`
- Point elevations and tile/pixel provenance: `outputs/reports/three_product_sample_copdem_glo30_elevation.csv`
- Coverage and source summary: `outputs/reports/three_product_sample_copdem_glo30_coverage_summary.csv`
- Location-level 24-season medians: `outputs/reports/chirps_merra2_location_median_by_elevation.csv`
- Elevation quartile summary: `outputs/reports/chirps_merra2_elevation_quartile_summary.csv`
- Season-specific associations: `outputs/reports/chirps_merra2_elevation_seasonal_association.csv`
- Overall association and sensitivity summary: `outputs/reports/chirps_merra2_elevation_association_summary.csv`
- Cloud/local pixel consistency check: `outputs/reports/three_product_sample_copdem_local_overlap_check.csv`
- Spatial sample map: `outputs/figures/copdem_glo30_common_sample_elevation_map.png`
- Location-level association plot: `outputs/figures/chirps_merra2_elevation_ratio_by_location.png`
- Season-to-season association plot: `outputs/figures/chirps_merra2_elevation_seasonal_association.png`

### Data references

- European Space Agency / Copernicus, *Copernicus DEM â€“ Global and European Digital Elevation Model*, product overview and access conditions: https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
- Copernicus DEM product DOI: https://doi.org/10.5270/ESA-c5d3d65
- Microsoft Planetary Computer STAC collection: https://planetarycomputer.microsoft.com/api/stac/v1/collections/cop-dem-glo-30
- Access date for the STAC catalogue and assets: 2026-11-29.


## Alternative elevation product cross-check with NASADEM

To test whether the elevation pattern depends on the selected Copernicus DEM product, the same 76 sample coordinates were extracted from NASADEM HGT v001 through the Microsoft Planetary Computer `nasadem` STAC collection. The alternative product also covers **76/76 locations (100%)**, using 26 one-degree tiles and one native 1-arcsecond pixel per coordinate, with no interpolation or bulk tile downloads.

Across the 76 paired sites, Copernicus DEM GLO-30 and NASADEM elevations have a Spearman rank correlation of **0.9998** and Pearson correlation of **0.99996**. All **76 of 76** locations remain in the same equal-count elevation quartile under both products. The median absolute numeric difference is **1.22 m** (maximum **11.44 m**); the median signed NASADEM-minus-Copernicus difference is **-0.29 m**.

The numeric height differences must not be interpreted as a direct accuracy test: NASADEM merged elevations are referenced to the **EGM96** geoid, whereas Copernicus DEM GLO-30 uses **EGM2008**. No vertical datum transformation was applied. The very high rank agreement and identical quartile membership support the robustness of the sample's relative elevation ordering, not the absolute accuracy of either dataset.

Using NASADEM elevation instead of Copernicus DEM also leaves the exploratory precipitation-product association close to zero: Spearman rho is **0.042** for NASADEM elevation versus each location's 24-season median CHIRPS/MERRA-2 ratio, compared with **0.040** using Copernicus DEM. The corresponding elevation-versus-median-difference coefficient is **0.088** with NASADEM and **0.088** with Copernicus DEM. Thus, the finding of no clear monotonic elevation association is insensitive to this alternative elevation surface for the current 76-site sample.

NASADEM is a reprocessing of SRTM and incorporates auxiliary data and void fills from other elevation products, including ASTER and PRISM. Copernicus DEM also uses auxiliary elevation sources to fill some gaps. Shared source dependencies may therefore exist; NASADEM is an alternative-product consistency check, not fully independent ground validation. Neither product substitutes for surveyed elevations or ground-control measurements.

Reproducibility outputs:

- NASADEM sampler: `src/build_three_product_sample_nasadem_elevation.py`
- Cross-product analysis: `src/analyze_copdem_nasadem_elevation_crosscheck.py`
- NASADEM point elevations and tile provenance: `outputs/reports/three_product_sample_nasadem_elevation.csv`
- NASADEM coverage and source summary: `outputs/reports/three_product_sample_nasadem_coverage_summary.csv`
- Paired Copernicus/NASADEM point table: `outputs/reports/copdem_nasadem_elevation_crosscheck_points.csv`
- Cross-check summary: `outputs/reports/copdem_nasadem_elevation_crosscheck_summary.csv`
- Cross-product elevation plot: `outputs/figures/copdem_nasadem_elevation_crosscheck.png`

Data references:

- NASA/USGS LP DAAC, *NASADEM User Guide*, January 2025: https://lpdaac.usgs.gov/documents/2237/NASADEM_User_Guide_V13.pdf
- NASADEM HGT v001 product DOI: https://doi.org/10.5067/MEaSUREs/NASADEM/NASADEM_HGT.001
- NASADEM collection hosted by Microsoft Planetary Computer: https://planetarycomputer.microsoft.com/api/stac/v1/collections/nasadem
- Access date for the STAC catalogue and assets: 2026-11-29.


## Local slope and terrain-ruggedness sensitivity across the 76-site comparison lattice

### Purpose and scale

The 76 common CHIRPSâ€“NASA POWER/MERRA-2 sample coordinates were used to extract local terrain metrics independently from Copernicus DEM GLO-30 and NASADEM HGT v001. For each coordinate, a **3 Ã— 3 native 1-arcsecond neighbourhood** was assembled from the relevant cloud-optimised DEM tiles, including adjacent tiles at tile boundaries. No complete raw DEM tiles were downloaded for this analysis. The resulting terrain metrics describe the immediate neighbourhood around each sample coordinate; they are not 0.5-degree cell averages or summaries of the surrounding landscape.

Slope was calculated in degrees with the Horn 3 Ã— 3 finite-difference estimator, using latitude-adjusted eastâ€“west pixel spacing and northâ€“south pixel spacing. Terrain ruggedness was calculated using the Riley et al. (1999) root-sum-square form: the square root of the sum of squared elevation differences between the centre cell and its eight neighbours. Two additional diagnostics were retained: population standard deviation across the 3 Ã— 3 window and topographic position (centre elevation minus the mean of the eight surrounding cells). The Horn estimator follows Horn (1981); the Riley TRI expression follows the original paper's displayed equation. [Horn (1981), DOI: 10.1109/PROC.1981.11918](https://doi.org/10.1109/PROC.1981.11918); [Riley et al. (1999), original article](https://arc.lib.montana.edu/ojs/index.php/IJS/article/view/1794/1457).

### Terrain values and cross-product agreement

Both DEMs supplied complete 3 Ã— 3 neighbourhoods for **76/76 locations**. Median local slope was **1.05Â°** (interquartile range 0.58â€“2.08Â°) in Copernicus DEM GLO-30 and **1.96Â°** (1.09â€“3.10Â°) in NASADEM. Median Riley TRI was **1.64 m** (0.95â€“2.69 m) and **3.46 m** (2.65â€“5.50 m), respectively. Median 3 Ã— 3 elevation standard deviation was 0.50 m in Copernicus and 1.05 m in NASADEM.

The local terrain metrics are **not interchangeable between these two elevation products**. Across the 76 sites, Copernicus-versus-NASADEM Spearman rank correlations were **0.436 for slope**, **0.331 for TRI**, **0.371 for local elevation standard deviation**, and **0.283 for TPI**. The corresponding Pearson correlations were higher for slope, TRI, and standard deviation (0.882, 0.850, and 0.893), indicating that broad numeric variation is more similar than the site ranking. Exact equal-count quartile agreement was only 36.8% for slope, 38.2% for TRI, 42.1% for standard deviation, and 32.9% for TPI. This contrasts with the near-identical elevation rank ordering reported in the preceding NASADEM cross-check. Local derivatives amplify differences in source surface, interpolation, quantisation, and pixel neighbourhood; Copernicus is a digital surface model, while NASADEM is a merged elevation product. The weak rank agreement is a warning against treating one product's 30-metre local slope or ruggedness ranking as verified by the other.

### Association with the CHIRPSâ€“MERRA-2 precipitation difference

The 168-month point panel was aggregated into 24 complete Octoberâ€“April wet seasons (2002â€“2025), each containing seven months at each of the 76 locations: **1,824 location-season records**. The response variable was the location's median seasonal-total ratio (CHIRPS/MERRA-2) across the 24 seasons, with the median seasonal-total difference analysed separately. The newly reconstructed seasonal totals were cross-checked against the existing `chirps_merra2_wet_season_point_totals.csv`: all 1,824 coordinate-season records matched exactly for CHIRPS totals, MERRA-2 totals, ratios, and differences.

Across locations, the Spearman correlation between local slope and the 24-season median CHIRPS/MERRA-2 ratio was weak: **âˆ’0.106** using Copernicus slope and **âˆ’0.059** using NASADEM slope. For Riley TRI, the corresponding correlations were **âˆ’0.071** and **+0.022**. For local elevation standard deviation, they were **âˆ’0.088** and **+0.010**. Correlations with the median precipitation difference were also close to zero (absolute Spearman values no greater than 0.090 for slope, TRI, or local standard deviation). TPI produced different signs between DEM products and is not a stable explanatory signal in this sample.

Season-by-season checks did not reveal a stable slope relationship. Across the 24 seasons, the median across-site Spearman correlation between slope and the CHIRPS/MERRA-2 ratio was **âˆ’0.134** for Copernicus and **âˆ’0.096** for NASADEM. The Copernicus coefficient was negative in 18 seasons and positive in six; NASADEM was negative in 19 and positive in five. For the absolute seasonal difference in millimetres, median correlations were **+0.022** and **+0.001**, respectively. The direction and magnitude therefore vary by season and do not support a consistent local-slope explanation.

### Spatial-block resampling sensitivity

To avoid treating nearby sample points as independent observations, 5,000 spatial-block bootstrap replicates were generated from the 76 location-level median ratios (seed 20261129). At 1-degree block width, 26 occupied blocks were resampled; at 2-degree width, only nine blocks were available. For slope, the 1-degree block-bootstrap 95% percentile intervals were **âˆ’0.373 to +0.165** (Copernicus) and **âˆ’0.333 to +0.220** (NASADEM). At 2-degree width they were **âˆ’0.397 to +0.182** and **âˆ’0.378 to +0.277**. The intervals for TRI and local standard deviation also crossed zero at both block widths. These are spatial sensitivity intervals for this sample, not formal population confidence intervals; the small number of 2-degree blocks makes those results particularly coarse.

### Interpretation and limitations

Within this **76-point, 0.5-degree sampling lattice**, the immediate 3 Ã— 3 terrain neighbourhood does not show a robust monotonic relationship with the spatial CHIRPS/MERRA-2 precipitation-product ratio or difference. The result is insensitive to which of the two DEMs is used for the broad conclusion, even though the local slope and ruggedness rankings themselves differ appreciably between DEM products.

This is not evidence that terrain is unimportant to rainfall. A 3 Ã— 3 native-pixel terrain derivative represents a neighbourhood of roughly tens of metres, whereas the precipitation comparison samples products on a much coarser 0.5-degree lattice. That support mismatch, sparse point coverage, spatial dependence, DEM surface/algorithm differences, and the absence of gauge-based precipitation validation limit the inference. A more appropriate next-scale test would aggregate terrain distributions (for example, median and upper-quantile slope/ruggedness) over the full precipitation grid-cell footprint, rather than interpreting the point-centred 3 Ã— 3 metric as representative of a 0.5-degree area. No causal or product-accuracy claim is made.

Reproducibility outputs:

- Terrain metric extraction from both DEMs: `src/build_common_sample_terrain_metrics.py`
- Terrainâ€“precipitation association analysis: `src/analyze_terrain_precipitation_associations.py`
- Spatial-block bootstrap: `src/analyze_terrain_spatial_block_bootstrap.py`
- Copernicus terrain metrics (76 sites): `outputs/reports/three_product_sample_copernicus_terrain_metrics.csv`
- NASADEM terrain metrics (76 sites): `outputs/reports/three_product_sample_nasadem_terrain_metrics.csv`
- Paired terrain metrics: `outputs/reports/copdem_nasadem_terrain_metrics_paired.csv`
- 76 Ã— 24 point-season panel: `outputs/reports/chirps_merra2_point_season_terrain_panel.csv`
- Terrain association summary: `outputs/reports/chirps_merra2_terrain_association_summary.csv`
- DEM terrain-metric agreement: `outputs/reports/copdem_nasadem_terrain_metrics_agreement.csv`
- Season-by-season associations: `outputs/reports/chirps_merra2_terrain_seasonal_associations.csv`
- Spatial-block bootstrap: `outputs/reports/chirps_merra2_terrain_spatial_block_bootstrap.csv`
- Figures: `outputs/figures/chirps_merra2_slope_vs_product_ratio.png`, `outputs/figures/chirps_merra2_slope_seasonal_correlations.png`, `outputs/figures/chirps_merra2_roughness_vs_product_ratio.png`, and `outputs/figures/copdem_nasadem_local_slope_agreement.png`.


## Terrain summaries at the 0.5-degree precipitation-sampling footprint â€” corrected and superseding prior footprint TRI values

### Derivative implementation correction

A code audit found that the earlier footprint-level Riley TRI implementation did not use the eight-neighbour expression correctly: it omitted one neighbour and included the centre cell as a zero-difference term. The footprint-level TRI values in the preceding version of this report are therefore superseded by the corrected results below. The native 3 Ã— 3 point-neighbourhood analysis earlier in this report is unaffected; that workflow explicitly removes the centre cell and uses all eight neighbours. The shared derivative implementation is now in `src/terrain_derivatives.py`, with direct neighbour differences for Riley TRI and a numerically stable centre-relative calculation for 3 Ã— 3 population standard deviation. Unit tests cover a known single-neighbour case, a flat surface with a non-zero vertical offset, a plane with known slope, local standard deviation against NumPy, and nearest-neighbour filling of missing elevations.

The 0.5-degree footprint terrain extraction and all dependent association, quartile, partial-rank, spatial-block, and map outputs were rebuilt. This correction supersedes the earlier footprint-level TRI/roughness-derived statistics and the previous footprint DEM-agreement summary. It does not alter the separate native 3 Ã— 3 local terrain extraction.

### Footprint, DEM processing, and coverage

The 76 common CHIRPSâ€“NASA POWER/MERRA-2 sampling coordinates were summarized using centred 0.5Â° Ã— 0.5Â° geographic windows. These windows are approximate spatial supports around POWER point queries; they are **not claimed to be native MERRA-2 grid-cell boundaries**. Copernicus DEM GLO-30 and NASADEM HGT v001 were sampled from cloud-optimised assets and bilinearly resampled to a common 250 m EPSG:6933 grid. Terrain summaries were clipped to the Syria ADM0 polygon. The in-country area represented by a window ranged from **1,350.4 to 2,593.4 kmÂ²** (median **2,521.1 kmÂ²**).

All **76/76 locations** were retained for both DEM products. The minimum valid in-country pixel coverage was **99.29%** and the median was **100%** for each product; exact coverage is retained per location in the output CSVs. No complete raw DEM tiles were staged or committed. Copernicus GLO-30 is a digital surface model (DSM), whereas NASADEM is a merged elevation model; neither is treated as ground truth.

Slope was calculated from metric-grid elevation derivatives. Riley TRI is the root-sum-square of the elevation differences between each cell and all eight neighbours in a 3 Ã— 3 neighbourhood. Local elevation standard deviation uses the same 3 Ã— 3 support. Window relief is the 90th minus 10th elevation percentile. Derivatives are calculated on the unmasked terrain grid and the resulting summaries are restricted to valid in-country pixels.

### Corrected terrain summaries and cross-DEM agreement

The median across the 76 windows of the window-level median slope was **0.510Â°** for Copernicus and **0.524Â°** for NASADEM. Median window-level Riley TRI was **6.08 m** and **6.25 m**, respectively; median local 3 Ã— 3 elevation standard deviation was **1.89 m** and **1.93 m**. Median window-level 90th-percentile slope was **1.64Â°** and **1.66Â°**, and median 90th-percentile TRI was **18.52 m** and **18.72 m**.

The corrected footprint summaries are very closely ranked between DEMs: Copernicusâ€“NASADEM Spearman correlations were **0.9995 for median slope**, **0.9998 for 90th-percentile slope**, **0.9995 for median TRI**, **0.9999 for 90th-percentile TRI**, and **0.9997 for median local elevation standard deviation**. The near-identical ranking applies to these aggregated 250 m footprint summaries; it does not mean that the two source DEMs are identical or that either has been independently validated.

### Relationship to the CHIRPSâ€“MERRA-2 comparison

The precipitation panel contains 24 complete Octoberâ€“April wet seasons (2001â€“02 through 2024â€“25) at the same 76 locations (1,824 location-season records). Two relative responses were kept distinct: (i) the location-level median of the 24 seasonal CHIRPS/MERRA-2 ratios, and (ii) the ratio of the location's median CHIRPS and median MERRA-2 seasonal totals. Absolute median seasonal difference was analysed separately.

For median window slope, Spearman correlation with the median seasonal ratio was **âˆ’0.125** (Copernicus) and **âˆ’0.127** (NASADEM). For the ratio of median seasonal totals, it was **âˆ’0.227** and **âˆ’0.228**. The 90th-percentile slope association with the ratio of median totals was approximately **âˆ’0.278** for both DEMs; median TRI associations were **âˆ’0.223** and **âˆ’0.225**. These are modest sample associations, not strong or deterministic relationships.

Season-by-season results were variable. The median across-season Spearman coefficient for median slope versus the seasonal CHIRPS/MERRA-2 ratio was **âˆ’0.172** (Copernicus) and **âˆ’0.173** (NASADEM), with seasonal values spanning approximately **âˆ’0.41 to +0.48**. The coefficient was positive in six of 24 seasons for Copernicus and five for NASADEM. The direction is therefore not invariant across seasons.

### Spatial-block uncertainty and absolute differences

To avoid treating neighbouring sites or the 1,824 point-season records as independent, 5,000 spatial-block bootstrap replicates were generated from the 76 location-level responses (seed 20261129). At 1Â° block width, the 95% percentile interval for median slope versus the ratio of median seasonal totals was **âˆ’0.529 to +0.128** (Copernicus) and **âˆ’0.529 to +0.135** (NASADEM). At 2Â° block width, the corresponding intervals were **âˆ’0.522 to +0.247** and **âˆ’0.526 to +0.271**. For the median seasonal ratio, the 1Â° intervals were **âˆ’0.448 to +0.220** and **âˆ’0.462 to +0.228**. All these intervals cross zero. The 2Â° resampling uses only nine occupied blocks and is especially coarse; these are sample-specific spatial sensitivity intervals, not population confidence intervals.

For the absolute difference in millimetres, the Spearman association with median slope was only **+0.074** (Copernicus) and **+0.070** (NASADEM), despite Pearson correlations near **+0.64**. Mean precipitation magnitude itself was associated with median slope (Spearman **+0.534** and **+0.528**). After controlling for mean precipitation magnitude using a partial rank correlation, the slopeâ€“absolute-difference association was **+0.022** and **+0.019**. The apparently stronger linear association in millimetres is therefore not evidence that slope independently explains relative product disagreement.

### Spatial-window and DEM-resolution sensitivity

A separate sensitivity experiment was completed for both DEMs at all 76 locations (760 location-scenario-product records). It separated window width from target-grid resolution using five scenarios:

- `w025_r250`: 0.25Â° window, 250 m grid;
- `w050_r100`: 0.5Â° window, 100 m grid, bilinearly resampled from the 30 m source DEM;
- `w050_r250`: 0.5Â° window, 250 m grid;
- `w050_r500`: 0.5Â° window, 500 m grid, bilinearly generalized from the 250 m common base surface;
- `w075_r250`: 0.75Â° window, 250 m grid.

For the 250 m window-width experiment, all three footprints were cropped from a common 0.75Â° buffered terrain surface, so the derivative calculation has terrain context beyond the smaller summary windows. The 500 m surface is a nested generalization of the 250 m surface, not an independent direct resampling from the 30 m COG. The TRI neighbourhood remains 3 Ã— 3 cells, so its physical support changes with target resolution (approximately 300 m, 750 m, and 1.5 km at 100, 250, and 500 m, respectively); absolute TRI values should not be compared across those resolutions as if the neighbourhood were fixed.

At the 0.5Â° window, median slope changed with target resolution as expected from smoothing: **0.639Â°, 0.510Â°, and 0.435Â°** for Copernicus at 100, 250, and 500 m; and **0.769Â°, 0.524Â°, and 0.439Â°** for NASADEM. Despite those changes in absolute terrain values, the 76-location rank ordering of median slope remained highly consistent with the 250 m reference: Spearman **0.995** and **0.995** for Copernicus at 100 and 500 m, and **0.987** and **0.995** for NASADEM.

Window width affected the apparent terrainâ€“precipitation association more than the 100â€“500 m resolution choice at the 0.5Â° support. For median seasonal CHIRPS/MERRA-2 ratio, median-slope Spearman coefficients were near zero at 0.25Â° (**+0.017** Copernicus; **+0.018** NASADEM), approximately **âˆ’0.125 to âˆ’0.144** at 0.5Â°, and approximately **âˆ’0.176 to âˆ’0.178** at 0.75Â°. For the ratio of median seasonal totals, the corresponding coefficients ranged from about **âˆ’0.079** at 0.25Â°, to **âˆ’0.227 to âˆ’0.251** at 0.5Â°, and **âˆ’0.283** at 0.75Â°. The 100, 250, and 500 m results at 0.5Â° were similar in direction and magnitude; changing the window width changed the estimated association appreciably.

Spatial-block bootstrap intervals crossed zero for the median-slope association in every window/resolution scenario for both DEMs and both relative-ratio definitions. For example, the Copernicus 1Â° block interval for median seasonal ratio was **âˆ’0.326 to +0.344** at 0.25Â°, **âˆ’0.465 to +0.228** at 0.5Â°/250 m, and **âˆ’0.493 to +0.200** at 0.75Â°. The analogous NASADEM intervals were also entirely compatible with zero. These checks do not support a stable, scale-independent terrain explanation.

Minimum valid in-country coverage across the sensitivity scenarios was **99.41%** for the 0.5Â°/100 m scenario and **99.08%** for the 0.75Â°/250 m scenario; the other scenarios had 100% minimum coverage. Coverage is reported per location in the CSV outputs.

### Interpretation and limitations

The 76-site footprint analysis gives highly consistent terrain rankings across Copernicus and NASADEM, and the 0.5Â° slopeâ€“ratio association is similar when the 250 m surface is generalized to 100â€“500 m. However, the association changes when the geographic window is narrowed or widened, and all spatial-block intervals cross zero. The defensible conclusion is therefore that **this sample does not establish a robust or scale-independent monotonic terrain explanation for CHIRPSâ€“MERRA-2 differences**.

This does not show that orographic effects are absent. The sample is a regular 0.5Â° lattice, not an area-weighted national sample; the windows approximate point-query support rather than native MERRA-2 cells; CHIRPS and MERRA-2 are different gridded products and neither is ground truth; the DEM products have different surface characteristics and vertical datums; and dense gauge validation is unavailable. Results are descriptive, not causal, and do not establish product accuracy.

### Reproducibility outputs

- Shared terrain derivatives (Horn-style slope, eight-neighbour Riley TRI, stable 3 Ã— 3 local SD): `src/terrain_derivatives.py`
- Corrected 0.5Â° footprint extraction: `src/build_terrain_0p5deg_cell_summaries.py`
- 0.5Â° terrainâ€“precipitation associations: `src/analyze_terrain_0p5deg_cell_precipitation.py`
- Relative-bias and partial-rank diagnostics: `src/analyze_terrain_0p5deg_relative_bias.py`
- Spatial-block bootstrap: `src/bootstrap_terrain_0p5deg_relative_bias.py`
- Maps: `src/plot_terrain_0p5deg_cell_maps.py`
- Corrected Copernicus and NASADEM footprint summaries: `outputs/reports/terrain_0p5deg_cell_syria_copernicus.csv`, `outputs/reports/terrain_0p5deg_cell_syria_nasadem.csv`, and `outputs/reports/terrain_0p5deg_cell_syria_paired.csv`
- Corrected association, seasonal, partial-rank, quartile, and block-bootstrap tables: `outputs/reports/terrain_0p5deg_cell_precipitation_association_summary.csv`, `outputs/reports/terrain_0p5deg_cell_seasonal_association_summary.csv`, `outputs/reports/terrain_0p5deg_cell_relative_bias_partial_associations.csv`, `outputs/reports/terrain_0p5deg_cell_slope_quartiles.csv`, `outputs/reports/terrain_0p5deg_cell_spatial_block_bootstrap.csv`, and `outputs/reports/terrain_0p5deg_cell_relative_bias_spatial_block_bootstrap.csv`
- Scale-sensitivity extraction and analysis: `src/build_terrain_scale_sensitivity.py`, `src/analyze_terrain_scale_sensitivity.py`
- Scale-sensitivity site-level panel: `outputs/reports/terrain_scale_sensitivity_all_sites.csv`
- Scale-sensitivity association, seasonal, rank-stability, and block-bootstrap tables: `outputs/reports/terrain_scale_sensitivity_associations.csv`, `outputs/reports/terrain_scale_sensitivity_seasonal.csv`, `outputs/reports/terrain_scale_sensitivity_rank_stability.csv`, and `outputs/reports/terrain_scale_sensitivity_spatial_block_bootstrap.csv`
- Scale-sensitivity figures: `outputs/figures/terrain_scale_sensitivity_slope_median_deg.png`, `outputs/figures/terrain_scale_sensitivity_slope_p90_deg.png`, and `outputs/figures/terrain_scale_sensitivity_tri_median_m.png`

## Regional terrain and precipitation-product contrasts across Syria

### Purpose and regional grouping

The 76-site, 0.5Â° CHIRPSâ€“NASA POWER/MERRA-2 comparison lattice was assigned to the authoritative OCHA/HDX Syria ADM1 polygons (`syr_admin1.geojson`, EPSG:4326) using point-in-polygon membership. All 76 sites were assigned exactly once; none fell outside the 14 ADM1 polygons and no site intersected multiple polygons under the `within` predicate. The 24 Octoberâ€“April wet seasons at each site were retained (1,824 site-season records).

To make a first-order regional contrast, ADM1 governorates were grouped into three **analytical macroregions**, not asserted to be official physiographic units:

- **Western coastal and upland belt (25 sites):** Lattakia, Tartous, Idleb, Hama, and Homs.
- **Northern and northeastern interior (35 sites):** Aleppo, Al-Hasakeh, Ar-Raqqa, and Deir-ez-Zor.
- **Southern highlands and Damascus basin (16 sites):** As-Sweida, Dar'a, Quneitra, Damascus, and Rural Damascus.

These groupings are intentionally broad and mix administrative areas with varied local relief and climate. The labels are geographic shorthand for the selected governorate groupings; they do not represent a geomorphological regionalization derived from terrain boundaries. Site counts are uneven, and some western coastal governorates have only one lattice site each. Consequently, the summaries characterize this sampling lattice rather than area-weighted regional climate.

### Regional precipitation-product contrast

For each site, the median of its 24 seasonal CHIRPS/MERRA-2 ratios was calculated. The regional statistic below is the median of those site-level medians, giving each sampled location equal weight. The ratio-of-medians is reported separately to avoid conflating it with the median of seasonal ratios.

| Analytical macroregion | Sites | Median of site median ratios | Median of site ratios of seasonal medians | Median site-level seasonal difference (mm) |
|---|---:|---:|---:|---:|
| Western coastal and upland belt | 25 | 1.307 | 1.256 | +34.5 |
| Northern and northeastern interior | 35 | 1.090 | 1.101 | +14.6 |
| Southern highlands and Damascus basin | 16 | 1.490 | 1.423 | +38.8 |

Across the 24 seasons, the median of each region's season-specific median site ratio was **1.298** in the western coastal/upland belt, **1.128** in the northern/northeastern interior, and **1.384** in the southern highlands/Damascus basin. The regional median ratio exceeded 1 in 17/24 seasons (70.8%), 14/24 seasons (58.3%), and 21/24 seasons (87.5%), respectively. These are descriptive summaries of the chosen sites and products; they do not show that CHIRPS is more accurate or that MERRA-2 is biased relative to observed rainfall.

The 2024â€“25 season demonstrates why a multi-year regional median should not be interpreted as a fixed regional correction. Its regional median site ratios were **0.751** in the western coastal/upland belt, **0.754** in the northern/northeastern interior, and **1.205** in the southern highlands/Damascus basin. The ratio of regional median CHIRPS and MERRA-2 totals for that season was **0.656**, **0.627**, and **1.210**, respectively. Product ordering thus differed across regions in that season.

### Terrain association within macroregions

Within-region rank associations used one site-level response per location (n=25, 35, and 16), not the 1,824 repeated site-season rows. Copernicus-derived median local slope versus the median of site seasonal ratios gave Spearman coefficients of **âˆ’0.102** in the western coastal/upland belt, **âˆ’0.104** in the northern/northeastern interior, and **âˆ’0.194** in the southern highlands/Damascus basin. For the ratio of site median seasonal totals, coefficients were **âˆ’0.129**, **âˆ’0.179**, and **âˆ’0.438**, respectively. The last estimate is based on only 16 sites and is especially sensitive to site composition; none of these correlations removes spatial autocorrelation or confounding by precipitation magnitude, location, exposure, or product sampling.

The regional grouping therefore reveals spatial heterogeneity in the magnitude and direction of the product comparison, but does **not** establish that terrain explains that heterogeneity. It also does not resolve the prior window-width sensitivity: the macroregions contain broad administrative groupings, while local terrainâ€“precipitation relationships may vary within each grouping.

### Spatial-block sensitivity of the regional contrast

The regional median comparison was also tested by resampling occupied geographic blocks, retaining all sites within each sampled block. The block grid was anchored at 35Â°E, 32Â°N; 10,000 replicates were generated for each macroregion and block width (0.5Â°, 1Â°, 1.5Â°, and 2Â°). At 1Â° width, the bootstrap interval for the regional median of site-level median ratios was **1.009â€“1.554** in the western coastal/upland belt (10 occupied blocks), **0.929â€“1.355** in the northern/northeastern interior (14 blocks), and **1.074â€“1.814** in the southern highlands/Damascus basin (8 blocks). At 2Â° width, the corresponding intervals were **1.031â€“1.695** (4 blocks), **0.939â€“1.591** (6 blocks), and **1.155â€“1.814** (5 blocks). Thus the sampled western and southern groupings remain above 1 in these block-resampling distributions, whereas the northern/northeastern grouping remains compatible with values below and above 1.

This is a useful sensitivity check, not a formal population confidence interval. At 2Â° there are only four to six occupied blocks per macroregion, so the distribution is coarse and highly dependent on the particular lattice and block origin. The block bootstrap does not resolve the non-random site design or the absence of gauge validation. Absolute-difference intervals are also less stable; the northern/northeastern interval crosses zero at both 1Â° and 2Â°.

### Uncertainty and limitations

For regional median summaries, 10,000 ordinary site-resampling bootstrap replicates (seed 20261129) were generated within each macroregion. These intervals quantify sensitivity to which lattice sites are represented under independent resampling; they are **not spatial-block confidence intervals** and may be too narrow where neighbouring sites are correlated. They should be read alongside the uneven regional sample sizes, sparse coastal coverage, and the fact that the 0.5Â° regular lattice is not an area-weighted sample. The regional seasonal series retains all 24 seasons, but those seasons are temporally dependent and not treated as independent replications for inferential claims.

CHIRPS and NASA POWER/MERRA-2 are gridded precipitation products with different algorithms, spatial supports, and error structures. NASA POWER/MERRA-2 is not ground truth. The study has no dense, quality-controlled gauge network across Syria for independent regional validation. The results are descriptive comparisons, not a validated rainfall climatology, causal orographic attribution, or evidence of hydrological impacts.

### Reproducibility outputs

- Region assignment and analysis: `src/analyze_terrain_precipitation_macroregions.py`
- Site-to-governorate and macroregion assignment: `outputs/reports/terrain_precipitation_region_site_assignments.csv`
- Site-level 24-season response and terrain metrics: `outputs/reports/terrain_precipitation_region_site_summary.csv`
- Regional summaries and site-bootstrap intervals: `outputs/reports/terrain_precipitation_region_summary.csv`
- Regional season-by-season comparison: `outputs/reports/terrain_precipitation_region_seasonal.csv`
- Within-region terrain associations: `outputs/reports/terrain_precipitation_region_associations.csv`
- Governorate sample counts by macroregion: `outputs/reports/terrain_precipitation_region_admin1_counts.csv`
- Regional spatial-block bootstrap (0.5Â°â€“2Â°): `outputs/reports/terrain_precipitation_region_spatial_block_bootstrap.csv`
- Spatial-block bootstrap implementation: `src/bootstrap_terrain_macroregion_spatial_blocks.py`
- Macroregion and sample-site map: `outputs/figures/terrain_precipitation_macroregions.png`


## Three-product precipitation comparison across the analytical macroregions

### Matched panel and interpretation

A three-product comparison was made at the same 76 locations used in the regional CHIRPS?NASA POWER/MERRA-2 analysis, for the same 15 selected months previously assembled for the CHIRPS?IMERG comparison. This yields 1,140 site-month records (76 locations ? 15 months) with CHIRPS, IMERG Final V07B, and NASA POWER/MERRA-2 values. The 15 months were selected around CHIRPS extreme-rainfall periods; they are not a random or climatologically representative sample of all months. The results must not be read as a 24-year regional climatology or independent validation.

The macroregion assignments are the same administrative groupings used above: western coastal/upland belt (25 sites), northern/northeastern interior (35), and southern highlands/Damascus basin (16). For each site and product pair, a monthly ratio and difference were computed, then summarized by the median across the 15 selected months. The regional summary is the median across site-level medians, giving each lattice site equal weight. IMERG values in the primary comparison use the nearest IMERG value associated with the CHIRPS cell-centre extraction in the existing matched panel.

| Macroregion | Sites | CHIRPS/IMERG median site ratio | CHIRPS/MERRA-2 median site ratio | IMERG/MERRA-2 median site ratio |
|---|---:|---:|---:|---:|
| Western coastal and upland belt | 25 | 0.784 | 1.206 | 1.762 |
| Northern and northeastern interior | 35 | 0.858 | 1.210 | 1.482 |
| Southern highlands and Damascus basin | 16 | 0.969 | 1.299 | 1.487 |

Across this selected-month panel, CHIRPS is below IMERG at the median site in the west and north/northeast, while the southern/Damascus median is closer to parity. IMERG is above MERRA-2 in all three groupings by these site-level median ratios. CHIRPS is above MERRA-2 in all three groupings, although the size of the median ratio differs. These product orderings are not accuracy rankings: none of the three products is treated as ground truth, and the ratios are affected by each product's algorithm, spatial support, and sampling.

The median monthly spatial Pearson correlation also differed by region. CHIRPS?IMERG median correlations were 0.905 (west), 0.838 (north/northeast), and 0.838 (south/Damascus); CHIRPS?MERRA-2 values were 0.858, 0.616, and 0.695; IMERG?MERRA-2 values were 0.909, 0.831, and 0.799, respectively. Monthly ranges were wide, including negative or near-zero months for some pairs, so these medians do not imply stable month-to-month agreement.

### IMERG spatial-sampling sensitivity

The CHIRPS/IMERG regional ratio was recalculated using three distinct IMERG sampling approaches: nearest 0.5-degree lattice, bilinear interpolation on that lattice, and nearest IMERG cell to each CHIRPS cell centre. The resulting regional medians were:

| Macroregion | Nearest lattice | Bilinear lattice | Nearest CHIRPS cell |
|---|---:|---:|---:|
| Western coastal and upland belt | 0.816 | 0.786 | 0.784 |
| Northern and northeastern interior | 0.887 | 0.864 | 0.858 |
| Southern highlands and Damascus basin | 1.049 | 1.024 | 0.969 |

The west and north/northeast remain below 1 across all three extraction choices. The southern/Damascus estimate is more sensitive and shifts from slightly above 1 under the lattice-based approaches to slightly below 1 under nearest-cell matching. This is a spatial-sampling sensitivity test, not evidence that one interpolation method is more accurate.

### Spatial-block sensitivity and limits

A 1-degree occupied-block bootstrap was applied separately within each macroregion to the site-level median ratio across the 15 selected months (10,000 replicates; seed 20261129). The intervals for CHIRPS/IMERG were 0.740?0.996 in the west (10 blocks), 0.794?0.919 in the north/northeast (14 blocks), and 0.891?1.144 in the south/Damascus grouping (8 blocks). For CHIRPS/MERRA-2, intervals were 1.134?1.459, 0.974?1.439, and 1.132?1.545; for IMERG/MERRA-2 they were 1.560?1.965, 1.271?1.674, and 1.436?1.625, respectively.

These are block-resampling sensitivity intervals for the selected site lattice, not formal population confidence intervals. The bootstrap uses few occupied blocks, particularly in the south, and does not correct the non-random 0.5-degree sampling design or temporal selection of months. Repeated observations across months are first collapsed to one site-level median, avoiding treating the 1,140 rows as independent replicates. No significance or causal claims are made.

### Reproducibility outputs

- Analysis: `src/analyze_terrain_macroregion_three_product_comparison.py`
- Plot: `src/plot_terrain_macroregion_three_product_comparison.py`
- Matched 76-site ? 15-month panel: `outputs/reports/terrain_macroregion_three_product_15month_panel.csv`
- Site-level pair summaries: `outputs/reports/terrain_macroregion_three_product_site_summary.csv`
- Regional three-product summary: `outputs/reports/terrain_macroregion_three_product_summary.csv`
- Regional monthly correlation metrics: `outputs/reports/terrain_macroregion_three_product_monthly_metrics.csv`
- IMERG interpolation sensitivity: `outputs/reports/terrain_macroregion_imerg_interpolation_sensitivity.csv`
- 1-degree spatial-block sensitivity: `outputs/reports/terrain_macroregion_three_product_spatial_block_sensitivity.csv`
- Figure: `outputs/figures/terrain_macroregion_three_product_comparison.png`


## Stability across the three selected rainfall episodes

### Episode design

The 15-month matched three-product panel was partitioned into the three original CHIRPS-extreme windows: October 2002?April 2003 (seven months), December 2012 (one month), and October 2018?April 2019 (seven months). This partition asks whether the regional product contrasts are consistent across the selected episodes. It does not make the periods independent or representative of all Syrian rainfall regimes. December 2012 is a single-month event and must not be interpreted as a seasonal or multi-month composite.

For each location and episode, the monthly product ratios and differences were first reduced to a site-level median; regional values are the median across sites. This avoids treating repeated monthly observations at the same location as independent spatial replicates. The 76 locations remain the same non-area-weighted 0.5-degree sample: west/coastal-upland 25, north/northeast 35, and south/Damascus 16.

### Regional episode contrasts

| Macroregion | Episode | CHIRPS/IMERG | CHIRPS/MERRA-2 | IMERG/MERRA-2 |
|---|---|---:|---:|---:|
| West / coastal-upland | 2002?03 (7 months) | 0.739 | 1.427 | 2.095 |
| West / coastal-upland | Dec 2012 (1 month) | 0.457 | 0.632 | 1.507 |
| West / coastal-upland | 2018?19 (7 months) | 0.938 | 1.138 | 1.355 |
| North / northeast | 2002?03 (7 months) | 0.918 | 1.348 | 1.600 |
| North / northeast | Dec 2012 (1 month) | 0.508 | 0.871 | 1.709 |
| North / northeast | 2018?19 (7 months) | 0.834 | 0.882 | 1.154 |
| South / Damascus | 2002?03 (7 months) | 0.792 | 1.259 | 1.567 |
| South / Damascus | Dec 2012 (1 month) | 0.520 | 0.672 | 1.430 |
| South / Damascus | 2018?19 (7 months) | 1.193 | 1.314 | 1.299 |

The CHIRPS/IMERG ratio is below 1 in all three selected episodes in the west and north/northeast; the south/Damascus grouping changes from below 1 in 2002?03 and December 2012 to above 1 in 2018?19. Thus the pooled 15-month result conceals a real episode dependence, particularly in the southern grouping. CHIRPS/MERRA-2 also changes direction by episode: it is above 1 in both seven-month windows across most groupings, but below 1 in December 2012 across all three. IMERG/MERRA-2 is above 1 in every region and episode in the point estimates, although its magnitude varies substantially.

The regional median monthly spatial Pearson correlations also vary by episode. In 2018?19, CHIRPS/MERRA-2 median correlations were 0.779 west, 0.473 north/northeast, and 0.577 south/Damascus; the north/northeast monthly range extended to -0.384. This shows that a positive median association does not imply stable month-specific spatial agreement. December 2012 has only one month per region, so its correlation is a single-month statistic, not a temporal summary.

### Episode-specific spatial-block sensitivity

A 1-degree occupied-block bootstrap (10,000 replicates; seed 20261129) was applied to site-level episode median ratios. Selected CHIRPS/IMERG 95% sensitivity intervals were:

| Macroregion | 2002?03 | December 2012 | 2018?19 |
|---|---:|---:|---:|
| West / coastal-upland | 0.584?0.996 (10 blocks) | 0.263?1.259 (10) | 0.848?1.051 (10) |
| North / northeast | 0.817?0.984 (14) | 0.289?0.773 (14) | 0.702?0.904 (14) |
| South / Damascus | 0.621?0.879 (8) | 0.251?0.758 (8) | 0.997?1.450 (8) |

The December western interval is wide and crosses 1 despite a point estimate well below 1; it reflects the small number of occupied spatial blocks and heterogeneity. The 2018?19 southern interval also crosses 1. These are resampling sensitivity ranges for this particular site lattice, not formal population confidence intervals. The bootstrap does not resolve non-random site selection, shared product inputs, the CHIRPS-conditioned episode selection, or the lack of in-situ gauge validation.

### Interpretation

The most defensible cross-episode pattern is that IMERG is higher than MERRA-2 at the median site in each region/episode in this selected panel. The CHIRPS comparison is less stable: CHIRPS is generally lower than IMERG in the west and north/northeast, while the southern relationship reverses in 2018?19; CHIRPS relative to MERRA-2 reverses in December 2012. Consequently, no single product-pair ratio should be used as a universal regional or national correction factor. These are inter-product contrasts, not a determination of which estimate is closest to true precipitation.

### Reproducibility outputs

- Episode analysis: `src/analyze_terrain_macroregion_event_period_stability.py`
- Episode spatial-block bootstrap: `src/bootstrap_terrain_macroregion_event_period_blocks.py`
- Figure builder: `src/plot_terrain_macroregion_event_period_stability.py`
- Site-level episode summaries: `outputs/reports/terrain_macroregion_three_product_event_period_site.csv`
- Regional episode summary: `outputs/reports/terrain_macroregion_three_product_event_period_summary.csv`
- Monthly spatial correlations: `outputs/reports/terrain_macroregion_three_product_event_period_monthly_correlations.csv`
- Cross-episode consistency table: `outputs/reports/terrain_macroregion_three_product_event_period_consistency.csv`
- Episode block sensitivity: `outputs/reports/terrain_macroregion_event_period_spatial_block_sensitivity.csv`
- Figure: `outputs/figures/terrain_macroregion_event_period_stability.png`


## Leave-one-month-out sensitivity within the seven-month episodes

To check whether an individual month drives the seven-month episode contrasts, the 2002?03 and 2018?19 windows were each recalculated seven times, omitting one month at a time. For each omission, monthly ratios were first reduced to one median ratio per site across the remaining six months, then summarized as the median across sites. This is a month-influence diagnostic, not a new independent sample. December 2012 was not eligible because it contains only one selected month.

### Findings

- The 2002?03 direction was unchanged under all seven omissions for all three product pairs in all three macroregions. For example, CHIRPS/IMERG remained below 1 in the west (0.616?0.831), north/northeast (0.830?0.975), and south/Damascus (0.630?0.896); CHIRPS/MERRA-2 and IMERG/MERRA-2 remained above 1 in each grouping.
- In 2018?19, the southern CHIRPS/IMERG reversal is robust to every single-month omission: the full-window median ratio was 1.193 and the seven leave-one-out estimates ranged 1.079?1.259, all above 1.
- In the north/northeast, 2018?19 CHIRPS/MERRA-2 is month-sensitive: the full-window ratio was 0.882, but leave-one-out estimates ranged 0.804?1.021; three of seven omissions produced a ratio above 1.
- In the west, 2018?19 CHIRPS/MERRA-2 was also borderline: full-window ratio 1.138, leave-one-out range 0.989?1.277, with six of seven estimates above 1.
- IMERG/MERRA-2 remained above 1 under every omission in both seven-month episodes and all three macroregions.

This strengthens the interpretation that the southern 2018?19 CHIRPS/IMERG reversal is not caused by a single month, while some CHIRPS/MERRA-2 episode contrasts depend on which month is included. It does not remove the selection bias from choosing the episodes around CHIRPS extremes, nor the limitations of the 76-site sample and the absence of gauge validation.

### Reproducibility outputs

- Leave-one-month-out analysis: `src/analyze_terrain_macroregion_leave_one_month_out.py`
- Full omission-level results: `outputs/reports/terrain_macroregion_event_period_leave_one_month_out.csv`
- Episode/region/pair summary: `outputs/reports/terrain_macroregion_event_period_leave_one_month_out_summary.csv`


## Full-Syria CHIRPS?IMERG regional comparison: all 7,428 grid cells

### Scope and spatial assignment

The earlier three-product regional comparison used 76 common CHIRPS/NASA POWER locations. This extension uses the full CHIRPS grid represented in the 15-month CHIRPS?IMERG event-panel: **7,428 unique Syrian CHIRPS cell centres and 111,420 cell-month records**. IMERG Final V07B monthly mean precipitation rate was extracted at the nearest IMERG grid centre to each CHIRPS cell centre and converted to monthly accumulation using the exact calendar-month hours. The 15 months are the same selected windows as before: October 2002?April 2003, December 2012, and October 2018?April 2019.

Each CHIRPS cell centre was assigned once to an OCHA/HDX COD-AB ADM1 polygon using point-in-polygon. All 7,428 centres were assigned exactly once. The three macroregions are the same exploratory administrative groupings used for the 76-site analysis; they are not official geomorphic or climate regions. Counts are west/coastal-upland 2,512, north/northeast 3,430, and south/Damascus 1,486. Grid-cell centre assignment is not fractional polygon-area clipping. Approximate area weighting uses cos(latitude); both equal-cell and area-weighted medians are reported to show that the weighting choice has little effect on the main median ratios.

This is a CHIRPS?IMERG full-grid comparison only. MERRA-2 remains a coarser common-location comparator and is not upsampled or represented as a native 0.1-degree grid.

### Pooled 15-month regional comparison

| Macroregion | Cells | Median cell CHIRPS/IMERG ratio | Area-weighted median ratio | Median cell difference (mm) | Ratio of area-weighted mean precipitation |
|---|---:|---:|---:|---:|---:|
| West / coastal-upland | 2,512 | 0.778 | 0.778 | ?10.45 | 0.845 |
| North / northeast | 3,430 | 0.858 | 0.857 | ?7.81 | 0.823 |
| South / Damascus | 1,486 | 0.952 | 0.953 | ?1.25 | 0.868 |

The median cell ratio is below 1 in all three regions over the selected 15-month set, and the ratio of area-weighted mean precipitation is also below 1 in all three. These are different estimands: a median across cell-level ratios describes the typical grid cell, while the ratio of spatially averaged precipitation is sensitive to the upper tail of the rainfall distribution. Median monthly spatial Pearson correlations between the two products were 0.827 in the west, 0.821 in the north/northeast, and 0.759 in the south/Damascus (monthly ranges 0.324?0.940, 0.492?0.961, and 0.200?0.884 respectively). Spatial correlation describes pattern correspondence, not agreement in rainfall magnitude.

### Contrasts across the three selected episodes

| Macroregion | 2002?03 (7 months) | December 2012 (1 month) | 2018?19 (7 months) |
|---|---:|---:|---:|
| West / coastal-upland | 0.683 | 0.468 | 0.943 |
| North / northeast | 0.926 | 0.553 | 0.838 |
| South / Damascus | 0.831 | 0.514 | 1.185 |

Values are the median across cells of each cell's median monthly CHIRPS/IMERG ratio within the episode. The southern 2018?19 window is the only region-episode with a median cell ratio above 1. This is consistent in direction with the earlier 76-site result, but the full-grid median (1.185) is not numerically identical to the sparse-site estimate (1.193).

A notable distributional contrast occurs in the western region in December 2012: the median cell ratio is **0.468**, but the ratio of area-weighted mean precipitation is **1.062**. A small number of very wet CHIRPS cells can dominate the regional mean even while the typical cell has a lower CHIRPS estimate than IMERG. Therefore, neither a single ratio nor a single summary statistic adequately describes the event's spatial distribution.

### Spatial-block sensitivity

The table below gives 1-degree occupied-block resampling results. Each block contributes one median of its cell-level episode ratios; 10,000 bootstrap replicates resample occupied blocks. This is a spatial heterogeneity/sensitivity diagnostic, not a formal population confidence interval. The point estimate in this table is the median of block medians, which is deliberately distinguished from the median across all cells in the episode table above.

| Macroregion | Episode | Occupied 1? blocks | Median of block medians | Block-bootstrap 95% sensitivity range |
|---|---|---:|---:|---:|
| West / coastal-upland | 2002?03 | 16 | 0.798 | 0.705?0.902 |
| North / northeast | 2002?03 | 19 | 0.978 | 0.812?1.019 |
| South / Damascus | 2002?03 | 10 | 0.766 | 0.691?1.169 |
| West / coastal-upland | Dec 2012 | 16 | 0.437 | 0.177?0.918 |
| North / northeast | Dec 2012 | 19 | 0.656 | 0.340?0.890 |
| South / Damascus | Dec 2012 | 10 | 0.738 | 0.353?0.975 |
| West / coastal-upland | 2018?19 | 16 | 0.967 | 0.918?1.152 |
| North / northeast | 2018?19 | 19 | 0.865 | 0.786?0.966 |
| South / Damascus | 2018?19 | 10 | 1.186 | 0.994?1.356 |

At 1-degree blocks, the December 2012 ranges are below 1 in all three regions; the 2018?19 north/northeast range is also below 1. The western 2018?19 and southern 2018?19 ranges cross or touch 1, so the corresponding point estimates should not be read as spatially uniform contrasts. Coarser 2-degree analyses contain only 4?8 occupied blocks per region and produce much wider ranges; fine-grid cell counts do not substitute for independent spatial clusters.

### High-CHIRPS recurrence cells and their location

The flag `ever_chirps_ge500` was computed from the full 168-month CHIRPS monthly raster series, not just the 15 selected months. All **206 cells** that reached at least 500 mm in one or more available months lie within the western coastal/upland macroregion: 85 in Lattakia, 57 in Tartous, 51 in Hama, 11 in Idleb, and 2 in Homs. This spatial concentration is consistent with the earlier pixel/terrain investigation, but the CHIRPS?IMERG event-window comparison is not independent validation and does not establish which product is closer to observed rainfall.

### Limitations

The 15 months were selected around CHIRPS extremes; they are not a random or climatologically representative sample. December 2012 is a single month, not a seasonal composite. IMERG is sampled by nearest neighbour at CHIRPS cell centres; grid geometry and retrieval algorithms differ. Approximate area weights use cos(latitude), and administrative assignment uses cell centres rather than fractional intersections. CHIRPS and IMERG are satellite/reanalysis-informed products, not gauge truth. No in-situ gauge validation, error attribution, or universal correction factor is established.

### Reproducibility outputs

- Full-grid regional analysis: `src/analyze_chirps_imerg_full_syria_macroregions.py`
- Spatial-block sensitivity: `src/bootstrap_chirps_imerg_full_syria_macroregions.py`
- Regional cell assignments and metrics: `outputs/reports/chirps_imerg_full_syria_regional_cell_summary.csv`
- Regional episode summary: `outputs/reports/chirps_imerg_full_syria_regional_episode_summary.csv`
- Monthly spatial correlations: `outputs/reports/chirps_imerg_full_syria_regional_monthly_metrics.csv`
- ADM1 counts: `outputs/reports/chirps_imerg_full_syria_regional_adm1_counts.csv`
- Spatial-block sensitivity: `outputs/reports/chirps_imerg_full_syria_regional_spatial_block_sensitivity.csv`
- Episode cell-level table used by the bootstrap: `outputs/reports/chirps_imerg_full_syria_regional_episode_cells.csv`
- Cell-ratio map: `outputs/figures/chirps_imerg_full_syria_regional_cell_ratio_map.png`
- Episode comparison figure: `outputs/figures/chirps_imerg_full_syria_regional_episode_ratios.png`


## Contribution of recurrent high-CHIRPS cells to western regional totals

The full-grid regional comparison showed a striking contrast in the western region during December 2012: the median cell-level CHIRPS/IMERG ratio was 0.468, while the ratio of area-weighted mean precipitation was 1.062. To test whether recurrent high-CHIRPS cells explain this divergence, the 206 cells flagged as having reached at least 500 mm in one or more months of the full 168-month CHIRPS record were separated from the other western cells. The flag is defined from the full CHIRPS series, not from the selected 15 comparison months.

| Episode | Cell group | Cells | Median cell-month ratio | CHIRPS share of western total | IMERG share of western total | Ratio of area-weighted means within group |
|---|---|---:|---:|---:|---:|---:|
| 2002?03 | Recurrent high-CHIRPS | 206 | 1.639 | 34.8% | 17.8% | 1.652 |
| 2002?03 | Other western cells | 2,306 | 0.715 | 65.2% | 82.2% | 0.673 |
| December 2012 | Recurrent high-CHIRPS | 206 | 1.808 | 42.6% | 25.3% | 1.789 |
| December 2012 | Other western cells | 2,306 | 0.430 | 57.4% | 74.7% | 0.816 |
| 2018?19 | Recurrent high-CHIRPS | 206 | 1.640 | 30.4% | 18.5% | 1.599 |
| 2018?19 | Other western cells | 2,306 | 0.916 | 69.6% | 81.5% | 0.830 |

The recurrent high-CHIRPS group is only 8.2% of western cells but contributes a disproportionately large share of the CHIRPS regional total in all three selected episodes. In December 2012, those cells contribute 42.6% of the CHIRPS spatial total versus 25.3% of IMERG. The remaining 91.8% of western cells have a median cell-month ratio of 0.430 and a ratio of area-weighted means of 0.816. The aggregate western ratio of area-weighted means nevertheless rises above 1 because the high-CHIRPS subset contributes so strongly to the numerator total.

This directly supports a distributional explanation for the mean/median reversal; it does not establish whether CHIRPS is correct or IMERG is biased. The extreme-cell group is selected using CHIRPS itself and therefore is not an independent validation class. Spatial clustering, product algorithm differences, selected event windows, and lack of gauge observations remain important limitations.

Reproducibility: `src/analyze_chirps_imerg_extreme_cell_contribution.py`; output `outputs/reports/chirps_imerg_full_syria_extreme_cell_contribution.csv`.


## Full-grid IMERG interpolation-method sensitivity

The 7,428-cell ? 15-month panel was re-extracted from the original IMERG Final V07B monthly HDF5 arrays using two spatial sampling methods at the CHIRPS cell centres: nearest native IMERG grid centre (which reproduces the original nearest-neighbour values) and bilinear interpolation on the IMERG native lon/lat grid. This is a sensitivity check, not a validation or a preference claim.

Bilinear values differed from the legacy nearest extraction by a median absolute **1.02 mm/month** across the 111,420 cell-month pairs (monthly median absolute differences ranged 0.19?1.58 mm). Bilinear sampling did not materially change the regional episode median ratios or regional ratios of spatially weighted means:

| Macroregion | Episode | Median cell ratio (nearest) | Median cell ratio (bilinear) | Ratio weighted means (nearest) | Ratio weighted means (bilinear) |
|---|---|---:|---:|---:|---:|
| Northern and northeastern interior | 2002-03 wet-season episode | 0.935 | 0.935 | 0.830 | 0.830 |
| Northern and northeastern interior | 2018-19 wet-season episode | 0.856 | 0.855 | 0.799 | 0.799 |
| Northern and northeastern interior | December 2012 event | 0.553 | 0.552 | 0.668 | 0.668 |
| Southern highlands and Damascus basin | 2002-03 wet-season episode | 0.812 | 0.810 | 0.712 | 0.712 |
| Southern highlands and Damascus basin | 2018-19 wet-season episode | 1.173 | 1.174 | 1.038 | 1.038 |
| Southern highlands and Damascus basin | December 2012 event | 0.514 | 0.515 | 0.594 | 0.594 |
| Western coastal and upland belt | 2002-03 wet-season episode | 0.767 | 0.767 | 0.847 | 0.847 |
| Western coastal and upland belt | 2018-19 wet-season episode | 0.953 | 0.953 | 0.972 | 0.972 |
| Western coastal and upland belt | December 2012 event | 0.468 | 0.464 | 1.062 | 1.062 |

Across all nine region?episode combinations, bilinear changes in median cell ratios were at most 0.004 and in the ratio of area-weighted means at most 0.0004 (rounded values; the regional pattern is effectively unchanged). The western December 2012 ratio of area-weighted means remains approximately 1.062 under both methods, whereas the median cell ratio remains approximately 0.468 nearest and 0.464 bilinear. The distributional reversal and episode-specific pattern are therefore not an artifact of this interpolation choice.

The median of monthly regional spatial Pearson correlations changes slightly under bilinear sampling (typically within about 0.01 of nearest extraction). These statistics describe spatial pattern similarity, not precipitation agreement or ground truth.

Reproducibility: `src/analyze_chirps_imerg_full_syria_interpolation_sensitivity.py`; panel `outputs/reports/chirps_imerg_full_syria_interpolation_sensitivity_panel.csv`; summary `outputs/reports/chirps_imerg_full_syria_interpolation_sensitivity_summary.csv`.


## Spatially matched local controls: slope and extreme precipitation contrast

A supplementary spatial matching analysis compared 59 unique cells that reached at least 500 mm in one or more months in the 168-month CHIRPS series with unique non-flagged control cells. Matching was restricted to candidate pairs within 15 km and within 250 m elevation difference; a greedy distance-first procedure enforced one-to-one controls. The result is a subset of the 206 flagged cells, not all events. Pair midpoints were used to assign spatial blocks.

The median slope was 7.47 degrees for flagged cells and 4.32 degrees for matched controls, with a median paired difference of 0.93 degrees. The ordinary paired bootstrap 95% interval was [-0.21, 3.75] degrees. The Wilcoxon signed-rank p-value was 0.0226. However, the spatial-block bootstrap was sensitive to block scale: at 0.25-degree blocks (13 occupied blocks), the median block-level paired difference was 2.29 degrees with a 95% resampling range [0.25, 3.96]; at 0.5-degree blocks (7 blocks) and 1-degree blocks (4 blocks), the intervals crossed zero. This scale dependence cautions against treating the conventional paired result as robust spatial inference.

For maximum CHIRPS monthly precipitation, the paired median difference was 78.2 mm, with ordinary paired-bootstrap interval [68.0, 94.4] mm; the contrast remained positive across the reported spatial-block scales. But this contrast is partly built into the event-class definition: the flagged group was selected based on having at least one 500-mm month. It is not a test of product accuracy. The paired elevation difference was not clearly distinguishable in the matched sample.

The matching analysis is exploratory: its greedy selection algorithm, eligibility thresholds, spatial clustering, and few occupied coarse blocks constrain interpretation. The DEM-derived slope metric uses a geographic-grid approximation, and neither the CHIRPS extreme flag nor the terrain contrast establishes physical causation or gauge-observed rainfall.

Reproducibility: src/analyze_chirps_spatial_matched_controls.py; bootstrap script src/analyze_chirps_extreme_matched_pair_bootstrap.py; outputs outputs/reports/chirps_extreme_spatial_matched_controls.csv, outputs/reports/chirps_extreme_matched_pair_bootstrap_summary.csv, and outputs/reports/chirps_extreme_matched_pair_spatial_block_bootstrap.csv.


## Threshold robustness of the terrain association (terrain-available grid subset)

Threshold sensitivity was assessed using the terrain-available cell table (377 cells; not the complete Syria precipitation grid), classifying each cell by its maximum monthly CHIRPS value in the analysis record. Event counts in this subset were 377, 294, 206, 131 and 82 for 300, 400, 500, 600 and 700 mm, respectively. The subset count at 300 mm differs from the broader precipitation-only catalogue because this analysis requires terrain data at the cell.

Median slope in event cells rose from 7.47 degrees at 300 mm to 10.17, 12.66, 14.98 and 16.08 degrees at 400, 500, 600 and 700 mm. Median slopes of the respective non-event cells were 1.72, 1.77, 2.07, 2.37 and 2.50 degrees. Thus the descriptive slope contrast increases across the threshold series in this subset. Median elevation differences were not monotonic: event minus non-event median elevations were −117.3 m, −101.8 m, −31.0 m, +109.4 m and +261.9 m, respectively.

Spatial block resampling of the slope contrast yielded positive ranges at all thresholds for 0.25-, 0.5- and 1-degree block widths. However, coarse aggregation has very few occupied blocks (as few as 2–4 per group at 1 degree), and this bootstrap is not a formal spatial population inference. The terrain-available sample, threshold selection, CHIRPS-only event classification, and block-count limitations remain. The finding is an association within this subset, not evidence of orographic causation, nor independent precipitation validation.

Reproducibility: src/analyze_chirps_threshold_terrain_sensitivity.py and src/bootstrap_chirps_threshold_terrain_sensitivity.py; outputs outputs/reports/chirps_threshold_terrain_summary.csv and outputs/reports/chirps_threshold_terrain_spatial_block_sensitivity.csv.
