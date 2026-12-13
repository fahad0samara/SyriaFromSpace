# WaPOR Administrative Monthly Anomaly Maps — QA v1.38

Date: 2026-12-13

## Delivered

- New API: GET /api/wapor/admin-anomaly?level=ADM1|ADM2|ADM3&component=AETI|E|I|T&month=YYYY-MM.
- Leave-one-year-out same-calendar-month baseline: selected year excluded; six other yearly observations used (2018–2024).
- Returned properties: current monthly value, baseline mean and sample SD, absolute anomaly (mm/month), standardized anomaly (z-score), relative anomaly where defined, baseline sample count, and spatial coverage.
- Map metric selector switches between actual monthly depth and anomaly. For AETI/E/T, anomaly map uses z-score with a diverging red-neutral-blue scale. For I, zero-inflated interception, the map uses absolute anomaly in mm/month and symmetric empirical quantile breaks; z-score is intentionally suppressed.
- Timeline slider spans all 84 monthly scenes (2018-01 to 2024-12); Play/Stop animates the map and synchronizes the selected month. Stop and manual scrubbing keep the slider and date selector synchronized.
- CSV export produces one row per administrative unit with current value, reference mean/SD, absolute anomaly, z-score, percentage anomaly, spatial coverage and baseline count.

## Acceptance tests

- Python API module compiled; inline application JavaScript passed node --check.
- 12 anomaly API combinations tested: ADM1/ADM2/ADM3 × AETI/E/I/T; all returned 14/62/272 polygons, full valid coverage, six-year leave-one-out reference counts, and internally consistent anomaly values.
- Irrigation I test confirmed absolute anomaly in mm/month and no z-score output, avoiding extreme standardized values caused by zero/near-zero reference variance.
- Monthly choropleth API retained compatibility at all three administrative levels.
- Browser test: deep-link month 2024-07 synchronized timeline index 78/83; scrub to 2018-01; Play advanced to next month; Stop reset the button and kept month/index aligned.
- Browser test: anomaly selector displayed 14 ADM1 AETI features; Hama popup showed July 2024 current value 10.72 mm/month, six-year reference 15.61 mm/month, anomaly -4.89 mm/month, Z-score -1.97, relative anomaly -31.3%, and spatial coverage 100.00%.
- CSV export test: filename Syria_WaPOR_AETI_ADM1_anomaly_2024-07.csv; 14 data rows plus header; MIME text/csv.
- No browser JavaScript exceptions observed.

## Interpretation and limitations

The baseline is a short seven-year archive; leave-one-year-out leaves only six observations for each calendar month. Z-scores are descriptive standardized deviations, not statistical significance tests, drought declarations, probabilities, or forecasts. For the interception component I, the distribution contains many zeros and some administrative units have zero/very small baseline variance; therefore only absolute anomalies are mapped, not z-scores. Percentage anomalies are omitted where the reference mean is effectively zero.

Administrative statistics inherit the existing fractional-area-weighted method on the native WaPOR grid. The anomaly endpoint is derived from the registered monthly zonal statistics; no new satellite source scenes or raw observations were created.

## Screenshot and checksums

- server.py: 52,600 bytes; SHA-256 ef0ea7064ba2da71d2e3216d9271697e040fa0382bccd9218c64d2bbd017e7de
- index.html: 96,553 bytes; SHA-256 5bcc417335778b33b8e4a10e744c790f9af85dc1e21ae2cf226111a36f9e437d
- wapor_admin_anomaly_ADM1_AETI_2024_07_v1_38.png: 719,011 bytes; SHA-256 3474a48d8204413aaff0ad5d3a06508aa81f15bbba4156206c1727d59d50429f
