-- Additive integrity extensions to the v1.0 core schema.
-- Apply after postgresql_postgis_core_schema_v1.sql in a fresh development database.
BEGIN;

-- Declare which datasets may supply observations for each conceptual indicator.
-- This prevents accidental cross-product mixing (e.g. reference ET as actual ET).
CREATE TABLE platform.indicator_dataset_support (
  indicator_id BIGINT NOT NULL REFERENCES platform.indicator(indicator_id),
  dataset_id BIGINT NOT NULL REFERENCES platform.dataset(dataset_id),
  support_role TEXT NOT NULL DEFAULT 'primary'
    CHECK (support_role IN ('primary','alternative','comparison','auxiliary')),
  notes TEXT,
  PRIMARY KEY (indicator_id, dataset_id)
);

-- Register expected/observed data coverage independently from observation values.
-- Missing coverage is not equivalent to a measured zero or a QA-rejected observation.
CREATE TABLE platform.dataset_coverage (
  coverage_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  version_id BIGINT NOT NULL REFERENCES platform.dataset_version(version_id),
  unit_set_id BIGINT NOT NULL REFERENCES platform.spatial_unit_set(unit_set_id),
  time_id BIGINT NOT NULL REFERENCES platform.time_interval(time_id),
  coverage_status TEXT NOT NULL CHECK (coverage_status IN
    ('complete','partial','not_available','unknown','qa_rejected')),
  expected_units INTEGER CHECK (expected_units IS NULL OR expected_units >= 0),
  observed_units INTEGER CHECK (observed_units IS NULL OR observed_units >= 0),
  valid_area_fraction DOUBLE PRECISION CHECK (valid_area_fraction BETWEEN 0 AND 1),
  missing_reason TEXT,
  notes TEXT,
  UNIQUE (version_id, unit_set_id, time_id),
  CHECK (expected_units IS NULL OR observed_units IS NULL OR observed_units <= expected_units)
);

-- Preserve asset-to-asset lineage when derived files have one or more parents.
CREATE TABLE platform.source_asset_lineage (
  parent_asset_id BIGINT NOT NULL REFERENCES platform.source_asset(asset_id),
  child_asset_id BIGINT NOT NULL REFERENCES platform.source_asset(asset_id),
  relationship_code TEXT NOT NULL DEFAULT 'derived_from'
    CHECK (relationship_code IN ('derived_from','subset_of','reprojected_from','aggregated_from','validated_against')),
  notes TEXT,
  PRIMARY KEY (parent_asset_id, child_asset_id, relationship_code),
  CHECK (parent_asset_id <> child_asset_id)
);

-- A dataset version must be the registered source for the observation's indicator.
-- Enforce via trigger because this is a cross-table rule.
CREATE OR REPLACE FUNCTION platform.check_observation_dataset_support()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
  v_indicator_id BIGINT;
  v_dataset_id BIGINT;
BEGIN
  SELECT iv.indicator_id, dv.dataset_id
    INTO v_indicator_id, v_dataset_id
  FROM platform.indicator_version iv
  JOIN platform.dataset_version dv ON dv.version_id = NEW.version_id
  WHERE iv.indicator_version_id = NEW.indicator_version_id;

  IF v_indicator_id IS NULL OR v_dataset_id IS NULL THEN
    RAISE EXCEPTION 'Observation references an unknown indicator version or dataset version';
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM platform.indicator_dataset_support ids
    WHERE ids.indicator_id = v_indicator_id
      AND ids.dataset_id = v_dataset_id
  ) THEN
    RAISE EXCEPTION 'Dataset % is not registered as a source for indicator %',
      v_dataset_id, v_indicator_id;
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER observation_dataset_support_guard
BEFORE INSERT OR UPDATE OF indicator_version_id, version_id
ON platform.observation
FOR EACH ROW EXECUTE FUNCTION platform.check_observation_dataset_support();

-- Add useful partial indexes for valid observations and asset checksums.
CREATE INDEX observation_valid_indicator_time_idx
  ON platform.observation (indicator_version_id, time_id)
  WHERE qa_status IN ('pass','warning') AND value_numeric IS NOT NULL;

CREATE INDEX source_asset_sha256_idx
  ON platform.source_asset (sha256)
  WHERE sha256 IS NOT NULL;

CREATE INDEX dataset_coverage_lookup_idx
  ON platform.dataset_coverage (version_id, unit_set_id, time_id);

COMMIT;
