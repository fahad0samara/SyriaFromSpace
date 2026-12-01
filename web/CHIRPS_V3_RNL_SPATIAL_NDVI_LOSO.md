# Leave-one-season-out stability of spatial cellwise NDVI associations

## Design

This audit revisits cellwise temporal Spearman correlations between winter MODIS NDVI and two CHIRPS v3 RNL event metrics (wet-day frequency and longest dry spell), using 24 seasons per cell (2001–02 through 2024–25). It analyzes the native CHIRPS-cell support for the primary `t1_consecutive` event definition and all-pixel records (`class_code=0`), with 7,375 cells. Each cell's correlation is recalculated 24 times, omitting one season per run. Partial rank correlations additionally control seasonal precipitation total.

This leave-one-season-out (LOSO) analysis summarizes whether individual cell correlation signs remain consistent across all 24 omissions, and whether precipitation-controlled estimates cross zero during omissions. These are sensitivity measures, not confidence intervals.

## Results

| Metric | Full-series median Spearman | Raw sign stable in all omissions | Median min/max across omissions | Full partial-rank median | Partial sign stable in all omissions | Partial estimates cross zero |
|---|---:|---:|---:|---:|---:|---:|
| Wet-day frequency | +0.272 | 83.8% | +0.179 / +0.371 | -0.074 | 58.8% | 41.2% |
| Longest dry spell | -0.236 | 84.7% | -0.342 / -0.153 | -0.068 | 57.0% | 43.0% |

Across 7,375 cells for each metric, the raw cellwise temporal association sign is stable through all single-season omissions for roughly 84% of cells. However, the precipitation-controlled associations are weaker: only about 57–59% of cells maintain their full-series partial-rank sign under every omission, while about 41–43% have partial-rank omission ranges crossing zero.

## Interpretation and limitations

The raw cellwise associations are not generally driven by any single winter, at least by this sign-stability criterion. That is a narrower conclusion than inferential robustness: it does not address temporal autocorrelation, multiple testing, the limited 24-season record, spatial dependence, or other confounding. The precipitation-controlled associations are weak and frequently cross zero under omission; they should not be portrayed as robust vegetation responses independent of precipitation totals.

CHIRPS v3 RNL daily timing is ERA5-based disaggregation of pentadal CHIRPS totals, not independently observed daily gauge data. MODIS NDVI is affected by phenology, quality and land management. These analyses are descriptive and non-causal.

## Reproducibility

Script: `src/analyze_chirps_v3_rnl_event_spatial_ndvi_leave_one_season_out.py`
Detailed cell output: `spatial_ndvi_cellwise_leave_one_season_out.csv`
Summary: `spatial_ndvi_cellwise_leave_one_season_out_summary.csv`
Method: 24 leave-one-season-out calculations per metric and cell, Spearman rank correlation; partial rank controlling seasonal precipitation total.
