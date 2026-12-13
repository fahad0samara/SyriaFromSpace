BEGIN;
DELETE FROM platform.dataset_coverage;
UPDATE platform.time_interval SET start_at=make_timestamptz(calendar_year::int,calendar_month::int,1,0,0,0,'UTC'), end_at=make_timestamptz(calendar_year::int,calendar_month::int,1,0,0,0,'UTC') + interval '1 month' WHERE interval_type='month';
INSERT INTO platform.time_interval(interval_code,interval_type,start_at,end_at,calendar_year)
VALUES ('YEAR_2021','year','2021-01-01 00:00:00+00','2022-01-01 00:00:00+00',2021)
ON CONFLICT(interval_code) DO NOTHING;

-- ESA CCI: retain the three retrieval products as separate coverage variants.
WITH products(product) AS (VALUES ('ACTIVE'),('PASSIVE'),('COMBINED')),
grid AS (SELECT unit_set_id FROM platform.spatial_unit_set WHERE unit_set_code='SYR_GRID_025DEG_CANDIDATE'),
months AS (SELECT time_id, to_char(start_at AT TIME ZONE 'UTC','YYYY-MM-01') AS month_start FROM platform.time_interval WHERE interval_type='month'),
counts AS (
 SELECT p.product,m.time_id,m.month_start,
        count(DISTINCT f.cell) FILTER (WHERE f.soil_moisture_median_native IS NOT NULL)::int AS observed
 FROM products p CROSS JOIN months m
 LEFT JOIN staging.raw_fact_soil_moisture_monthly f ON f.product=p.product AND f.month_start=m.month_start
 GROUP BY p.product,m.time_id,m.month_start
)
INSERT INTO platform.dataset_coverage(version_id,unit_set_id,time_id,coverage_variant,coverage_status,expected_units,observed_units,missing_reason,notes)
SELECT 3,g.unit_set_id,c.time_id,'ESA_CCI:'||c.product,
       CASE WHEN c.observed=0 THEN 'not_available' WHEN c.observed<294 THEN 'partial' ELSE 'complete' END,
       294,c.observed,
       CASE WHEN c.observed=0 THEN 'No monthly source rows for this product and interval' ELSE NULL END,
       'Coverage counted against the 294-cell national analysis grid; product-specific spatial support differs. Months absent from the source remain not_available, not zero.'
FROM counts c CROSS JOIN grid g
ON CONFLICT(version_id,unit_set_id,time_id,coverage_variant) DO UPDATE
SET coverage_status=EXCLUDED.coverage_status,expected_units=EXCLUDED.expected_units,observed_units=EXCLUDED.observed_units,missing_reason=EXCLUDED.missing_reason,notes=EXCLUDED.notes;

-- CHIRPS and TerraClimate use the 108-cell long-term common-support subset.
WITH ds AS (SELECT * FROM (VALUES (4::bigint,'CHIRPS_MONTHLY'),(5::bigint,'TERRACLIMATE_ET0')) v(version_id,variant)),
months AS (SELECT time_id,to_char(start_at AT TIME ZONE 'UTC','YYYY-MM-01') month_start FROM platform.time_interval WHERE interval_type='month'),
counts AS (
 SELECT d.version_id,d.variant,m.time_id,m.month_start,
        CASE WHEN d.version_id=4 THEN (SELECT count(DISTINCT cell) FROM staging.raw_fact_precipitation_monthly f WHERE f.month_start=m.month_start AND f.precipitation_mm IS NOT NULL)
             ELSE (SELECT count(DISTINCT cell) FROM staging.raw_fact_reference_et_monthly f WHERE f.month_start=m.month_start AND f.reference_et0_mm IS NOT NULL) END::int observed
 FROM ds d CROSS JOIN months m
)
INSERT INTO platform.dataset_coverage(version_id,unit_set_id,time_id,coverage_variant,coverage_status,expected_units,observed_units,missing_reason,notes)
SELECT c.version_id,g.unit_set_id,c.time_id,c.variant,
       CASE WHEN c.observed=0 THEN 'not_available' WHEN c.observed<108 THEN 'partial' ELSE 'complete' END,
       108,c.observed,
       CASE WHEN c.observed=0 THEN 'No monthly source rows for this dataset and interval' ELSE NULL END,
       'Expected units refer to the 108-cell long-term common-support subset, not the full 294-cell grid.'
FROM counts c CROSS JOIN (SELECT unit_set_id FROM platform.spatial_unit_set WHERE unit_set_code='SYR_GRID_025DEG_CANDIDATE') g
ON CONFLICT(version_id,unit_set_id,time_id,coverage_variant) DO UPDATE
SET coverage_status=EXCLUDED.coverage_status,expected_units=EXCLUDED.expected_units,observed_units=EXCLUDED.observed_units,missing_reason=EXCLUDED.missing_reason,notes=EXCLUDED.notes;

-- WaPOR: separate coverage for T, E, I and AETI.
WITH comps(component) AS (VALUES ('L2-T-D'),('L2-E-D'),('L2-I-D'),('L2-AETI-D')),
months AS (SELECT time_id,to_char(start_at AT TIME ZONE 'UTC','YYYY-MM-01') month_start FROM platform.time_interval WHERE interval_type='month' AND start_at >= '2018-01-01' AND start_at < '2025-01-01'),
counts AS (
 SELECT c.component,m.time_id,m.month_start,count(DISTINCT f.cell) FILTER (WHERE f.value_mm_month IS NOT NULL)::int observed
 FROM comps c CROSS JOIN months m
 LEFT JOIN staging.raw_fact_wapor_components_monthly f ON f.component=c.component AND f.month_start=m.month_start
 GROUP BY c.component,m.time_id,m.month_start
)
INSERT INTO platform.dataset_coverage(version_id,unit_set_id,time_id,coverage_variant,coverage_status,expected_units,observed_units,missing_reason,notes)
SELECT 6,g.unit_set_id,c.time_id,'WAPOR:'||c.component,
       CASE WHEN c.observed=0 THEN 'not_available' WHEN c.observed<294 THEN 'partial' ELSE 'complete' END,
       294,c.observed,CASE WHEN c.observed=0 THEN 'No component observations in source interval' ELSE NULL END,
       'FAO WaPOR v3 L2 dekadal component aggregates; monthly sums use exact dekad durations.'
FROM counts c CROSS JOIN (SELECT unit_set_id FROM platform.spatial_unit_set WHERE unit_set_code='SYR_GRID_025DEG_CANDIDATE') g
ON CONFLICT(version_id,unit_set_id,time_id,coverage_variant) DO UPDATE
SET coverage_status=EXCLUDED.coverage_status,expected_units=EXCLUDED.expected_units,observed_units=EXCLUDED.observed_units,missing_reason=EXCLUDED.missing_reason,notes=EXCLUDED.notes;

-- MOD16: preserve the four QA tiers; source pixel fractions are percentages (0-100), converted to 0-1 here.
WITH tiers(tier) AS (VALUES ('primary'),('loose'),('clear'),('valid')),
months AS (SELECT time_id,to_char(start_at AT TIME ZONE 'UTC','YYYY-MM-01') month_start FROM platform.time_interval WHERE interval_type='month' AND start_at >= '2018-01-01' AND start_at < '2025-01-01'),
counts AS (
 SELECT t.tier,m.time_id,m.month_start,
        count(DISTINCT f.cell) FILTER (WHERE CASE t.tier WHEN 'primary' THEN f.et_primary_mm_observed WHEN 'loose' THEN f.et_loose_mm_observed WHEN 'clear' THEN f.et_clear_mm_observed ELSE f.et_valid_mm_observed END IS NOT NULL)::int observed,
        avg(CASE t.tier WHEN 'primary' THEN f.primary_pixel_fraction_mean WHEN 'loose' THEN f.loose_pixel_fraction_mean WHEN 'clear' THEN f.clear_pixel_fraction_mean ELSE f.valid_pixel_fraction_mean END)/100.0 AS valid_fraction
 FROM tiers t CROSS JOIN months m
 LEFT JOIN staging.raw_fact_mod16_et_monthly f ON f.month_start=m.month_start
 GROUP BY t.tier,m.time_id,m.month_start
)
INSERT INTO platform.dataset_coverage(version_id,unit_set_id,time_id,coverage_variant,coverage_status,expected_units,observed_units,valid_area_fraction,missing_reason,notes)
SELECT 7,g.unit_set_id,c.time_id,'MOD16:'||c.tier,
       CASE WHEN c.observed=0 THEN 'not_available' WHEN c.observed<294 THEN 'partial' ELSE 'complete' END,
       294,c.observed,c.valid_fraction,
       CASE WHEN c.observed=0 THEN 'No valid observations in this QA tier and interval' ELSE NULL END,
       'Observed MOD16 pixel fractions are stored as percent in staging and divided by 100 for valid_area_fraction. Monthly ET prorates 8-day totals by overlap days.'
FROM counts c CROSS JOIN (SELECT unit_set_id FROM platform.spatial_unit_set WHERE unit_set_code='SYR_GRID_025DEG_CANDIDATE') g
ON CONFLICT(version_id,unit_set_id,time_id,coverage_variant) DO UPDATE
SET coverage_status=EXCLUDED.coverage_status,expected_units=EXCLUDED.expected_units,observed_units=EXCLUDED.observed_units,valid_area_fraction=EXCLUDED.valid_area_fraction,missing_reason=EXCLUDED.missing_reason,notes=EXCLUDED.notes;

-- WorldCover is a single-year snapshot, not a monthly time series.
INSERT INTO platform.dataset_coverage(version_id,unit_set_id,time_id,coverage_variant,coverage_status,expected_units,observed_units,notes)
SELECT 8,g.unit_set_id,t.time_id,'WORLDCOVER:2021_CLASS_FRACTIONS',
       CASE WHEN (SELECT count(DISTINCT cell) FROM staging.raw_fact_landcover_2021 WHERE valid_10m_pixels>0)=108 THEN 'complete' ELSE 'partial' END,
       108,(SELECT count(DISTINCT cell)::int FROM staging.raw_fact_landcover_2021 WHERE valid_10m_pixels>0),
       'Annual 2021 land-cover fractions on the 108-cell common-support subset; class fractions are retained as supplied.'
FROM platform.spatial_unit_set g CROSS JOIN platform.time_interval t
WHERE g.unit_set_code='SYR_GRID_025DEG_CANDIDATE' AND t.interval_code='YEAR_2021'
ON CONFLICT(version_id,unit_set_id,time_id,coverage_variant) DO UPDATE
SET coverage_status=EXCLUDED.coverage_status,expected_units=EXCLUDED.expected_units,observed_units=EXCLUDED.observed_units,notes=EXCLUDED.notes;

COMMIT;
