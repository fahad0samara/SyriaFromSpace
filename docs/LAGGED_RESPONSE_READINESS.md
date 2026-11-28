# Temporal Lag Analysis: Data-Readiness Assessment

## Decision

**NOT READY -- no lagged rainfall-vegetation response coefficients are estimated in this release.** The current processed products support seasonal association and trend analysis, but not a defensible within-season lag analysis.

## Evidence in the current project

- The COD-AB governorate CHIRPS archive contains 24 GeoTIFFs, each representing an October-April seasonal precipitation total.
- The COD-AB MODIS archive contains 48 rasters: one seasonal NDVI median for each of 24 winters and each of the two MODIS tiles (h20v5 and h21v5).
- The land-cover seasonal response table therefore has one NDVI and one seasonal precipitation value per governorate, WorldCover class, and winter. It has no monthly or 16-day observations within each winter.
- The seasonal composites cannot be decomposed into monthly values, and assigning a season total to individual months would fabricate temporal information.

## Why a lag cannot be estimated

A lagged response analysis needs a temporally ordered predictor and response series at a common or explicitly reconciled temporal scale. A single seasonal precipitation total paired with a single seasonal NDVI median has no within-season ordering. Correlating one winter with the next winter would measure interannual association, not a rainfall-to-NDVI response delay.

## Required data for a future analysis

1. **CHIRPS:** monthly precipitation accumulations (or daily data aggregated to calendar months) for the same 24 October-April seasons, with acquisition/version metadata and consistent COD-AB spatial aggregation.
2. **MODIS:** QA-screened MOD13Q1 16-day NDVI observations for the same dates and spatial footprint, preserving acquisition dates rather than reducing all observations to a single seasonal median.
3. **Consistent support:** identical governorate and land-cover masks, documented valid-observation thresholds, and an explicit treatment of missing composites and unequal month lengths.
4. **Pre-specified tests:** same-period association and clearly defined 1- and 2-month precipitation lead/lag tests, with season/year blocking and sensitivity checks. Report sample sizes and uncertainty; avoid causal language.

## Interpretation safeguards

- WorldCover 2021 remains a fixed reference stratification, not a historical land-cover time series.
- Governorate-scale rainfall paired with class-specific NDVI is an ecological aggregation; it does not establish field-level crop response.
- Seasonal correlations already published in this project remain descriptive and must not be relabelled as lagged effects.
- No lag coefficient, optimum lag, forecast, causal effect, or statistical significance claim is produced by this readiness assessment.

## Reproducibility

This assessment was made against the processed project inventory at commit 9923f9798445d9637cb393b5eace65d360d632cf. It records a data-readiness decision only; it does not modify or replace any scientific raster or existing result table.
