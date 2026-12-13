BEGIN;
INSERT INTO platform.processing_run(run_code,pipeline_name,pipeline_version,code_repository,code_commit,parameters,environment_json,started_at,completed_at,status,operator_label,log_uri)
VALUES ('SFS_NATIONAL_FACT_MIGRATION_20261211_V1','national_fact_migration','1.0','local-project','unversioned',jsonb_build_object('scope','CCI/CHIRPS/TerraClimate/WaPOR/MOD16','source_rows',295719,'landcover_rows_deferred',108,'strategy','typed indicators; null MOD16 values retained as missing observations'),jsonb_build_object('postgresql','17.9','postgis','3.7.0','host_timezone','Asia/Beirut','month_join_timezone','UTC'),now(),NULL,'running','ChatGPT-assisted local migration','architecture_v1_0/migration_observations_v1.sql')
ON CONFLICT(run_code) DO NOTHING;

WITH run AS (SELECT run_id FROM platform.processing_run WHERE run_code='SFS_NATIONAL_FACT_MIGRATION_20261211_V1'),
src AS (
 SELECT f.*, CASE f.product WHEN 'ACTIVE' THEN 2 WHEN 'PASSIVE' THEN 4 WHEN 'COMBINED' THEN 6 END median_iv,
        CASE f.product WHEN 'ACTIVE' THEN 3 WHEN 'PASSIVE' THEN 5 WHEN 'COMBINED' THEN 7 END anomaly_iv
 FROM staging.raw_fact_soil_moisture_monthly f
),
mapped AS (
 SELECT s.*,su.spatial_unit_id,ti.time_id
 FROM src s
 JOIN platform.spatial_unit su ON su.properties->>'candidate_unit_key'='GRID|025DEG|'||s.cell
 JOIN platform.spatial_unit_set ss ON ss.unit_set_id=su.unit_set_id AND ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
 JOIN platform.time_interval ti ON ti.interval_type='month' AND (ti.start_at AT TIME ZONE 'UTC')::date=s.month_start::date
)
INSERT INTO platform.observation(indicator_version_id,version_id,spatial_unit_id,time_id,run_id,value_numeric,qa_status,qa_flags,missing_reason,created_at)
SELECT v.iv,3,m.spatial_unit_id,m.time_id,r.run_id,v.val,'pass',
       jsonb_build_object('source_table','staging.raw_fact_soil_moisture_monthly','source_row_id',m.source_row_id,'product',m.product,'native_unit',m.native_unit,'n_samples',m.n_samples,'usable_n3',m.usable_n3,'legacy_admin_label_not_used',true),
       NULL,now()
FROM mapped m CROSS JOIN run r
CROSS JOIN LATERAL (VALUES (m.median_iv,m.soil_moisture_median_native),(m.anomaly_iv,m.soil_moisture_standardized_anomaly)) v(iv,val)
WHERE v.val IS NOT NULL
ON CONFLICT(indicator_version_id,version_id,spatial_unit_id,time_id,run_id) DO NOTHING;

WITH run AS (SELECT run_id FROM platform.processing_run WHERE run_code='SFS_NATIONAL_FACT_MIGRATION_20261211_V1'),
src AS (SELECT f.*,su.spatial_unit_id,ti.time_id FROM staging.raw_fact_precipitation_monthly f
 JOIN platform.spatial_unit su ON su.properties->>'candidate_unit_key'='GRID|025DEG|'||f.cell
 JOIN platform.spatial_unit_set ss ON ss.unit_set_id=su.unit_set_id AND ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
 JOIN platform.time_interval ti ON ti.interval_type='month' AND (ti.start_at AT TIME ZONE 'UTC')::date=f.month_start::date)
INSERT INTO platform.observation(indicator_version_id,version_id,spatial_unit_id,time_id,run_id,value_numeric,qa_status,qa_flags,created_at)
SELECT 8,4,s.spatial_unit_id,s.time_id,r.run_id,s.precipitation_mm,'pass',
 jsonb_build_object('source_table','staging.raw_fact_precipitation_monthly','source_row_id',s.source_row_id,'n_valid_native_pixels',s.n_valid_native_pixels),now()
FROM src s CROSS JOIN run r
ON CONFLICT(indicator_version_id,version_id,spatial_unit_id,time_id,run_id) DO NOTHING;

WITH run AS (SELECT run_id FROM platform.processing_run WHERE run_code='SFS_NATIONAL_FACT_MIGRATION_20261211_V1'),
src AS (SELECT f.*,su.spatial_unit_id,ti.time_id FROM staging.raw_fact_reference_et_monthly f
 JOIN platform.spatial_unit su ON su.properties->>'candidate_unit_key'='GRID|025DEG|'||f.cell
 JOIN platform.spatial_unit_set ss ON ss.unit_set_id=su.unit_set_id AND ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
 JOIN platform.time_interval ti ON ti.interval_type='month' AND (ti.start_at AT TIME ZONE 'UTC')::date=f.month_start::date)
INSERT INTO platform.observation(indicator_version_id,version_id,spatial_unit_id,time_id,run_id,value_numeric,qa_status,qa_flags,created_at)
SELECT 9,5,s.spatial_unit_id,s.time_id,r.run_id,s.reference_et0_mm,'pass',
 jsonb_build_object('source_table','staging.raw_fact_reference_et_monthly','source_row_id',s.source_row_id,'n_native_pixels',s.n_native_pixels,'netcdf_scale_factor',s.netcdf_scale_factor),now()
FROM src s CROSS JOIN run r
ON CONFLICT(indicator_version_id,version_id,spatial_unit_id,time_id,run_id) DO NOTHING;

WITH run AS (SELECT run_id FROM platform.processing_run WHERE run_code='SFS_NATIONAL_FACT_MIGRATION_20261211_V1'),
src AS (SELECT f.*,su.spatial_unit_id,ti.time_id,
 CASE f.component WHEN 'L2-T-D' THEN 10 WHEN 'L2-E-D' THEN 11 WHEN 'L2-I-D' THEN 12 WHEN 'L2-AETI-D' THEN 13 END iv
 FROM staging.raw_fact_wapor_components_monthly f
 JOIN platform.spatial_unit su ON su.properties->>'candidate_unit_key'='GRID|025DEG|'||f.cell
 JOIN platform.spatial_unit_set ss ON ss.unit_set_id=su.unit_set_id AND ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
 JOIN platform.time_interval ti ON ti.interval_type='month' AND (ti.start_at AT TIME ZONE 'UTC')::date=f.month_start::date)
INSERT INTO platform.observation(indicator_version_id,version_id,spatial_unit_id,time_id,run_id,value_numeric,qa_status,qa_flags,created_at)
SELECT s.iv,6,s.spatial_unit_id,s.time_id,r.run_id,s.value_mm_month,'pass',
 jsonb_build_object('source_table','staging.raw_fact_wapor_components_monthly','source_row_id',s.source_row_id,'component',s.component,'valid_dekads',s.valid_dekads,'min_valid_cells',s.min_valid_cells,'mean_valid_cells',s.mean_valid_cells),now()
FROM src s CROSS JOIN run r WHERE s.iv IS NOT NULL
ON CONFLICT(indicator_version_id,version_id,spatial_unit_id,time_id,run_id) DO NOTHING;

WITH run AS (SELECT run_id FROM platform.processing_run WHERE run_code='SFS_NATIONAL_FACT_MIGRATION_20261211_V1'),
src AS (SELECT f.*,su.spatial_unit_id,ti.time_id FROM staging.raw_fact_mod16_et_monthly f
 JOIN platform.spatial_unit su ON su.properties->>'candidate_unit_key'='GRID|025DEG|'||f.cell
 JOIN platform.spatial_unit_set ss ON ss.unit_set_id=su.unit_set_id AND ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
 JOIN platform.time_interval ti ON ti.interval_type='month' AND (ti.start_at AT TIME ZONE 'UTC')::date=f.month_start::date)
INSERT INTO platform.observation(indicator_version_id,version_id,spatial_unit_id,time_id,run_id,value_numeric,qa_status,qa_flags,valid_area_fraction,valid_observation_days,expected_days,missing_reason,created_at)
SELECT v.iv,7,s.spatial_unit_id,s.time_id,r.run_id,v.val,
 CASE WHEN v.val IS NULL THEN 'missing' WHEN (v.frac_pct/100.0)<0.2 THEN 'warning' ELSE 'pass' END,
 jsonb_build_object('source_table','staging.raw_fact_mod16_et_monthly','source_row_id',s.source_row_id,'qa_tier',v.tier,'pixel_fraction_source_percent',v.frac_pct,'monthly_8day_overlap_allocation',true),
 CASE WHEN v.frac_pct IS NULL THEN NULL ELSE LEAST(1.0,GREATEST(0.0,v.frac_pct/100.0)) END,
 v.days,s.month_days,
 CASE WHEN v.val IS NULL THEN 'No valid ET observation under this QA tier for this cell-month' ELSE NULL END,now()
FROM src s CROSS JOIN run r
CROSS JOIN LATERAL (VALUES
 (14,'primary',s.et_primary_mm_observed,s.primary_pixel_fraction_mean,s.primary_coverage_days),
 (15,'loose',s.et_loose_mm_observed,s.loose_pixel_fraction_mean,s.loose_coverage_days),
 (16,'clear',s.et_clear_mm_observed,s.clear_pixel_fraction_mean,s.clear_coverage_days),
 (17,'valid',s.et_valid_mm_observed,s.valid_pixel_fraction_mean,s.valid_coverage_days)
) v(iv,tier,val,frac_pct,days)
ON CONFLICT(indicator_version_id,version_id,spatial_unit_id,time_id,run_id) DO NOTHING;

UPDATE platform.processing_run SET completed_at=now(),status='succeeded',
 parameters=parameters||jsonb_build_object('observations_inserted',(SELECT count(*) FROM platform.observation WHERE run_id=platform.processing_run.run_id),'landcover_deferred_reason','six class fractions need distinct indicator versions or a category dimension')
WHERE run_code='SFS_NATIONAL_FACT_MIGRATION_20261211_V1';
COMMIT;

