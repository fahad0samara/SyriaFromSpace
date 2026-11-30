# Signed CHIRPS–IMERG disagreement by mean precipitation intensity

## Design

The 15 selected months on the native 0.1-degree IMERG grid (1,788 cells per month) are stratified by the arithmetic mean of CHIRPS and IMERG monthly amounts. Signed difference is CHIRPS minus IMERG. This avoids assigning strata exclusively from one product but conditions on a constructed quantity involving both estimates. The selected-month design remains selection-conditioned and cannot establish either product as truth. Geographic block bootstrap resamples 0.5- and 1-degree blocks; 150 draws per bin and block scale.

## Point summaries

| Intensity bin (mm/month) | n | Median signed difference | Median absolute difference | Median ratio | CHIRPS higher share |
|---|---:|---:|---:|---:|---:|
| 0-25 | 6460 | 0.45 | 9.08 | 1.028 | 51.4% |
| 25-50 | 8317 | -5.21 | 12.37 | 0.870 | 37.6% |
| 50-100 | 8667 | -14.24 | 22.39 | 0.807 | 30.6% |
| 100-200 | 2646 | -25.47 | 34.56 | 0.817 | 25.0% |
| 200+ | 730 | 83.19 | 85.51 | 1.363 | 81.6% |

## Spatial block sensitivity

Intervals are percentile ranges of bootstrap medians, not independent-cell confidence intervals or validation uncertainty.

### 0.5-degree blocks

| Bin | Signed median 95% range | Absolute median range | Ratio median range | Share CHIRPS higher |
|---|---:|---:|---:|---:|
| 0-25 | -0.65 to 1.42 | 7.82 to 10.33 | 0.957 to 1.112 | 47.9% to 54.9% |
| 100-200 | -32.22 to -18.60 | 30.28 to 39.80 | 0.779 to 0.870 | 19.3% to 32.1% |
| 200+ | 24.86 to 113.13 | 39.08 to 113.13 | 1.105 to 1.490 | 64.6% to 89.9% |
| 25-50 | -6.81 to -3.45 | 11.51 to 13.51 | 0.829 to 0.910 | 33.7% to 41.9% |
| 50-100 | -16.95 to -10.73 | 19.88 to 24.64 | 0.776 to 0.850 | 27.2% to 35.4% |
### 1.0-degree blocks

| Bin | Signed median 95% range | Absolute median range | Ratio median range | Share CHIRPS higher |
|---|---:|---:|---:|---:|
| 0-25 | -1.42 to 2.36 | 6.99 to 10.61 | 0.907 to 1.186 | 46.4% to 59.2% |
| 100-200 | -32.41 to -17.62 | 27.93 to 40.55 | 0.776 to 0.883 | 16.3% to 33.7% |
| 200+ | 29.16 to 104.77 | 42.11 to 105.08 | 1.117 to 1.443 | 68.3% to 87.3% |
| 25-50 | -7.97 to -2.10 | 10.45 to 13.87 | 0.802 to 0.947 | 31.8% to 44.7% |
| 50-100 | -18.54 to -9.01 | 19.91 to 25.35 | 0.756 to 0.873 | 24.5% to 37.9% |

## Figure

![Signed differences by precipitation intensity](../web/chirps-imerg-intensity-signed-difference.png)

## Limitations

- The 15 months were selected, not a continuous full record.
- Spatial dependence, selected extreme episodes, and overlapping product inputs may affect patterns.
- Both products are estimates; no ground truth is supplied.
- Mean intensity strata are descriptive and mathematically include both products.