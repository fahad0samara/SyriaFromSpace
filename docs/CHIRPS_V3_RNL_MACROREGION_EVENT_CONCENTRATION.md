# Macroregion temporal co-movement of event counts and top-event precipitation share

## Scope

For each of three analytical macroregions, the seasonal median across member governorates is calculated for two indicators: the area-weighted governorate mean event count and the area-weighted governorate mean top-event share. The analysis uses the primary consecutive wet-day threshold of 1 mm/day and 24 seasons from 2001-02 to 2024-25. The regional season values are medians across governorate trajectories, not spatially pooled pixel estimates.

## Results

| Region | Indicator | Sen slope / decade | Early 8-season median | Middle 8-season median | Recent 8-season median |
|---|---|---:|---:|---:|---:|
| North/northeast | Top-event share (%) | +3.821 pp | 16.257% | 21.410% | 22.218% |
| North/northeast | Event count | -3.449 | 20.318 | 16.276 | 16.725 |
| West/coastal/upland | Top-event share (%) | +2.976 pp | 15.510% | 20.312% | 19.666% |
| West/coastal/upland | Event count | -2.684 | 26.982 | 22.040 | 22.700 |
| South/Damascus | Top-event share (%) | +0.702 pp | 17.354% | 20.587% | 18.388% |
| South/Damascus | Event count | -0.505 | 22.763 | 21.875 | 21.673 |

Across 24 seasons, the rank association between the regional seasonal median top-event share and event count is negative in all three regions: north/northeast rho=-0.839; west/coastal/upland rho=-0.659; south/Damascus rho=-0.561. Governorate-level correlations are likewise negative in 13 of 14 governorates; Tartous is approximately zero (rho=0.010).

## Interpretation

The descriptive co-movement suggests that seasons with fewer defined events often have a greater share of precipitation assigned to the largest event. This is a statistical relationship between metrics constructed from the same daily product, not independent evidence of storm intensification, causal change, or physical mechanism. The top-event share numerator and event-count metric are both derived from event segmentation, so mathematical dependence is expected.

The regional trajectories are medians of governorate series, equal-weighting member administrative units. Macroregions are analytical, not official. Twenty-four seasons is a short time series; temporal/spatial dependence, multiple testing and local gauge validation are not addressed. Daily RNL timing is derived through ERA5 disaggregation of pentadal CHIRPS v3 totals; daily values are not independent daily gauge observations. Seasonal events/spells crossing boundaries are censored.

## Reproducibility

- Analysis: `src/analyze_chirps_v3_rnl_macroregion_event_concentration.py`
- Tests: `tests/test_chirps_v3_rnl_macroregion_event_concentration.py`
- Summary: `outputs/reports/chirps_v3_rnl_daily_events/macroregion_event_concentration_trajectories_summary.csv`
- Trajectories: `outputs/reports/chirps_v3_rnl_daily_events/macroregion_event_concentration_trajectories.csv`
