-- Syria National Environmental & Geospatial Data Platform
-- PostgreSQL + PostGIS core schema v1.0
-- DESIGN TEMPLATE ONLY: review and run migrations in a new database; never execute against the SQLite prototype.
BEGIN;

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA IF NOT EXISTS platform;
CREATE SCHEMA IF NOT EXISTS climate;
CREATE SCHEMA IF NOT EXISTS water;
CREATE SCHEMA IF NOT EXISTS soils;
CREATE SCHEMA IF NOT EXISTS agriculture;
CREATE SCHEMA IF NOT EXISTS land;
CREATE SCHEMA IF NOT EXISTS hazards;

CREATE TABLE platform.data_provider (
  provider_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  provider_code TEXT NOT NULL UNIQUE,
  provider_name TEXT NOT NULL,
  website_url TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE platform.dataset (
  dataset_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  provider_id BIGINT NOT NULL REFERENCES platform.data_provider(provider_id),
  dataset_code TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  theme_code TEXT NOT NULL,
  description TEXT,
  citation TEXT,
  landing_page_url TEXT,
  license_code TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE platform.dataset_version (
  version_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  dataset_id BIGINT NOT NULL REFERENCES platform.dataset(dataset_id),
  version_label TEXT NOT NULL,
  release_date DATE,
  access_date DATE,
  documentation_url TEXT,
  processing_notes TEXT,
  is_preferred BOOLEAN NOT NULL DEFAULT FALSE,
  UNIQUE (dataset_id, version_label)
);

CREATE TABLE platform.processing_run (
  run_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  run_code TEXT NOT NULL UNIQUE,
  pipeline_name TEXT NOT NULL,
  pipeline_version TEXT,
  code_repository TEXT,
  code_commit TEXT,
  parameters JSONB NOT NULL DEFAULT '{}'::jsonb,
  environment_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  started_at TIMESTAMPTZ,
  completed_at TIMESTAMPTZ,
  status TEXT NOT NULL CHECK (status IN ('planned','running','succeeded','failed','review_required')),
  operator_label TEXT,
  log_uri TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE platform.source_asset (
  asset_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  version_id BIGINT NOT NULL REFERENCES platform.dataset_version(version_id),
  run_id BIGINT REFERENCES platform.processing_run(run_id),
  asset_role TEXT NOT NULL CHECK (asset_role IN ('original','intermediate','derived','metadata','qa_report')),
  asset_uri TEXT NOT NULL,
  media_type TEXT,
  file_format TEXT,
  file_size_bytes BIGINT CHECK (file_size_bytes IS NULL OR file_size_bytes >= 0),
  sha256 CHAR(64),
  crs TEXT,
  resolution_text TEXT,
  width_px INTEGER,
  height_px INTEGER,
  band_metadata JSONB NOT NULL DEFAULT '[]'::jsonb,
  nodata_value DOUBLE PRECISION,
  scale_factor DOUBLE PRECISION,
  add_offset DOUBLE PRECISION,
  footprint geometry(Geometry,4326),
  time_start TIMESTAMPTZ,
  time_end TIMESTAMPTZ,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (version_id, asset_uri),
  CHECK (time_end IS NULL OR time_start IS NULL OR time_end >= time_start)
);
CREATE INDEX source_asset_footprint_gix ON platform.source_asset USING GIST (footprint);
CREATE INDEX source_asset_time_idx ON platform.source_asset (time_start, time_end);

CREATE TABLE platform.indicator (
  indicator_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  indicator_code TEXT NOT NULL UNIQUE,
  indicator_name TEXT NOT NULL,
  theme_code TEXT NOT NULL,
  description TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE platform.indicator_version (
  indicator_version_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  indicator_id BIGINT NOT NULL REFERENCES platform.indicator(indicator_id),
  definition_version TEXT NOT NULL,
  unit_code TEXT NOT NULL,
  value_type TEXT NOT NULL CHECK (value_type IN ('continuous','categorical','binary','index','count')),
  temporal_statistic TEXT NOT NULL,
  spatial_statistic TEXT NOT NULL,
  formula_text TEXT,
  valid_min DOUBLE PRECISION,
  valid_max DOUBLE PRECISION,
  baseline_start DATE,
  baseline_end DATE,
  qa_method TEXT,
  uncertainty_notes TEXT,
  UNIQUE (indicator_id, definition_version),
  CHECK (valid_max IS NULL OR valid_min IS NULL OR valid_max >= valid_min)
);

CREATE TABLE platform.spatial_unit_set (
  unit_set_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  unit_set_code TEXT NOT NULL,
  version_label TEXT NOT NULL,
  unit_type TEXT NOT NULL CHECK (unit_type IN
    ('country','admin1','admin2','admin3','basin','subbasin','grid','urban_area','locality','custom')),
  source_version_id BIGINT REFERENCES platform.dataset_version(version_id),
  source_description TEXT,
  crs TEXT NOT NULL,
  effective_from DATE,
  effective_to DATE,
  validation_status TEXT NOT NULL DEFAULT 'pending'
    CHECK (validation_status IN ('pending','validated','review_required','rejected')),
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  UNIQUE (unit_set_code, version_label),
  CHECK (effective_to IS NULL OR effective_from IS NULL OR effective_to >= effective_from)
);

CREATE TABLE platform.spatial_unit (
  spatial_unit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  unit_set_id BIGINT NOT NULL REFERENCES platform.spatial_unit_set(unit_set_id),
  unit_code TEXT NOT NULL,
  unit_name TEXT,
  parent_spatial_unit_id BIGINT REFERENCES platform.spatial_unit(spatial_unit_id),
  geom geometry(Geometry,4326) NOT NULL,
  area_km2 DOUBLE PRECISION,
  properties JSONB NOT NULL DEFAULT '{}'::jsonb,
  UNIQUE (unit_set_id, unit_code)
);
CREATE INDEX spatial_unit_geom_gix ON platform.spatial_unit USING GIST (geom);
CREATE INDEX spatial_unit_parent_idx ON platform.spatial_unit (parent_spatial_unit_id);

CREATE TABLE platform.time_interval (
  time_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  interval_code TEXT NOT NULL UNIQUE,
  interval_type TEXT NOT NULL CHECK (interval_type IN
    ('day','dekad','8day','month','season','hydrological_year','year','custom')),
  start_at TIMESTAMPTZ NOT NULL,
  end_at TIMESTAMPTZ NOT NULL,
  calendar_year SMALLINT,
  calendar_month SMALLINT CHECK (calendar_month BETWEEN 1 AND 12),
  dekad SMALLINT CHECK (dekad BETWEEN 1 AND 3),
  season_code TEXT,
  CHECK (end_at > start_at)
);
CREATE INDEX time_interval_range_idx ON platform.time_interval (start_at, end_at);

CREATE TABLE platform.observation (
  observation_id BIGINT GENERATED ALWAYS AS IDENTITY,
  indicator_version_id BIGINT NOT NULL REFERENCES platform.indicator_version(indicator_version_id),
  version_id BIGINT NOT NULL REFERENCES platform.dataset_version(version_id),
  spatial_unit_id BIGINT NOT NULL REFERENCES platform.spatial_unit(spatial_unit_id),
  time_id BIGINT NOT NULL REFERENCES platform.time_interval(time_id),
  run_id BIGINT NOT NULL REFERENCES platform.processing_run(run_id),
  value_numeric DOUBLE PRECISION,
  value_text TEXT,
  qa_status TEXT NOT NULL DEFAULT 'not_assessed'
    CHECK (qa_status IN ('pass','warning','fail','not_assessed','missing')),
  qa_flags JSONB NOT NULL DEFAULT '{}'::jsonb,
  valid_area_fraction DOUBLE PRECISION CHECK (valid_area_fraction BETWEEN 0 AND 1),
  valid_observation_days SMALLINT CHECK (valid_observation_days >= 0),
  expected_days SMALLINT CHECK (expected_days >= 0),
  missing_reason TEXT,
  uncertainty_value DOUBLE PRECISION,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (observation_id),
  UNIQUE (indicator_version_id, version_id, spatial_unit_id, time_id, run_id),
  CHECK (value_numeric IS NULL OR value_text IS NULL),
  CHECK (valid_observation_days IS NULL OR expected_days IS NULL OR valid_observation_days <= expected_days),
  CHECK ((value_numeric IS NOT NULL OR value_text IS NOT NULL) OR qa_status = 'missing' OR missing_reason IS NOT NULL)
);
CREATE INDEX observation_space_time_idx ON platform.observation (spatial_unit_id, time_id);
CREATE INDEX observation_indicator_time_idx ON platform.observation (indicator_version_id, time_id);
CREATE INDEX observation_version_idx ON platform.observation (version_id);
CREATE INDEX observation_run_idx ON platform.observation (run_id);

CREATE TABLE platform.spatial_relationship (
  relationship_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  from_spatial_unit_id BIGINT NOT NULL REFERENCES platform.spatial_unit(spatial_unit_id),
  to_spatial_unit_id BIGINT NOT NULL REFERENCES platform.spatial_unit(spatial_unit_id),
  relationship_type TEXT NOT NULL CHECK (relationship_type IN ('intersects','contains','overlaps','parent_of')),
  intersection_area_km2 DOUBLE PRECISION,
  fraction_of_from DOUBLE PRECISION CHECK (fraction_of_from BETWEEN 0 AND 1),
  fraction_of_to DOUBLE PRECISION CHECK (fraction_of_to BETWEEN 0 AND 1),
  method_label TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (from_spatial_unit_id, to_spatial_unit_id, relationship_type),
  CHECK (from_spatial_unit_id <> to_spatial_unit_id)
);

CREATE TABLE platform.area_statistic (
  area_statistic_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  indicator_version_id BIGINT NOT NULL REFERENCES platform.indicator_version(indicator_version_id),
  version_id BIGINT NOT NULL REFERENCES platform.dataset_version(version_id),
  admin_spatial_unit_id BIGINT NOT NULL REFERENCES platform.spatial_unit(spatial_unit_id),
  time_id BIGINT NOT NULL REFERENCES platform.time_interval(time_id),
  run_id BIGINT NOT NULL REFERENCES platform.processing_run(run_id),
  statistic_code TEXT NOT NULL CHECK (statistic_code IN
    ('mean','weighted_mean','median','sum','min','max','p05','p25','p75','p95','valid_area_fraction')),
  value_numeric DOUBLE PRECISION,
  valid_area_km2 DOUBLE PRECISION,
  total_area_km2 DOUBLE PRECISION,
  coverage_fraction DOUBLE PRECISION CHECK (coverage_fraction BETWEEN 0 AND 1),
  aggregation_method TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (indicator_version_id, version_id, admin_spatial_unit_id, time_id, run_id, statistic_code),
  CHECK (total_area_km2 IS NULL OR valid_area_km2 IS NULL OR valid_area_km2 <= total_area_km2)
);
CREATE INDEX area_statistic_lookup_idx ON platform.area_statistic
  (indicator_version_id, admin_spatial_unit_id, time_id);

CREATE TABLE platform.audit_event (
  audit_event_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  actor_label TEXT,
  action_code TEXT NOT NULL,
  object_type TEXT NOT NULL,
  object_key TEXT,
  event_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  details JSONB NOT NULL DEFAULT '{}'::jsonb
);
CREATE INDEX audit_event_time_idx ON platform.audit_event (event_at);

-- Thematic schemas are reserved namespaces. Add theme-specific tables only when
-- a domain requires a genuinely distinct structure; common observations remain in platform.
COMMIT;
