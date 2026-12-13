# WaPOR Administrative Choropleth — QA v1.36

Date: 2026-12-13

## Verification

- API module compiles and inline JavaScript passes node --check.
- 12 endpoint combinations tested (ADM1/ADM2/ADM3 × AETI/E/I/T); expected 14/62/272 polygons and valid values returned.
- Fixed reference thresholds are identical between 2024-07 and 2024-08 for all 12 component/level combinations.
- Fixed mode uses p20/p40/p60/p80 of all 84 months for the selected component and administrative level; current-month quantile mode remains selectable.
- UI default is fixed temporal mode. Browser switched to current-month mode and back, then changed month; ADM1 AETI fixed bounds stayed at 1.00–100.29 mm/month.
- No captured JavaScript exceptions. Popup test verified Homs: AETI 2024-07 = 4.25 mm/month; coverage 99.99%.

## Comparability

Fixed colours are comparable across months only within the same component and administrative level. They are not directly comparable between ADM1, ADM2, ADM3 or across different WaPOR components. Current-month quantile colours are relative ranks for the selected month.

## Reference

ADM1 AETI thresholds: p20=7.11899, p40=13.10132, p60=19.80588, p80=35.18460 mm/month; n=1,176 (14 units × 84 months). Full 12-combination reference JSON: wapor_admin_choro_temporal_reference_v1_36.json.

## File hashes

- server.py: 47,397 bytes; SHA-256 e512a382cc7956377a10d4b86c4df5039f621767afce8008ee92ea58c92971db
- index.html: 87,245 bytes; SHA-256 f4c93f650de0a2f675966ca431799aeb773618f023164b5305e9bffe5dc150cc
- wapor_admin_choropleth_ADM1_AETI_2024_07_v1_36.png: 725,604 bytes; SHA-256 87c939128f889c486993a9d0e9a7319909b9a202eeb4e811d07a9ceea8550b63
- wapor_admin_choro_temporal_reference_v1_36.json: 4,283 bytes; SHA-256 c9fcbbd83b02ba7ff7d26e13061e63954449a108431add7e4bc33f31d8917f89

## v1.37 — Administrative monthly anomaly map

Added leave-one-year-out same-calendar-month anomalies. For a selected month/year, each unit is compared against the other six observations for that calendar month across 2018–2024. The endpoint returns the current depth, baseline mean and sample standard deviation, absolute anomaly, z-score and percentage anomaly where defined. The map uses a diverging scale: red = below reference, neutral = near reference, blue = above reference. The baseline excludes the current year to avoid self-inclusion. Seven years is a short climatological reference; z-scores are descriptive standardized deviations, not statistical significance or forecast probabilities. I (interception) is zero-inflated and should be interpreted especially cautiously.

## v1.38 — Anomaly layer and timeline

The monthly administrative map now supports leave-one-year-out same-calendar-month anomalies, an 84-month timeline with Play/Stop, and CSV export. See WAPOR_ADMIN_ANOMALY_QA_v1_38.md for acceptance tests and statistical limitations.
