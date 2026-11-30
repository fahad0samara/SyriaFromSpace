# Governorate-omission sensitivity of macroregion event-trend medians

## Purpose

This audit tests whether the descriptive macroregion median slopes from the spatial concentration analysis depend on one governorate. For each of 3 analytical macroregions, 4 event definitions and 5 metrics, the macroregion median adjusted trend slope was recalculated after omitting each governorate in turn. This produces 60 macroregion/metric/configuration summaries and 280 omission-level estimates.

## Primary definition results

For the consecutive >=1 mm/day definition, the negative event-count slope is retained across all governorate omissions in the north/northeast (median -0.904; omission range -0.952 to -0.856 events/cell/season/decade) and west/coastal/upland (median -0.952; -1.094 to -0.819). Positive top-event-share slopes remain positive in every omission for the northern macroregion (median +2.230 pp/decade; range +1.936 to +2.524) and western macroregion (+2.741; +2.683 to +2.970). In South/Damascus, the top-event-share median is positive (+0.585; omission range +0.219 to +1.071) but more modest.

Wet-day-frequency median signs reverse under governorate omission in the north; event count and longest dry spell signs are sensitive in the southern macroregion. Mean event duration and top-event share in the south are more stable than several other southern metrics.

## Interpretation

These omission ranges are robustness diagnostics, not confidence intervals. Macroregions are non-official analytical groupings and median governorate slopes give each governorate equal weight. The analysis does not account for spatial dependence, model uncertainty, temporal autocorrelation, or multiple comparisons. The underlying daily precipitation is CHIRPS v3 RNL, with daily timing derived through ERA5 disaggregation of pentadal CHIRPS totals; independent daily gauge validation is unavailable.

## Reproducibility

- Script: `src/analyze_chirps_v3_rnl_macroregion_governorate_omission.py`
- Tests: `tests/test_chirps_v3_rnl_macroregion_governorate_omission.py`
- Summary: `outputs/reports/chirps_v3_rnl_daily_events/macroregion_governorate_omission_sensitivity.csv`
- Influence table: `outputs/reports/chirps_v3_rnl_daily_events/macroregion_governorate_omission_influence.csv`
