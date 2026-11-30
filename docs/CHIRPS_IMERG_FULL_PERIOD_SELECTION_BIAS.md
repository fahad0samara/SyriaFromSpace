# Selection-bias audit: selected IMERG months versus the full wet-season record

## Purpose

The first CHIRPS-IMERG comparison used 15 months selected for two notable seven-month episodes (2002-03 and 2018-19) plus December 2012. This audit quantifies how those months differ from the remaining months in the full 168-month CHIRPS-available archive. It is not a new independent sample: the selected months were chosen because of prior extreme-event interest.

## Monthly comparison

| Group | Months | Median Pearson r | Median Spearman rho | Median cell difference (mm/month) | Median cell ratio |
|---|---:|---:|---:|---:|---:|
| Previously selected 15 months | 15 | 0.806 | 0.775 | -5.99 | 0.855 |
| Remaining 153 months | 153 | 0.782 | 0.674 | -1.97 | 0.875 |

## Wet-season comparison

| Group | Seasons | Median Pearson r | Median Spearman rho | Median cell difference (mm/season) | Median cell ratio |
|---|---:|---:|---:|---:|---:|
| Previously selected 2 seasons | 2 | 0.849 | 0.854 | -77.30 | 0.769 |
| Remaining 22 seasons | 22 | 0.878 | 0.844 | -16.65 | 0.897 |

## Interpretation

The selected 15 months have higher median spatial rank correlation than the remaining months, but their median cell-level difference is more negative. At the seasonal scale, the two selected event seasons show a much larger negative median CHIRPS-minus-IMERG difference and a lower median ratio than the other 22 seasons. This demonstrates that the selected-event subset is not representative of the full available wet-season record and should not be used to infer a national correction factor or climatological bias.

The two selected seasons are only two observations; their summary is descriptive and highly sensitive to episode selection. The remaining 22 seasons are also temporally dependent, and the 1,788 spatial cells are not independent. No significance tests are reported. Neither product is ground truth; IMERG Final monthly estimates include gauge information.

## Reproducibility

- `src/analyze_chirps_imerg_full_period_selection_bias.py`
- `outputs/reports/chirps_imerg_full_period_selection_bias_summary.csv`
- `web/chirps-imerg-full-period-selection-bias.png`
- `docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md` - parent full-period comparison report.
