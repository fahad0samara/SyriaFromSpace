BEGIN;
INSERT INTO platform.indicator(indicator_code,indicator_name,theme_code,description)
VALUES
('WORLDCOVER_CROPLAND_FRACTION','WorldCover cropland fraction','land','Fraction of valid 10 m pixels classified as cropland.'),
('WORLDCOVER_BARE_SPARSE_FRACTION','WorldCover bare/sparse fraction','land','Fraction of valid 10 m pixels classified as bare or sparse vegetation.'),
('WORLDCOVER_TREE_COVER_FRACTION','WorldCover tree-cover fraction','land','Fraction of valid 10 m pixels classified as tree cover.'),
('WORLDCOVER_SHRUBLAND_FRACTION','WorldCover shrubland fraction','land','Fraction of valid 10 m pixels classified as shrubland.'),
('WORLDCOVER_GRASSLAND_FRACTION','WorldCover grassland fraction','land','Fraction of valid 10 m pixels classified as grassland.'),
('WORLDCOVER_BUILTUP_FRACTION','WorldCover built-up fraction','land','Fraction of valid 10 m pixels classified as built-up.')
ON CONFLICT(indicator_code) DO NOTHING;

INSERT INTO platform.indicator_version(indicator_id,definition_version,unit_code,value_type,temporal_statistic,spatial_statistic,formula_text,valid_min,valid_max,qa_method,uncertainty_notes)
SELECT i.indicator_id,'1.0','fraction_0_1','continuous','annual_snapshot_fraction','fraction_of_valid_10m_pixels',
       'class_pixel_count / valid_10m_pixels',0,1,
       'WorldCover 2021 class fractions from valid 10 m pixels',
       'Class composition of valid pixels; not a land-cover classification accuracy estimate.'
FROM platform.indicator i
WHERE i.indicator_code IN ('WORLDCOVER_CROPLAND_FRACTION','WORLDCOVER_BARE_SPARSE_FRACTION','WORLDCOVER_TREE_COVER_FRACTION','WORLDCOVER_SHRUBLAND_FRACTION','WORLDCOVER_GRASSLAND_FRACTION','WORLDCOVER_BUILTUP_FRACTION')
ON CONFLICT(indicator_id,definition_version) DO NOTHING;

INSERT INTO platform.indicator_dataset_support(indicator_id,dataset_id,support_role,notes)
SELECT i.indicator_id,d.dataset_id,'primary','WorldCover 2021 class-specific pixel fraction; separate typed indicator to preserve class identity.'
FROM platform.indicator i CROSS JOIN platform.dataset d
WHERE i.indicator_code LIKE 'WORLDCOVER\_%\_FRACTION' ESCAPE '\' AND d.dataset_code='ESA_WORLDCOVER_2021'
ON CONFLICT DO NOTHING;

INSERT INTO platform.processing_run(run_code,pipeline_name,pipeline_version,code_repository,code_commit,parameters,environment_json,started_at,completed_at,status,operator_label,log_uri)
VALUES ('SFS_NATIONAL_WORLDCOVER_MIGRATION_20261211_V1','national_worldcover_migration','1.0','local-project','unversioned',
jsonb_build_object('source_rows',108,'class_fraction_indicators',6,'derived_indicators',2),
jsonb_build_object('postgresql','17.9','postgis','3.7.0'),now(),NULL,'running','ChatGPT-assisted local migration','architecture_v1_0/migration_worldcover_v1.sql')
ON CONFLICT(run_code) DO NOTHING;

WITH run AS (SELECT run_id FROM platform.processing_run WHERE run_code='SFS_NATIONAL_WORLDCOVER_MIGRATION_20261211_V1'),
src AS (
 SELECT f.*,su.spatial_unit_id,ti.time_id
 FROM staging.raw_fact_landcover_2021 f
 JOIN platform.spatial_unit su ON su.properties->>'candidate_unit_key'='GRID|025DEG|'||f.cell
 JOIN platform.spatial_unit_set ss ON ss.unit_set_id=su.unit_set_id AND ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
 JOIN platform.time_interval ti ON ti.interval_code='YEAR_2021'
),
vals AS (
 SELECT s.*,v.indicator_code,v.val
 FROM src s
 CROSS JOIN LATERAL (VALUES
 ('WORLDCOVER_CROPLAND_FRACTION',s.cropland_fraction),
 ('WORLDCOVER_BARE_SPARSE_FRACTION',s.bare_sparse_fraction),
 ('WORLDCOVER_TREE_COVER_FRACTION',s.tree_cover_fraction),
 ('WORLDCOVER_SHRUBLAND_FRACTION',s.shrubland_fraction),
 ('WORLDCOVER_GRASSLAND_FRACTION',s.grassland_fraction),
 ('WORLDCOVER_BUILTUP_FRACTION',s.builtup_fraction)
 ) v(indicator_code,val)
)
INSERT INTO platform.observation(indicator_version_id,version_id,spatial_unit_id,time_id,run_id,value_numeric,qa_status,qa_flags,created_at)
SELECT iv.indicator_version_id,8,v.spatial_unit_id,v.time_id,r.run_id,v.val,'pass',
 jsonb_build_object('source_table','staging.raw_fact_landcover_2021','source_row_id',v.source_row_id,'valid_10m_pixels',v.valid_10m_pixels,'class_fraction_indicator',v.indicator_code),now()
FROM vals v JOIN platform.indicator i ON i.indicator_code=v.indicator_code
JOIN platform.indicator_version iv ON iv.indicator_id=i.indicator_id AND iv.definition_version='1.0'
CROSS JOIN run r
ON CONFLICT(indicator_version_id,version_id,spatial_unit_id,time_id,run_id) DO NOTHING;

WITH run AS (SELECT run_id FROM platform.processing_run WHERE run_code='SFS_NATIONAL_WORLDCOVER_MIGRATION_20261211_V1'),
src AS (
 SELECT f.*,su.spatial_unit_id,ti.time_id
 FROM staging.raw_fact_landcover_2021 f
 JOIN platform.spatial_unit su ON su.properties->>'candidate_unit_key'='GRID|025DEG|'||f.cell
 JOIN platform.spatial_unit_set ss ON ss.unit_set_id=su.unit_set_id AND ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
 JOIN platform.time_interval ti ON ti.interval_code='YEAR_2021'
)
INSERT INTO platform.observation(indicator_version_id,version_id,spatial_unit_id,time_id,run_id,value_numeric,qa_status,qa_flags,created_at)
SELECT iv.indicator_version_id,8,s.spatial_unit_id,s.time_id,r.run_id,v.val,'pass',
 jsonb_build_object('source_table','staging.raw_fact_landcover_2021','source_row_id',s.source_row_id,'valid_10m_pixels',s.valid_10m_pixels,'derived_indicator',i.indicator_code),now()
FROM src s CROSS JOIN run r
CROSS JOIN LATERAL (VALUES ('WORLDCOVER_CROPLAND_PLUS_BARE',s.cropland_plus_bare_fraction),('WORLDCOVER_CROPLAND_MINUS_BARE',s.cropland_minus_bare_fraction)) v(code,val)
JOIN platform.indicator i ON i.indicator_code=v.code
JOIN platform.indicator_version iv ON iv.indicator_id=i.indicator_id AND iv.definition_version='1.0'
ON CONFLICT(indicator_version_id,version_id,spatial_unit_id,time_id,run_id) DO NOTHING;

UPDATE platform.processing_run SET completed_at=now(),status='succeeded',
 parameters=parameters||jsonb_build_object('observations_inserted',(SELECT count(*) FROM platform.observation WHERE run_id=platform.processing_run.run_id))
WHERE run_code='SFS_NATIONAL_WORLDCOVER_MIGRATION_20261211_V1';
COMMIT;
