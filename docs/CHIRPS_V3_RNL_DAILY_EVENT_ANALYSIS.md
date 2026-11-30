# Daily rainfall-event characteristics in Syria from CHIRPS v3 RNL (2001-02 to 2024-25)

## Status and scope

The full daily CHIRPS v3.0 RNL final archive was acquired for 24 October-April wet seasons, 1 October 2001 through 30 April 2025. The extracted matrix contains 5,094 days by 7,428 Syria ADM0 grid-cell centres (37,838,232 cell-days). The extraction manifest contains 5,094 unique complete dates, with no partial days, failed days, or missing in-boundary cells. The matrix has no nodata sentinel, non-finite, or negative values; observed range is 0 to 224.6708 mm/day.

This analysis is a descriptive event characterization, not a daily gauge-validation study, hydrological simulation, or causal attribution. The RNL product distributes pentadal CHIRPS v3 precipitation totals to daily values using ERA5 daily precipitation. Daily event timing and intensity are therefore model-disaggregated within pentadal totals, not independent daily rain-gauge observations.

## Data and spatial support

- Product: CHIRPS v3.0 daily RNL final; one-band float32 daily precipitation in mm; 0.05-degree EPSG:4326 grid.
- Collection index: WFP Humanitarian Data Cube / Source Cooperative STAC GeoParquet. Collection documentation reports CC BY 4.0 and citation DOI `10.15780/G2JQ0P`.
- Official CHC directory pattern: `https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/rnl/<year>/`.
- Boundary: OCHA/HDX Syria COD-AB ADM0 GeoJSON; 7,428 grid-cell centres fall within Syria. Governorates use the matching OCHA/HDX COD-AB ADM1 GeoJSON (14 polygons) with point-in-polygon assignment of cell centres. Every cell matched exactly one governorate.
- Cell-area weighting: cosine of cell-centre latitude, an approximation for a regular longitude/latitude grid. It is not exact polygon-intersection weighting.
- Data are restricted to October-April; events and dry spells that cross 1 October or 30 April are season-boundary censored.

## Event definitions

A wet day is precipitation greater than or equal to a specified threshold. Consecutive wet days form an event. Four configurations were evaluated:

1. `t0p1_consecutive`: threshold >=0.1 mm/day, consecutive wet days.
2. `t1_consecutive`: threshold >=1 mm/day, consecutive wet days (primary definition).
3. `t5_consecutive`: threshold >=5 mm/day, consecutive wet days.
4. `t1_bridge1day`: threshold >=1 mm/day, with two wet runs joined when separated by exactly one sub-threshold day.

For the one-day bridge, the intervening sub-threshold day remains excluded from the wet-day count but is included in event duration and event precipitation amount. This sensitivity changes event grouping, not the wet-day frequency or longest raw dry spell.

Per cell and season, the analysis records wet-day count/frequency, event count, mean/median/longest event duration, mean and maximum event amount, maximum event daily peak, top-event share of seasonal precipitation, longest dry spell, and mean inter-event dry interval. The event catalogue records start/end dates, duration, wet-day count, bridged gap days, event amount, peak daily amount, and event share of the season.

## Data and output validation

- Array dimensions: `(5094, 7428)`; dtype `float32`.
- Date axis: 5,094 unique, strictly increasing dates, 2001-10-01 to 2025-04-30.
- Daily manifest: 5,094 rows; all `complete`; every day has 7,428/7,428 valid cells.
- Array values: zero nodata sentinels, zero non-finite values, zero negative values.
- Cell-season summaries: 713,088 rows = 24 seasons x 7,428 cells x 4 configurations; every season/configuration contains 7,428 cells.
- Governorate summaries: 1,344 rows = 24 seasons x 14 governorates x 4 configurations; governorate cell counts sum to 7,428 for every season/configuration.
- National summaries: 96 rows = 24 seasons x 4 configurations.
- Event catalogue: 11,392,849 rows. Chunk validation found zero violations in event duration, wet-day count, bridged-day arithmetic, event amount versus peak daily amount, seasonal date bounds, or event-share bounds. For all 96 season/configuration groups, event-catalogue row counts exactly match the sum of cell-level event counts.

## National results

Values below are medians across the 24 season-level national area-weighted means; they are not pooled cell-day estimates.

| Configuration | Wet-day frequency | Events per cell/season | Mean event duration | Longest dry spell |
|---|---:|---:|---:|---:|
| >=0.1 mm/day | 26.80% | 19.42 | 2.84 days | 34.43 days |
| >=1 mm/day (primary) | 15.68% | 17.64 | 1.90 days | 39.60 days |
| >=1 mm/day + one-day bridge | 15.68% | 14.44 | 2.48 days | 39.60 days |
| >=5 mm/day | 6.52% | 10.33 | 1.31 days | 59.15 days |

Under the primary >=1 mm/day definition, the 2018-19 season had the highest national area-weighted wet-day frequency (28.47%) and event count (28.37 per cell). The 2024-25 season had the lowest wet-day frequency (9.79%) and event count (12.23 per cell), and the longest national area-weighted dry spell (56.25 days). The top event accounted for a median 19.97% of each cell's seasonal precipitation when averaged spatially; the seasonal area-weighted mean of cell-level top-event shares reached 26.40% in 2021-22 and 26.39% in 2024-25.

The one-day-gap bridge reduced the median event count by 18.16% and increased median mean-event duration by 33.8% relative to consecutive >=1 mm/day events. This illustrates that event frequency and duration depend materially on the event grouping rule.

Descriptive Theil-Sen slopes across the 24 season-level national summaries for the primary definition were:

- Wet-day frequency: -1.90 percentage points per decade.
- Event count: -2.45 events per cell per season per decade.
- Longest dry spell: +5.31 days per decade.
- Top-event share: +3.44 percentage points per decade.

These are descriptive slopes only. No p-values or formal significance claims are made; the series is short, seasonally censored, spatially dependent, and derived from ERA5-based daily disaggregation.

## Governorate patterns

The following are medians across 24 season-level governorate area-weighted means under the primary >=1 mm/day definition.

| Governorate | Wet-day frequency | Longest dry spell |
|---|---:|---:|
| Lattakia | 43.91% | 13.05 days |
| Tartous | 43.04% | 14.30 days |
| Quneitra | 34.76% | 25.94 days |
| Idleb | 28.58% | 25.79 days |
| Hama | 22.66% | 32.47 days |
| Dar'a | 22.04% | 32.55 days |
| Aleppo | 20.63% | 34.12 days |
| Al-Hasakeh | 19.28% | 36.68 days |
| As-Sweida | 18.79% | 35.59 days |
| Damascus | 16.18% | 38.00 days |
| Homs | 12.60% | 43.06 days |
| Ar-Raqqa | 12.59% | 45.93 days |
| Rural Damascus | 12.02% | 44.22 days |
| Deir-ez-Zor | 11.80% | 43.64 days |

These are descriptive contrasts in the daily RNL product and depend on the 0.05-degree grid-cell-centre assignment and cosine-latitude weighting. They are not observed gauge climatologies and do not establish local agricultural or hydrological impacts.

## Interpretation limits

1. RNL daily values are an ERA5-driven disaggregation of pentadal CHIRPS v3 totals. Daily intensity, event duration, event count, and dry-spell timing are not independent daily gauge observations and have not been validated against local daily gauges.
2. CHIRPS precipitation is not treated as ground truth. No complete in-basin daily rain-gauge network is available for independent validation.
3. Thresholds (0.1, 1, and 5 mm/day) and the one-day gap bridge are analytical choices, not locally calibrated hydrological thresholds.
4. Wet seasons are analysed independently. Events and dry spells crossing the October/April boundaries are censored; this can shorten apparent runs near boundaries.
5. The governorate aggregation uses cell-centre assignment and cosine-latitude weights, not exact fractional pixel-polygon intersections. Boundary cells can therefore be assigned wholly to one governorate.
6. Grid cells are spatially dependent. Area-weighted means and cell medians are descriptive summaries, not independent-sample inference. No spatial-block uncertainty analysis is claimed here.
7. Daily RNL timing must not be mixed with the project's monthly CHIRPS v3 archive as if they were independent products or independent daily observations.

## Reproducibility and files

- Acquisition: `src/acquire_chirps_v3_rnl_daily_syria.py`.
- Event metrics: `src/analyze_chirps_v3_rnl_daily_events.py`.
- Figures: `src/plot_chirps_v3_rnl_daily_events.py`.
- Tests: `tests/test_chirps_v3_rnl_daily_acquisition.py`, `tests/test_chirps_v3_rnl_daily_events.py`.
- Local detailed outputs: `data/external/chirps_v3_daily_rnl_syria/` and `outputs/reports/chirps_v3_rnl_daily_events/`. The large daily matrix and full event catalogue are retained locally and are not intended for GitHub source control.
- Published figures: `web/chirps-v3-rnl-daily-event-trends.png`, `web/chirps-v3-rnl-governorate-event-profile.png`, `web/chirps-v3-rnl-threshold-sensitivity.png`.

## Sources

- Climate Hazards Center, CHIRPS v3: https://www.chc.ucsb.edu/data/chirps3
- Official CHC CHIRPS v3 daily RNL archive: https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/rnl/
- WFP / Source Cooperative collection: https://source.coop/wfp/chirps-rnl-daily
- STAC GeoParquet index: https://data.source.coop/wfp/chirps-rnl-daily/collection.geoparquet
- Product citation DOI: https://doi.org/10.15780/G2JQ0P
- OCHA/HDX Syria COD-AB boundaries: https://data.humdata.org/dataset/cod-ab-syr
