# Syria National Platform — Core Data Dictionary v1

This dictionary supplements Architecture v1.0 and the PostgreSQL/PostGIS SQL template. It defines the canonical meaning of the core entities and the rules that ingestion pipelines must obey.

## A. Shared conventions

| Convention | Rule |
|---|---|
| Primary keys | Surrogate BIGINT identity keys for internal joins |
| Stable external codes | TEXT codes retained for source identifiers and cross-system exchange |
| Dates and time | TIMESTAMPTZ for instants; DATE for calendar dates; intervals are half-open [start,end) |
| Geometry | PostGIS geometry in EPSG:4326 for interchange; calculate areas in a suitable equal-area CRS |
| Units | UCUM-compatible unit codes where available; never infer units from column names alone |
| Missingness | SQL NULL plus explicit QA/missing reason; zero is a valid measured value |
| Provenance | Dataset version and processing run required for every published observation |
| JSONB | Use for variable metadata/QA payloads, not to hide stable relational fields |
| Naming | snake_case; stable codes are lowercase and unique |

## B. Catalogue and provenance

### platform.data_provider
- `provider_id`: internal primary key.
- `provider_code`: stable short identifier (e.g. `esa`, `fao`, `ucsb_chg`); unique.
- `provider_name`: canonical provider/producer name.
- `website_url`: official provider URL where known.

### platform.dataset
- `dataset_id`: internal primary key.
- `provider_id`: producer/provider foreign key.
- `dataset_code`: permanent platform identifier; never reuse for a different product.
- `title`, `description`: human-readable identity and scope.
- `theme_code`: controlled thematic code (climate, water, soil, land, agriculture, hazards, base).
- `citation`, `landing_page_url`, `license_code`: attribution and reuse terms.

### platform.dataset_version
- `version_id`: internal primary key.
- `dataset_id`: parent dataset.
- `version_label`: exact producer release/version or a clearly labelled platform snapshot.
- `release_date`, `access_date`: distinguish producer release from retrieval.
- `documentation_url`: version-specific documentation.
- `is_preferred`: convenience flag only; must not erase historic versions.

### platform.source_asset
One row per file/object, not one row per pixel or observation.
- `asset_uri`: immutable or versioned location.
- `asset_role`: original, intermediate, derived, metadata or QA report.
- `sha256`: checksum of exact bytes; nullable only if unavailable and explicitly recorded.
- `footprint`: geographic footprint; indexed with GiST.
- `time_start`, `time_end`: temporal coverage of the asset.
- `band_metadata`: band names, descriptions and per-band units/QA details.
- `scale_factor`, `add_offset`, `nodata_value`: source encoding metadata, not necessarily the final processing rule.

### platform.processing_run
One row per reproducible execution.
- `run_code`: stable run identifier.
- `pipeline_name`, `pipeline_version`, `code_commit`: software lineage.
- `parameters`: exact parameters and thresholds as JSONB.
- `environment_json`: package/runtime versions and environment fingerprint.
- `status`: planned, running, succeeded, failed or review_required.
- `log_uri`: logs and reports; do not put credentials in parameters or logs.

## C. Indicator registry

### platform.indicator
Stable conceptual identity, e.g. `precipitation_total`, `actual_evapotranspiration`, `soil_moisture`.

### platform.indicator_version
Versioned measurement definition. Required semantics:
- `unit_code`: physical unit or explicit dimensionless unit.
- `value_type`: continuous, categorical, binary, index or count.
- `temporal_statistic`: sum, mean, median, maximum, end-of-period, anomaly, etc.
- `spatial_statistic`: native pixel, area-weighted mean, median, class fraction, etc.
- `formula_text`: formula or method reference for derived indicators.
- `valid_min`, `valid_max`: admissible output bounds, not a substitute for source QA.
- `baseline_start`, `baseline_end`: required for anomaly/normalization indicators.
- `qa_method`: screening method and thresholds.
- `uncertainty_notes`: known caveats and uncertainty interpretation.

**Rule:** a change in unit, formula, baseline, QA screen or aggregation method that changes interpretation requires a new indicator definition version.

## D. Spatial reference framework

### platform.spatial_unit_set
Represents a coherent release of one spatial framework, e.g. `SYR_ADMIN_OCHA_COD_AB_2026`, `SYR_GRID_025DEG_V1`.
- `unit_type`: country/admin1/admin2/admin3/basin/subbasin/grid/urban_area/locality/custom.
- `source_version_id`: source release, if applicable.
- `crs`: source or authoritative CRS identifier.
- `effective_from`, `effective_to`: validity interval if documented.
- `validation_status`: pending, validated, review_required or rejected.
- `metadata`: source URL, checksum manifest, geometry repair notes, topology checks and caveats.

### platform.spatial_unit
One row per feature within one unit set.
- `unit_code`: source code or stable grid code, unique within the unit set.
- `unit_name`: preferred display label.
- `parent_spatial_unit_id`: hierarchy link only where a genuine parent relation exists.
- `geom`: geometry in EPSG:4326; geometry type may vary by unit set.
- `area_km2`: calculated in an equal-area CRS; record method/version in metadata.
- `properties`: source attributes and bilingual names where available.

**Boundary rule:** a new source release creates a new unit_set; do not overwrite geometries used by published historical statistics. Do not mix units from different releases in one spatial join without an explicit relationship.

### platform.spatial_relationship
Stores reproducible relationships between different spatial-unit sets.
- `from_spatial_unit_id`, `to_spatial_unit_id`: related units.
- `relationship_type`: intersects, contains, overlaps or parent_of.
- `intersection_area_km2`: overlap area measured in an equal-area CRS.
- `fraction_of_from`: intersection area / source from-unit area.
- `fraction_of_to`: intersection area / target to-unit area.
- `method_label`: CRS and method version.

Fractions should be checked against [0,1] with tolerance for floating-point rounding. For a fully covered source unit, the sum of intersection fractions may approach 1; gaps/overlaps must be diagnosed, not silently normalized away.

## E. Time model

### platform.time_interval
- `interval_code`: stable code such as `2024-01`, `2024-D1`, or a unique custom identifier.
- `interval_type`: day, dekad, 8day, month, season, hydrological_year, year or custom.
- `start_at`, `end_at`: explicit half-open interval [start_at,end_at).
- `calendar_year`, `calendar_month`, `dekad`, `season_code`: convenience attributes; source calendar semantics must be documented.

Never assume all datasets use the same hydrological year, calendar or dekad convention.

## F. Observations and summaries

### platform.observation
One row per indicator definition × dataset version × spatial unit × time interval × processing run.
- `indicator_version_id`: exact definition and unit.
- `version_id`: source dataset release.
- `spatial_unit_id`: exact grid/basin/admin support.
- `time_id`: exact time interval.
- `run_id`: processing lineage.
- `value_numeric` or `value_text`: one value representation; not both.
- `qa_status`: pass, warning, fail, not_assessed or missing.
- `qa_flags`: source/product-specific QA flags, preserved as structured metadata.
- `valid_area_fraction`: valid spatial support fraction in [0,1].
- `valid_observation_days`, `expected_days`: temporal coverage counts.
- `missing_reason`: e.g. source_nodata, retrieval_failure, qa_rejected, outside_coverage.
- `uncertainty_value`: only when its meaning and unit are defined by the indicator metadata.

A missing observation is not a zero. A zero value with QA pass is a real observation.

### platform.area_statistic
Stores precomputed administrative summaries for fast map/API access.
- `admin_spatial_unit_id`: administrative polygon from a specific boundary release.
- `statistic_code`: mean, weighted_mean, median, sum, min, max, percentiles or valid_area_fraction.
- `value_numeric`: summary value in the indicator's unit, except dimensionless coverage fraction.
- `valid_area_km2`, `total_area_km2`, `coverage_fraction`: support information.
- `aggregation_method`: explicit weighting and missing-data method.

Never publish a summary without its boundary version and coverage fraction.

## G. Recommended constraints and indexes to add in migration

1. Add unique constraints for natural keys after duplicate audit.
2. Add foreign keys from observation to dataset_version, spatial_unit, time_interval, indicator_version and processing_run.
3. Validate that observation spatial unit type is compatible with the indicator's supported geometry.
4. Add CHECK constraints for valid fractions, date intervals and allowed QA states.
5. Add GIST indexes to geometries and B-tree indexes to common indicator/time/space lookup combinations.
6. Consider table partitioning by time only after real query volume and maintenance measurements justify it.
7. For high-volume observations, evaluate BRIN time indexes and composite B-tree indexes from measured query plans.
8. Add triggers only for rules that cannot be represented safely with constraints; keep business logic in tested application/ETL code.

## H. Product mapping from the current Syria prototype

| Current SQLite table | Canonical target |
|---|---|
| `dim_data_source` | `data_provider`, `dataset`, `dataset_version`, `indicator` and `indicator_version` (manual mapping required) |
| `dim_grid_cell` | `spatial_unit_set` + `spatial_unit` |
| `dim_admin_unit` | versioned admin `spatial_unit_set` + `spatial_unit` |
| `dim_admin_capital_reference` | separate point-type spatial unit set; never treat as city polygons |
| `bridge_grid_cell_admin_area` | `spatial_relationship` |
| `fact_soil_moisture_monthly` | observations with separate indicator definitions for ACTIVE, PASSIVE and COMBINED |
| `fact_precipitation_monthly` | precipitation observations |
| `fact_reference_et_monthly` | reference ET observations, explicitly not actual ET |
| `fact_wapor_components_monthly` | four distinct component indicators (T, E, I, AETI) |
| `fact_mod16_et_monthly` | ET observations plus QA/coverage metadata; consider separate observation variants for QA screens |
| `fact_landcover_2021` | class-fraction observations or a dedicated compositional table if class counts become large |

This mapping is a target plan, not an assertion that the data have already been migrated.
