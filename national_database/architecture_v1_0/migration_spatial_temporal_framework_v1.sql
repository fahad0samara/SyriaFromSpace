BEGIN;
ALTER TABLE platform.spatial_unit_set DROP CONSTRAINT IF EXISTS spatial_unit_set_unit_type_check;
ALTER TABLE platform.spatial_unit_set ADD CONSTRAINT spatial_unit_set_unit_type_check CHECK (unit_type = ANY (ARRAY['country','admin0','admin1','admin2','admin3','basin','subbasin','grid','urban_area','locality','custom']));
ALTER TABLE platform.spatial_relationship ADD COLUMN IF NOT EXISTS metadata jsonb NOT NULL DEFAULT '{}'::jsonb;
INSERT INTO platform.spatial_unit_set
(unit_set_code,version_label,unit_type,source_version_id,source_description,crs,validation_status,metadata)
VALUES
('SYR_ADMIN0_CODAB_CANDIDATE','resource-b6cac0a7','admin0',9,'COD-AB candidate national outline; separate ADM0 set','EPSG:4326','review_required','{"source_table":"staging.spatial_unit_candidate_v1","admin_level":"ADM0","status":"candidate_not_officially_endorsed"}'),
('SYR_ADMIN1_CODAB_CANDIDATE','resource-b6cac0a7','admin1',9,'COD-AB candidate ADM1 boundaries','EPSG:4326','review_required','{"source_table":"staging.spatial_unit_candidate_v1","admin_level":"ADM1","status":"candidate_not_officially_endorsed"}'),
('SYR_ADMIN2_CODAB_CANDIDATE','resource-b6cac0a7','admin2',9,'COD-AB candidate ADM2 boundaries','EPSG:4326','review_required','{"source_table":"staging.spatial_unit_candidate_v1","admin_level":"ADM2","status":"candidate_not_officially_endorsed"}'),
('SYR_ADMIN3_CODAB_CANDIDATE','resource-b6cac0a7','admin3',9,'COD-AB candidate ADM3 boundaries','EPSG:4326','review_required','{"source_table":"staging.spatial_unit_candidate_v1","admin_level":"ADM3","status":"candidate_not_officially_endorsed"}'),
('SYR_GRID_025DEG_CANDIDATE','v1','grid',NULL,'Derived 0.25-degree scientific grid-cell polygons','EPSG:4326','review_required','{"source_table":"staging.spatial_unit_candidate_v1","grid_resolution_degrees":0.25,"status":"derived_candidate"}'),
('SYR_ADMIN_REFERENCE_POINTS_CANDIDATE','v02','custom',9,'Administrative reference points; not urban boundaries or locality polygons','EPSG:4326','review_required','{"source_table":"staging.spatial_unit_candidate_v1","status":"reference_points_only"}')
ON CONFLICT (unit_set_code,version_label) DO NOTHING;

INSERT INTO platform.spatial_unit(unit_set_id,unit_code,unit_name,geom,area_km2,properties)
SELECT ss.unit_set_id,c.unit_code,c.unit_name,c.geom,ST_Area(c.geom::geography)/1000000.0,
       jsonb_build_object('candidate_unit_key',c.unit_key,'source_version',c.source_version,'source_validation_status',c.validation_status,'candidate_metadata',c.source_metadata)
FROM staging.spatial_unit_candidate_v1 c JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_ADMIN0_CODAB_CANDIDATE'
WHERE c.unit_set_code='SYR_ADMIN_BOUNDARIES_CODAB_CANDIDATE' AND c.unit_key LIKE 'ADMIN|ADM0|%'
ON CONFLICT(unit_set_id,unit_code) DO NOTHING;

INSERT INTO platform.spatial_unit(unit_set_id,unit_code,unit_name,parent_spatial_unit_id,geom,area_km2,properties)
SELECT ss.unit_set_id,c.unit_code,c.unit_name,p.spatial_unit_id,c.geom,ST_Area(c.geom::geography)/1000000.0,
       jsonb_build_object('candidate_unit_key',c.unit_key,'parent_candidate_key',c.parent_unit_key,'source_version',c.source_version,'source_validation_status',c.validation_status,'candidate_metadata',c.source_metadata)
FROM staging.spatial_unit_candidate_v1 c JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_ADMIN1_CODAB_CANDIDATE'
LEFT JOIN platform.spatial_unit p ON p.properties->>'candidate_unit_key'=c.parent_unit_key
WHERE c.unit_set_code='SYR_ADMIN_BOUNDARIES_CODAB_CANDIDATE' AND c.unit_key LIKE 'ADMIN|ADM1|%'
ON CONFLICT(unit_set_id,unit_code) DO NOTHING;

INSERT INTO platform.spatial_unit(unit_set_id,unit_code,unit_name,parent_spatial_unit_id,geom,area_km2,properties)
SELECT ss.unit_set_id,c.unit_code,c.unit_name,p.spatial_unit_id,c.geom,ST_Area(c.geom::geography)/1000000.0,
       jsonb_build_object('candidate_unit_key',c.unit_key,'parent_candidate_key',c.parent_unit_key,'source_version',c.source_version,'source_validation_status',c.validation_status,'candidate_metadata',c.source_metadata)
FROM staging.spatial_unit_candidate_v1 c JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_ADMIN2_CODAB_CANDIDATE'
LEFT JOIN platform.spatial_unit p ON p.properties->>'candidate_unit_key'=c.parent_unit_key
WHERE c.unit_set_code='SYR_ADMIN_BOUNDARIES_CODAB_CANDIDATE' AND c.unit_key LIKE 'ADMIN|ADM2|%'
ON CONFLICT(unit_set_id,unit_code) DO NOTHING;

INSERT INTO platform.spatial_unit(unit_set_id,unit_code,unit_name,parent_spatial_unit_id,geom,area_km2,properties)
SELECT ss.unit_set_id,c.unit_code,c.unit_name,p.spatial_unit_id,c.geom,ST_Area(c.geom::geography)/1000000.0,
       jsonb_build_object('candidate_unit_key',c.unit_key,'parent_candidate_key',c.parent_unit_key,'source_version',c.source_version,'source_validation_status',c.validation_status,'candidate_metadata',c.source_metadata)
FROM staging.spatial_unit_candidate_v1 c JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_ADMIN3_CODAB_CANDIDATE'
LEFT JOIN platform.spatial_unit p ON p.properties->>'candidate_unit_key'=c.parent_unit_key
WHERE c.unit_set_code='SYR_ADMIN_BOUNDARIES_CODAB_CANDIDATE' AND c.unit_key LIKE 'ADMIN|ADM3|%'
ON CONFLICT(unit_set_id,unit_code) DO NOTHING;

INSERT INTO platform.spatial_unit(unit_set_id,unit_code,unit_name,geom,area_km2,properties)
SELECT ss.unit_set_id,c.unit_code,c.unit_name,c.geom,ST_Area(c.geom::geography)/1000000.0,
       jsonb_build_object('candidate_unit_key',c.unit_key,'source_version',c.source_version,'source_validation_status',c.validation_status,'candidate_metadata',c.source_metadata)
FROM staging.spatial_unit_candidate_v1 c JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
WHERE c.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
ON CONFLICT(unit_set_id,unit_code) DO NOTHING;

INSERT INTO platform.spatial_unit(unit_set_id,unit_code,unit_name,geom,properties)
SELECT ss.unit_set_id,'REFPOINT_'||lpad(row_number() OVER (ORDER BY c.unit_code)::text,4,'0'),c.unit_name,c.geom,
       jsonb_build_object('candidate_unit_key',c.unit_key,'source_version',c.source_version,'source_validation_status',c.validation_status,'candidate_metadata',c.source_metadata,'geometry_role','administrative_reference_point_not_urban_extent')
FROM staging.spatial_unit_candidate_v1 c JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_ADMIN_REFERENCE_POINTS_CANDIDATE'
WHERE c.unit_set_code='SYR_ADMIN_REFERENCE_POINTS_CANDIDATE'
ON CONFLICT(unit_set_id,unit_code) DO NOTHING;

INSERT INTO platform.time_interval(interval_code,interval_type,start_at,end_at,calendar_year,calendar_month)
SELECT 'MONTH_'||to_char(d,'YYYY_MM'),'month',d::timestamptz,(d+interval '1 month')::timestamptz,
       extract(year from d)::smallint,extract(month from d)::smallint
FROM generate_series(date '2001-01-01',date '2024-12-01',interval '1 month') d
ON CONFLICT(interval_code) DO NOTHING;

INSERT INTO platform.spatial_relationship
(from_spatial_unit_id,to_spatial_unit_id,relationship_type,fraction_of_from,fraction_of_to,intersection_area_km2,method_label,metadata)
SELECT g.spatial_unit_id,a.spatial_unit_id,'intersects',b.fraction_source,
       CASE WHEN a.area_km2>0 THEN LEAST(1.0,b.intersection_area_source_km2/a.area_km2) ELSE NULL END,
       b.intersection_area_source_km2,'source_bridge_fraction_with_recomputed_admin_area',
       jsonb_build_object('source_table','staging.grid_admin_relationship_candidate_v1','admin_level',b.admin_level,'validation_status',b.validation_status,'fraction_difference',b.fraction_difference)
FROM staging.grid_admin_relationship_candidate_v1 b
JOIN platform.spatial_unit g ON g.properties->>'candidate_unit_key'='GRID|025DEG|'||b.cell
JOIN platform.spatial_unit a ON a.unit_code=b.admin_code
JOIN platform.spatial_unit_set ass ON ass.unit_set_id=a.unit_set_id
WHERE ass.unit_set_code=CASE b.admin_level WHEN 'ADM1' THEN 'SYR_ADMIN1_CODAB_CANDIDATE' WHEN 'ADM2' THEN 'SYR_ADMIN2_CODAB_CANDIDATE' WHEN 'ADM3' THEN 'SYR_ADMIN3_CODAB_CANDIDATE' ELSE 'SYR_ADMIN0_CODAB_CANDIDATE' END
ON CONFLICT(from_spatial_unit_id,to_spatial_unit_id,relationship_type) DO NOTHING;
COMMIT;


