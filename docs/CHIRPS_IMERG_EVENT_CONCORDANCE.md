# CHIRPS–IMERG event timing and spatial concordance

## Scope and design

This analysis reuses the matched 7,428-cell Syria panel for 15 selected months (111,420 cell-month pairs): October 2002–April 2003, December 2012, and October 2018–April 2019. It does not extend the IMERG comparison to a continuous climatology. Four absolute monthly precipitation thresholds (50, 100, 150 and 200 mm) define an event at a cell-month. Monthly spatial Jaccard measures overlap of the two products’ event footprints. Episode metrics are computed separately for the two contiguous seven-month windows; December 2012 is retained only in month-specific metrics because it is an isolated selected month.

For each episode and threshold, event presence means at least one threshold-exceeding month; event duration is the number of qualifying months; longest run counts consecutive qualifying months. Onset and peak month are compared only for cells where both products register an event. Peak month is the month of each product’s maximum precipitation within that episode, which need not exceed the event threshold.

## Results

### Monthly spatial overlap

| Threshold | Month | CHIRPS event cells | IMERG event cells | Shared | Jaccard |
|---:|---|---:|---:|---:|---:|
| 50 | 2002-10 | 132 | 0 | 0 | 0.000 |
| 50 | 2002-11 | 725 | 1968 | 594 | 0.283 |
| 50 | 2002-12 | 2327 | 3653 | 2240 | 0.599 |
| 50 | 2003-01 | 2593 | 3867 | 2485 | 0.625 |
| 50 | 2003-02 | 2380 | 5294 | 2380 | 0.450 |
| 50 | 2003-03 | 4071 | 4948 | 3611 | 0.668 |
| 50 | 2003-04 | 815 | 595 | 561 | 0.661 |
| 50 | 2012-12 | 3090 | 4991 | 3089 | 0.619 |
| 50 | 2018-10 | 4083 | 2762 | 2518 | 0.582 |
| 50 | 2018-11 | 5572 | 5831 | 5131 | 0.818 |
| 50 | 2018-12 | 3325 | 6700 | 3288 | 0.488 |
| 50 | 2019-01 | 2475 | 3661 | 2291 | 0.596 |
| 50 | 2019-02 | 4760 | 4285 | 3933 | 0.769 |
| 50 | 2019-03 | 3881 | 4106 | 3589 | 0.816 |
| 50 | 2019-04 | 2285 | 3585 | 2090 | 0.553 |
| 100 | 2002-10 | 0 | 0 | 0 | nan |
| 100 | 2002-11 | 194 | 0 | 0 | 0.000 |
| 100 | 2002-12 | 909 | 1460 | 803 | 0.513 |
| 100 | 2003-01 | 714 | 1095 | 631 | 0.536 |
| 100 | 2003-02 | 1232 | 3026 | 1232 | 0.407 |
| 100 | 2003-03 | 845 | 1405 | 820 | 0.573 |
| 100 | 2003-04 | 95 | 0 | 0 | 0.000 |
| 100 | 2012-12 | 1709 | 3097 | 1709 | 0.552 |
| 100 | 2018-10 | 344 | 0 | 0 | 0.000 |
| 100 | 2018-11 | 418 | 2088 | 119 | 0.050 |
| 100 | 2018-12 | 1427 | 4669 | 1427 | 0.306 |
| 100 | 2019-01 | 1012 | 1498 | 978 | 0.638 |
| 100 | 2019-02 | 1188 | 1011 | 958 | 0.772 |
| 100 | 2019-03 | 1200 | 2242 | 1074 | 0.454 |
| 100 | 2019-04 | 728 | 518 | 447 | 0.559 |
| 150 | 2002-10 | 0 | 0 | 0 | nan |
| 150 | 2002-11 | 31 | 0 | 0 | 0.000 |
| 150 | 2002-12 | 446 | 615 | 404 | 0.615 |
| 150 | 2003-01 | 354 | 361 | 265 | 0.589 |
| 150 | 2003-02 | 787 | 1566 | 765 | 0.482 |
| 150 | 2003-03 | 386 | 539 | 336 | 0.570 |
| 150 | 2003-04 | 4 | 0 | 0 | 0.000 |
| 150 | 2012-12 | 1148 | 1452 | 1139 | 0.780 |
| 150 | 2018-10 | 12 | 0 | 0 | 0.000 |
| 150 | 2018-11 | 92 | 4 | 0 | 0.000 |
| 150 | 2018-12 | 748 | 1885 | 671 | 0.342 |
| 150 | 2019-01 | 558 | 665 | 519 | 0.737 |
| 150 | 2019-02 | 519 | 313 | 309 | 0.591 |
| 150 | 2019-03 | 416 | 469 | 320 | 0.566 |
| 150 | 2019-04 | 231 | 22 | 17 | 0.072 |
| 200 | 2002-10 | 0 | 0 | 0 | nan |
| 200 | 2002-11 | 0 | 0 | 0 | nan |
| 200 | 2002-12 | 320 | 123 | 123 | 0.384 |
| 200 | 2003-01 | 207 | 109 | 63 | 0.249 |
| 200 | 2003-02 | 447 | 690 | 419 | 0.584 |
| 200 | 2003-03 | 294 | 131 | 131 | 0.446 |
| 200 | 2003-04 | 0 | 0 | 0 | nan |
| 200 | 2012-12 | 784 | 923 | 773 | 0.828 |
| 200 | 2018-10 | 0 | 0 | 0 | nan |
| 200 | 2018-11 | 1 | 0 | 0 | 0.000 |
| 200 | 2018-12 | 497 | 852 | 401 | 0.423 |
| 200 | 2019-01 | 374 | 272 | 247 | 0.619 |
| 200 | 2019-02 | 366 | 74 | 74 | 0.202 |
| 200 | 2019-03 | 127 | 45 | 12 | 0.075 |
| 200 | 2019-04 | 86 | 0 | 0 | 0.000 |

### Episode-level temporal concordance

| Threshold | Episode | CHIRPS event cells | IMERG event cells | Shared | Event-cell Jaccard | Presence agreement? | Peak-month match* | Onset match* |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 50 | 2002-03 | 4524 | 6307 | 4435 | 0.693 | 0.736 | 0.334 | 0.478 |
| 50 | 2018-19 | 6737 | 6820 | 6563 | 0.938 | 0.942 | 0.279 | 0.595 |
| 100 | 2002-03 | 1483 | 3026 | 1474 | 0.486 | 0.790 | 0.696 | 0.547 |
| 100 | 2018-19 | 2000 | 4969 | 1883 | 0.370 | 0.569 | 0.383 | 0.435 |
| 150 | 2002-03 | 858 | 1566 | 836 | 0.526 | 0.899 | 0.795 | 0.754 |
| 150 | 2018-19 | 843 | 2008 | 796 | 0.387 | 0.831 | 0.477 | 0.737 |
| 200 | 2002-03 | 494 | 690 | 449 | 0.611 | 0.961 | 0.777 | 0.543 |
| 200 | 2018-19 | 587 | 861 | 454 | 0.457 | 0.927 | 0.579 | 0.881 |

*Among cells with an event in both products. Overall presence agreement includes cells where neither product crosses the threshold and can be high when events are rare. Event-cell Jaccard is more informative for sparse events.

### Geographic block-bootstrap sensitivity

Geographic blocks were resampled (1,000 replicates; seed 20261130) at 0.5- and 1.0-degree widths. These intervals describe spatial sensitivity within this selected panel; they are not population-level sampling uncertainty.

| Threshold | Episode | Block width | Metric | Blocks | Estimate | 95% interval |
|---:|---|---:|---|---:|---:|---:|
| 50 | 2002-03 | 0.5 deg | event_cell_jaccard | 100 | 0.693 | 0.617-0.775 |
| 50 | 2002-03 | 0.5 deg | peak_month_match | 100 | 0.331 | 0.235-0.441 |
| 50 | 2018-19 | 0.5 deg | event_cell_jaccard | 100 | 0.939 | 0.896-0.971 |
| 50 | 2018-19 | 0.5 deg | peak_month_match | 100 | 0.280 | 0.215-0.347 |
| 100 | 2002-03 | 0.5 deg | event_cell_jaccard | 100 | 0.485 | 0.353-0.614 |
| 100 | 2002-03 | 0.5 deg | peak_month_match | 100 | 0.692 | 0.537-0.821 |
| 100 | 2018-19 | 0.5 deg | event_cell_jaccard | 100 | 0.369 | 0.268-0.477 |
| 100 | 2018-19 | 0.5 deg | peak_month_match | 100 | 0.386 | 0.283-0.487 |
| 150 | 2002-03 | 0.5 deg | event_cell_jaccard | 100 | 0.526 | 0.346-0.702 |
| 150 | 2002-03 | 0.5 deg | peak_month_match | 100 | 0.798 | 0.629-0.913 |
| 150 | 2018-19 | 0.5 deg | event_cell_jaccard | 100 | 0.391 | 0.246-0.550 |
| 150 | 2018-19 | 0.5 deg | peak_month_match | 100 | 0.483 | 0.322-0.658 |
| 200 | 2002-03 | 0.5 deg | event_cell_jaccard | 100 | 0.611 | 0.366-0.803 |
| 200 | 2002-03 | 0.5 deg | peak_month_match | 100 | 0.779 | 0.607-0.906 |
| 200 | 2018-19 | 0.5 deg | event_cell_jaccard | 100 | 0.449 | 0.245-0.679 |
| 200 | 2018-19 | 0.5 deg | peak_month_match | 100 | 0.582 | 0.386-0.775 |
| 50 | 2002-03 | 1.0 deg | event_cell_jaccard | 34 | 0.700 | 0.562-0.825 |
| 50 | 2002-03 | 1.0 deg | peak_month_match | 34 | 0.333 | 0.187-0.506 |
| 50 | 2018-19 | 1.0 deg | event_cell_jaccard | 34 | 0.943 | 0.865-0.986 |
| 50 | 2018-19 | 1.0 deg | peak_month_match | 34 | 0.277 | 0.207-0.362 |
| 100 | 2002-03 | 1.0 deg | event_cell_jaccard | 34 | 0.483 | 0.287-0.698 |
| 100 | 2002-03 | 1.0 deg | peak_month_match | 34 | 0.689 | 0.400-0.862 |
| 100 | 2018-19 | 1.0 deg | event_cell_jaccard | 34 | 0.370 | 0.216-0.556 |
| 100 | 2018-19 | 1.0 deg | peak_month_match | 34 | 0.381 | 0.266-0.502 |
| 150 | 2002-03 | 1.0 deg | event_cell_jaccard | 34 | 0.520 | 0.257-0.736 |
| 150 | 2002-03 | 1.0 deg | peak_month_match | 34 | 0.792 | 0.469-0.941 |
| 150 | 2018-19 | 1.0 deg | event_cell_jaccard | 34 | 0.392 | 0.198-0.595 |
| 150 | 2018-19 | 1.0 deg | peak_month_match | 34 | 0.483 | 0.288-0.684 |
| 200 | 2002-03 | 1.0 deg | event_cell_jaccard | 34 | 0.609 | 0.416-0.715 |
| 200 | 2002-03 | 1.0 deg | peak_month_match | 34 | 0.769 | 0.480-0.925 |
| 200 | 2018-19 | 1.0 deg | event_cell_jaccard | 34 | 0.457 | 0.169-0.645 |
| 200 | 2018-19 | 1.0 deg | peak_month_match | 34 | 0.580 | 0.389-0.874 |

## Interpretation and limitations

These metrics distinguish footprint overlap from event timing: two products can flag the same cell somewhere in an episode but disagree on the months in which the threshold is crossed. Episode summaries are conditional on two selected seven-month windows and the thresholds; they are not unbiased estimates of general product agreement. December 2012 is a single selected month and cannot support event-duration or onset inference.

The IMERG values in this panel were previously matched/interpolated to CHIRPS cell centres. The nominal 0.05-degree cell count must not be interpreted as 7,428 independent native-resolution IMERG observations. Spatial dependence, differing product support, selection of months for prior extreme-event analysis, and the absence of ground truth remain. These are descriptive concordance diagnostics, not product validation, causal attribution, or evidence that either product is correct.

## Outputs

- `outputs/reports/chirps_imerg_event_month_spatial_concordance.csv` - per-month event-footprint overlap by threshold.
- `outputs/reports/chirps_imerg_event_episode_cell_metrics.csv` - cell-level event presence, duration, longest run, onset and peak month.
- `outputs/reports/chirps_imerg_event_episode_summary.csv` - episode-level summary metrics.
- `outputs/reports/chirps_imerg_event_concordance_spatial_block_bootstrap.csv` - geographic block-bootstrap sensitivity.
- `web/chirps-imerg-event-concordance.png` - monthly spatial Jaccard plot.
