# Governorate climate-vegetation anomalies

## Method
Monthly MODIS NDVI and CHIRPS precipitation observations are screened using MODIS valid-pixel share >=90% and CHIRPS valid-cell share >=99%. For each governorate and calendar month separately, the reference climatology is the arithmetic mean across all quality-screened years available in October-April 2001-2025. Monthly anomalies are observed minus that calendar-month mean. Monthly standardized anomalies divide the anomaly by the sample standard deviation for the same governorate and calendar month.

Winter-season values are arithmetic means of monthly anomalies across paired valid months. A season is eligible only when at least 6 of 7 October-April months pass the paired quality screen. The seasonal-mean anomaly is then centered by subtracting the mean seasonal anomaly across qualifying winters for that governorate, and divided by the sample standard deviation across those same qualifying winters. Precipitation anomalies are expressed as mm/month and are not seasonal totals.

## Divergence labels
A label of greener-than-usual/drier-than-usual requires the standardized seasonal-mean NDVI anomaly >= +1 and precipitation anomaly <= -1; the reverse requires <= -1 and >= +1. These are screening thresholds, not significance tests. Other seasons are labelled as co-directional, near-usual, or mixed/moderate.

## Outputs
- `governorate_monthly_anomalies.csv`: monthly anomalies and calendar-month reference climatology for each paired-valid observation.
- `governorate_winter_anomalies.csv`: 336 governorate-season records with valid-month counts and seasonal anomalies.
- `governorate_anomaly_summary.csv`: governorate-level summary of qualifying seasons and extreme divergence counts.
- `governorate_winter_anomaly_heatmap.png`: standardized NDVI seasonal anomalies by governorate and winter.
- `latest_winter_ndvi_anomaly.png` and `latest_winter_precipitation_anomaly.png`: COD-AB maps for the latest eligible winter.

## Limitations
The monthly climatology uses the full study period, not an independent fixed climate-normal period; trends within the period therefore influence the reference mean and standard deviation. Seasonal z-scores are centered within each governorate using qualifying winters and are descriptive; they may be sensitive to skewed precipitation distributions, changing variance, and the chosen reference period. They are not formal test statistics. Satellite NDVI is a vegetation proxy, and CHIRPS is gridded precipitation rather than gauge observations. The analysis does not establish that rainfall caused vegetation anomalies.
