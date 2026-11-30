# CHIRPS-IMERG event concordance at native IMERG support

## Scope

This analysis repeats the event-footprint and timing comparison after aggregating CHIRPS to the native approximately 0.1-degree IMERG grid. It uses 1,788 native cells with at least 99.9% CHIRPS source coverage per month, 26,820 cell-month records, and the same 15 selected months. Thresholds are 50, 100, 150 and 200 mm/month. Two consecutive seven-month windows are analysed separately; December 2012 is a single-month comparison only.

Event presence is at least one threshold-exceeding month; duration is the number of qualifying months; peak and onset timing are compared only where both products register an event. The scale comparison below contrasts this full-support native grid with the earlier 0.05-degree full-Syria panel; the spatial domain and grid support both differ, so changes cannot be attributed to resolution alone.

## Native-grid monthly spatial overlap

| Threshold | Month | CHIRPS cells | IMERG cells | Shared | Jaccard |
|---:|---|---:|---:|---:|---:|
| 50 | 2002-10 | 28 | 0 | 0 | 0.000 |
| 50 | 2002-11 | 157 | 472 | 132 | 0.266 |
| 50 | 2002-12 | 535 | 864 | 516 | 0.584 |
| 50 | 2003-01 | 604 | 920 | 578 | 0.611 |
| 50 | 2003-02 | 553 | 1269 | 553 | 0.436 |
| 50 | 2003-03 | 971 | 1184 | 864 | 0.669 |
| 50 | 2003-04 | 180 | 131 | 127 | 0.690 |
| 50 | 2012-12 | 726 | 1200 | 726 | 0.605 |
| 50 | 2018-10 | 971 | 656 | 599 | 0.583 |
| 50 | 2018-11 | 1341 | 1405 | 1235 | 0.817 |
| 50 | 2018-12 | 774 | 1615 | 765 | 0.471 |
| 50 | 2019-01 | 564 | 869 | 524 | 0.576 |
| 50 | 2019-02 | 1141 | 1022 | 940 | 0.769 |
| 50 | 2019-03 | 921 | 976 | 847 | 0.807 |
| 50 | 2019-04 | 540 | 849 | 490 | 0.545 |
| 100 | 2002-10 | 0 | 0 | 0 | nan |
| 100 | 2002-11 | 40 | 0 | 0 | 0.000 |
| 100 | 2002-12 | 198 | 336 | 177 | 0.496 |
| 100 | 2003-01 | 161 | 254 | 144 | 0.531 |
| 100 | 2003-02 | 280 | 710 | 280 | 0.394 |
| 100 | 2003-03 | 181 | 319 | 176 | 0.543 |
| 100 | 2003-04 | 19 | 0 | 0 | 0.000 |
| 100 | 2012-12 | 391 | 730 | 391 | 0.536 |
| 100 | 2018-10 | 74 | 0 | 0 | 0.000 |
| 100 | 2018-11 | 84 | 504 | 21 | 0.037 |
| 100 | 2018-12 | 320 | 1115 | 320 | 0.287 |
| 100 | 2019-01 | 219 | 341 | 214 | 0.618 |
| 100 | 2019-02 | 269 | 228 | 216 | 0.769 |
| 100 | 2019-03 | 253 | 525 | 230 | 0.420 |
| 100 | 2019-04 | 161 | 111 | 98 | 0.563 |
| 150 | 2002-10 | 0 | 0 | 0 | nan |
| 150 | 2002-11 | 5 | 0 | 0 | 0.000 |
| 150 | 2002-12 | 97 | 134 | 89 | 0.627 |
| 150 | 2003-01 | 80 | 83 | 59 | 0.567 |
| 150 | 2003-02 | 179 | 360 | 174 | 0.477 |
| 150 | 2003-03 | 85 | 123 | 76 | 0.576 |
| 150 | 2003-04 | 0 | 0 | 0 | nan |
| 150 | 2012-12 | 261 | 333 | 260 | 0.778 |
| 150 | 2018-10 | 1 | 0 | 0 | 0.000 |
| 150 | 2018-11 | 22 | 1 | 0 | 0.000 |
| 150 | 2018-12 | 164 | 436 | 148 | 0.327 |
| 150 | 2019-01 | 119 | 148 | 110 | 0.701 |
| 150 | 2019-02 | 119 | 69 | 69 | 0.580 |
| 150 | 2019-03 | 90 | 100 | 70 | 0.583 |
| 150 | 2019-04 | 48 | 2 | 1 | 0.020 |
| 200 | 2002-10 | 0 | 0 | 0 | nan |
| 200 | 2002-11 | 0 | 0 | 0 | nan |
| 200 | 2002-12 | 69 | 26 | 26 | 0.377 |
| 200 | 2003-01 | 45 | 23 | 14 | 0.259 |
| 200 | 2003-02 | 101 | 155 | 97 | 0.610 |
| 200 | 2003-03 | 66 | 28 | 28 | 0.424 |
| 200 | 2003-04 | 0 | 0 | 0 | nan |
| 200 | 2012-12 | 180 | 214 | 179 | 0.833 |
| 200 | 2018-10 | 0 | 0 | 0 | nan |
| 200 | 2018-11 | 0 | 0 | 0 | nan |
| 200 | 2018-12 | 111 | 193 | 91 | 0.427 |
| 200 | 2019-01 | 78 | 60 | 55 | 0.663 |
| 200 | 2019-02 | 84 | 15 | 15 | 0.179 |
| 200 | 2019-03 | 26 | 7 | 1 | 0.031 |
| 200 | 2019-04 | 22 | 0 | 0 | 0.000 |

## Episode timing metrics

| Threshold | Episode | CHIRPS event cells | IMERG event cells | Shared | Event-cell Jaccard | Peak-month match | Onset match |
|---:|---|---:|---:|---:|---:|---:|---:|
| 50 | 2002-03 | 1075 | 1517 | 1055 | 0.686 | 0.322 | 0.471 |
| 50 | 2018-19 | 1626 | 1644 | 1585 | 0.941 | 0.276 | 0.596 |
| 100 | 2002-03 | 331 | 710 | 329 | 0.462 | 0.717 | 0.559 |
| 100 | 2018-19 | 446 | 1190 | 417 | 0.342 | 0.391 | 0.441 |
| 150 | 2002-03 | 194 | 360 | 189 | 0.518 | 0.820 | 0.772 |
| 150 | 2018-19 | 178 | 463 | 170 | 0.361 | 0.459 | 0.753 |
| 200 | 2002-03 | 108 | 155 | 102 | 0.634 | 0.824 | 0.569 |
| 200 | 2018-19 | 125 | 194 | 99 | 0.450 | 0.576 | 0.919 |

## Scale comparison with the 0.05-degree full-Syria panel

| Threshold | Episode | 0.05-degree cells | 0.05 Jaccard | 0.1-degree cells | 0.1 Jaccard | Peak match 0.05 | Peak match 0.1 |
|---:|---|---:|---:|---:|---:|---:|---:|
| 50 | 2002-03 | 7428 | 0.693 | 1788 | 0.686 | 0.334 | 0.322 |
| 50 | 2018-19 | 7428 | 0.938 | 1788 | 0.941 | 0.279 | 0.276 |
| 100 | 2002-03 | 7428 | 0.486 | 1788 | 0.462 | 0.696 | 0.717 |
| 100 | 2018-19 | 7428 | 0.370 | 1788 | 0.342 | 0.383 | 0.391 |
| 150 | 2002-03 | 7428 | 0.526 | 1788 | 0.518 | 0.795 | 0.820 |
| 150 | 2018-19 | 7428 | 0.387 | 1788 | 0.361 | 0.477 | 0.459 |
| 200 | 2002-03 | 7428 | 0.611 | 1788 | 0.634 | 0.777 | 0.824 |
| 200 | 2018-19 | 7428 | 0.457 | 1788 | 0.450 | 0.579 | 0.576 |

## Spatial block sensitivity

Geographic blocks of 0.5 and 1.0 degrees were resampled for 1,000 replicates (seed 20261130). These intervals assess spatial sensitivity within this selected panel, not population-level uncertainty.

| Threshold | Episode | Block width | Metric | Blocks | Estimate | 95% interval |
|---:|---|---:|---|---:|---:|---:|
| 50 | 2002-03 | 0.5 deg | event_cell_jaccard | 94 | 0.685 | 0.600-0.766 |
| 50 | 2002-03 | 0.5 deg | peak_month_match | 94 | 0.323 | 0.228-0.430 |
| 50 | 2002-03 | 1.0 deg | event_cell_jaccard | 32 | 0.689 | 0.546-0.806 |
| 50 | 2002-03 | 1.0 deg | peak_month_match | 32 | 0.314 | 0.162-0.506 |
| 50 | 2018-19 | 0.5 deg | event_cell_jaccard | 94 | 0.941 | 0.899-0.976 |
| 50 | 2018-19 | 0.5 deg | peak_month_match | 94 | 0.273 | 0.208-0.345 |
| 50 | 2018-19 | 1.0 deg | event_cell_jaccard | 32 | 0.945 | 0.869-0.990 |
| 50 | 2018-19 | 1.0 deg | peak_month_match | 32 | 0.275 | 0.198-0.363 |
| 100 | 2002-03 | 0.5 deg | event_cell_jaccard | 94 | 0.464 | 0.317-0.616 |
| 100 | 2002-03 | 0.5 deg | peak_month_match | 94 | 0.714 | 0.527-0.854 |
| 100 | 2002-03 | 1.0 deg | event_cell_jaccard | 32 | 0.454 | 0.250-0.690 |
| 100 | 2002-03 | 1.0 deg | peak_month_match | 32 | 0.708 | 0.414-0.882 |
| 100 | 2018-19 | 0.5 deg | event_cell_jaccard | 94 | 0.344 | 0.235-0.448 |
| 100 | 2018-19 | 0.5 deg | peak_month_match | 94 | 0.391 | 0.291-0.507 |
| 100 | 2018-19 | 1.0 deg | event_cell_jaccard | 32 | 0.341 | 0.178-0.525 |
| 100 | 2018-19 | 1.0 deg | peak_month_match | 32 | 0.389 | 0.288-0.541 |
| 150 | 2002-03 | 0.5 deg | event_cell_jaccard | 94 | 0.520 | 0.327-0.685 |
| 150 | 2002-03 | 0.5 deg | peak_month_match | 94 | 0.818 | 0.636-0.938 |
| 150 | 2002-03 | 1.0 deg | event_cell_jaccard | 32 | 0.514 | 0.221-0.742 |
| 150 | 2002-03 | 1.0 deg | peak_month_match | 32 | 0.806 | 0.460-0.957 |
| 150 | 2018-19 | 0.5 deg | event_cell_jaccard | 94 | 0.357 | 0.220-0.532 |
| 150 | 2018-19 | 0.5 deg | peak_month_match | 94 | 0.456 | 0.290-0.642 |
| 150 | 2018-19 | 1.0 deg | event_cell_jaccard | 32 | 0.358 | 0.161-0.607 |
| 150 | 2018-19 | 1.0 deg | peak_month_match | 32 | 0.453 | 0.286-0.708 |
| 200 | 2002-03 | 0.5 deg | event_cell_jaccard | 94 | 0.630 | 0.369-0.872 |
| 200 | 2002-03 | 0.5 deg | peak_month_match | 94 | 0.826 | 0.625-0.944 |
| 200 | 2002-03 | 1.0 deg | event_cell_jaccard | 32 | 0.634 | 0.456-0.781 |
| 200 | 2002-03 | 1.0 deg | peak_month_match | 32 | 0.815 | 0.461-0.957 |
| 200 | 2018-19 | 0.5 deg | event_cell_jaccard | 94 | 0.440 | 0.207-0.691 |
| 200 | 2018-19 | 0.5 deg | peak_month_match | 94 | 0.580 | 0.373-0.764 |
| 200 | 2018-19 | 1.0 deg | event_cell_jaccard | 32 | 0.455 | 0.153-0.631 |
| 200 | 2018-19 | 1.0 deg | peak_month_match | 32 | 0.578 | 0.357-0.929 |

## Interpretation and limitations

These results test whether event-footprint and timing discrepancies remain when CHIRPS is aggregated to IMERG native support. The comparison is still conditional on the 15 selected months and the full-coverage interior-cell mask. The 0.05 versus 0.1 degree comparison changes both spatial resolution and geographic support, so it is a sensitivity analysis rather than a pure resolution experiment. Cells and months are spatially and temporally dependent; no naive inferential p-values are used.

IMERG Final V07B is a merged microwave-infrared-gauge product. Gauge-relative weighting is a product diagnostic, not independent validation. Neither product is ground truth. Results are descriptive concordance, not accuracy assessment, validation, calibration, or causal inference.

## Outputs

- `outputs/reports/chirps_imerg_native_event_monthly_concordance.csv` - monthly event footprints.
- `outputs/reports/chirps_imerg_native_event_episode_cells.csv` - cell-level episode metrics.
- `outputs/reports/chirps_imerg_native_event_episode_summary.csv` - episode summaries.
- `outputs/reports/chirps_imerg_native_event_scale_comparison.csv` - 0.05 versus 0.1 degree sensitivity.
- `outputs/reports/chirps_imerg_native_event_spatial_block_bootstrap.csv` - spatial block intervals.
- `web/chirps-imerg-native-event-concordance.png` - monthly Jaccard figure.
