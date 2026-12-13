# WaPOR National Administrative Anomaly-Area Summary — QA v1.39

Date: 2026-12-13

## Delivered

- New endpoint: GET /api/wapor/national-anomaly-area?component=AETI|E|I|T.
- Returns 84 monthly summaries (2018-01 to 2024-12) per component.
- Summary is calculated from ADM3 (272 subdistrict) zonal statistics. Each ADM3 unit is compared with its same-calendar-month leave-one-year-out reference (six other years); the unit's valid support area is assigned to below-reference, above-reference, or near-reference according to the sign of its zonal-mean anomaly.
- UI panel appears when monthly WaPOR mode and anomaly map mode are active. It reports below/above-reference supported area for the selected month and plots the 84-month share series. CSV export includes areas, percentages, unit counts and mean unit coverage.
- No new source rasters or satellite observations were generated.

## Validation

- API returns exactly 84 ordered rows for each of AETI, E, I and T.
- For every month and component, below + above + near-reference area percentages sum to 100% within 0.00001 percentage points.
- Tested period endpoints 2018-01 and 2024-12.
- July 2024 examples (ADM3 valid support area = 187,392.42 km²; 272 units):
  - AETI: 181,431.92 km² (96.82%) below; 5,960.51 km² (3.18%) above.
  - E: 187,392.42 km² (100.00%) below; 0 km² above.
  - I: 35,197.06 km² (18.78%) below; 28,499.38 km² (15.21%) above; 66.01% near-reference.
  - T: 150,058.90 km² (80.08%) below; 37,333.52 km² (19.92%) above.
- Mean ADM3 spatial coverage in July 2024: 99.90%.
- Python syntax compilation passed for server.py; inline UI JavaScript passed node --check; local UI returned HTTP 200; API health returned ok.
- Server restarted successfully after patch; database remains syria_national_dev on localhost:55440.

## Essential interpretation limitation

These percentages are **area shares of administrative units classified by their ADM3 zonal-mean anomaly**, weighted by each unit's valid WaPOR support area. They are NOT the percentage of individual raster pixels (or sub-pixel land area) whose own anomaly is below/above baseline. The classification is based on the sign of each unit's spatial mean, so heterogeneous conditions within a subdistrict are not represented in this national summary. The denominator is the sum of valid ADM3 support areas, not the full legal area of Syria. This avoids claiming a pixel-level national anomaly-area statistic that has not been computed.

The baseline remains short (six comparison years for each selected year/month), and the results are descriptive rather than statistical significance tests or formal drought declarations. WaPOR monthly layers are derived monthly aggregates from dekadal data, not official FAO monthly products.

## Code and file checksums

- server.py SHA-256: c093c24ad6736775dd6781b147e485771056b46135e81ff117addff211db0618
- index.html SHA-256: 3abed8d79ee72220e327da4b4b675823627aeb41c60ffdf4afaf624b96a065ec
- API/UI backups: server.py.pre_v1_39.bak and index.html.pre_v1_39.bak

## Status

API and UI are local-only on 127.0.0.1:8008 and 127.0.0.1:8009. No changes were made to the original repository or GitHub.
