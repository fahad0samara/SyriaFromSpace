# Spatial block-bootstrap stability of rainfall-event / MODIS NDVI cellwise associations

## Design

The bootstrap resamples spatial blocks of CHIRPS grid cells (longitude/latitude binning) rather than individual cells, and summarizes the median of cellwise 24-season correlations. Four cellwise measures are examined: raw wet-day frequency correlation, its partial-rank version controlling the cell seasonal precipitation total, raw longest-dry-spell correlation, and its partial-rank precipitation-controlled version. The 500 replicates per block width are reproducible using seed 20261201. Block widths are 0.25, 0.5 and 1 degree. This procedure assesses spatial sampling stability of the cellwise median, not uncertainty in the fixed-effect panel coefficients or temporal trends.

## Results

| Metric | Full-grid median | 0.25? block 95% interval | 0.5? block 95% interval | 1? block 95% interval |
|---|---:|---:|---:|---:|
| Wet-day frequency, raw | +0.272 | +0.244 to +0.299 | +0.217 to +0.322 | +0.188 to +0.348 |
| Wet-day frequency, seasonal-rain partial rank | -0.074 | -0.093 to -0.054 | -0.103 to -0.043 | -0.116 to -0.028 |
| Longest dry spell, raw | -0.236 | -0.251 to -0.221 | -0.259 to -0.204 | -0.271 to -0.192 |
| Longest dry spell, seasonal-rain partial rank | -0.068 | -0.082 to -0.054 | -0.094 to -0.046 | -0.106 to -0.032 |

All four bootstrap intervals retain the sign of the full-grid median at each block width. Intervals widen with larger blocks, as expected from the smaller number of effective spatial units. The partial-rank estimates remain small and negative. These intervals should not be read as inferential evidence about causality or a population of independent cells; cellwise temporal correlations themselves use only 24 seasons, and spatial blocks are an approximate dependence adjustment.

## Interpretation and caveats

The spatial median relationships are robust to the tested block widths but are attenuated when cell seasonal precipitation totals are controlled. Robust spatial sign stability does not resolve temporal autocorrelation, the short 24-season series, CHIRPS v3 RNL daily disaggregation (ERA5 partitioning of pentadal totals), MODIS NDVI quality/phenology effects, irrigation, land management or other confounding. The bootstrap is conducted on the distribution of cellwise coefficients; it does not bootstrap each 24-season time series or recompute cellwise correlations under leave-one-season-out. That separate temporal influence test remains a future sensitivity check.

## Reproducibility

Script: `src/analyze_chirps_v3_rnl_event_spatial_ndvi_stability.py`
Replicates: `spatial_ndvi_cellwise_block_bootstrap.csv`
Summary: `spatial_ndvi_cellwise_block_bootstrap_summary.csv`
