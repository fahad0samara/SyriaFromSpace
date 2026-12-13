# Syria National Environmental & Geospatial Data Platform
## Architecture and Database Design — Version 1.0

**Status:** Technical design baseline (proposed; not yet production deployment)  
**Prepared:** 11 December 2026  
**Working location:** isolated project TEMP workspace  
**Scope:** National environmental, climate, water, land and Earth-observation data for Syria.

---

## 1. Executive decision

Build one national platform with a **single logical PostgreSQL + PostGIS core**, organized into independently governed thematic modules. Do not create a separate database or application for every ministry, dataset or map.

The platform will separate:
1. **Catalog and provenance** — what a dataset is, who produced it, which version and files were used.
2. **Spatial reference framework** — administrative boundaries, analysis grids, basins and other spatial units, each versioned.
3. **Observations and derived indicators** — values with explicit units, time support, spatial support, quality and processing lineage.
4. **Raster and multidimensional assets** — files stored outside the relational database, indexed through a catalogue.
5. **Services and presentation** — APIs, map tiles, charts and user-facing thematic modules.

This is a modular monolith architecture at first: one database, one backend deployment and a clear internal module structure. Microservices, distributed databases and a data lakehouse are explicitly deferred until real scale or operational needs justify them.

## 2. Design principles

- **One authoritative core, many thematic modules.** Climate, water, soil, agriculture, land cover and hazards share common geography, time, metadata and quality rules.
- **Never discard source observations.** Derived indicators must point back to source dataset versions and processing runs.
- **No implicit units.** Every indicator defines its physical unit, scale, valid range and aggregation rule.
- **Spatial and temporal support are explicit.** A 0.25-degree cell, 100 m raster pixel, governorate polygon and monthly average are not interchangeable.
- **Version boundaries and grids.** Historical statistics must remain reproducible against the exact boundary/grid release used.
- **Quality and coverage travel with every result.** A value without valid-data coverage and QA context is incomplete.
- **Separate data from display.** The map interface must not become the source of truth or contain analysis logic.
- **Open standards and portable formats.** Prefer OGC APIs, GeoPackage, Cloud Optimized GeoTIFF and STAC where appropriate.
- **Incremental delivery.** Start with the existing monthly gridded observations; add modules as their data become available.

## 3. Target logical architecture

```mermaid
flowchart TB
  A[Open satellite and climate sources] --> B[Ingestion and validation]
  B --> C[Immutable source assets]
  C --> D[STAC catalogue and provenance]
  B --> E[PostgreSQL + PostGIS]
  E --> F[Thematic data modules]
  E --> G[Spatial and temporal aggregation]
  C --> H[COG / NetCDF / Zarr assets]
  H --> I[Raster and multidimensional services]
  F --> J[FastAPI application]
  G --> J
  D --> J
  I --> K[Map and chart clients]
  J --> K
  K --> L[Water | Climate | Soil | Agriculture | Land | Hazards]
```

### 3.1 Recommended components

| Layer | Recommended choice | Purpose |
|---|---|---|
| Relational and spatial database | PostgreSQL + PostGIS | Canonical records, geometry, observations, indexes and access control |
| Raster storage | COG GeoTIFF and NetCDF files | Preserve large raster/time-series assets outside relational tables |
| Multidimensional cloud format | Zarr (later) | Efficient chunked access to large multidimensional arrays when needed |
| Earth-observation catalogue | STAC | Searchable metadata for scenes, composites and derived raster assets |
| Processing | Python, GDAL, Rasterio, Xarray, GeoPandas | Reproducible ingestion, QA, spatial statistics and exports |
| Backend | FastAPI | Authentication, business rules, metadata and analytical endpoints |
| Vector/map standards | OGC API Features and OGC API Tiles; OGC API Maps where useful | Interoperable feature and map delivery |
| Frontend map | MapLibre GL JS | Interactive thematic maps and layer controls |
| Charts | Apache ECharts | Time series, comparisons, distributions and indicator summaries |
| Portable exchange | GeoPackage, CSV, GeoJSON, Parquet | Offline work, data handoff and reproducible extracts |

**Do not place large raster arrays in ordinary PostgreSQL rows.** Store files in an organized object/file store and register their metadata, footprint, checksum, time range and access path in the database/catalogue. PostGIS may store raster data for specific use cases later, but it is not the default archive strategy.

## 4. Thematic modules

The platform is one product with separate navigation and permissions for each domain:

1. **National overview** — national summaries, alerts and data availability.
2. **Climate** — precipitation, temperature, drought and climate anomalies.
3. **Water resources** — soil moisture, evapotranspiration, surface water, basins and water balance indicators.
4. **Soils** — soil properties, moisture, degradation and erosion indicators.
5. **Agriculture** — crop calendars, crop condition and agricultural drought.
6. **Land cover and land use** — land-cover classes, transitions and urban expansion.
7. **Vegetation and ecosystems** — vegetation condition, phenology and ecosystem indicators.
8. **Hazards** — flood, wildfire, drought and other hazard layers when supported by data.
9. **Data catalogue** — datasets, versions, spatial/temporal coverage, methods and downloads.
10. **Administration** — users, roles, data stewardship, processing runs and audit logs.

Each module reuses the same shared dimensions and services. A new module should normally add metadata, indicator definitions, processing pipelines and views—not a new database.

## 5. Canonical data model

The design distinguishes **dataset**, **dataset version**, **source asset**, **indicator**, **spatial unit**, **time interval**, **observation**, **processing run** and **aggregated statistic**.

### 5.1 Core entities and responsibilities

| Entity | Key fields | Purpose |
|---|---|---|
| `data_provider` | provider_id, name, website | Producer/provider identity |
| `dataset` | dataset_id, provider_id, title, theme, description | Stable identity of a dataset |
| `dataset_version` | version_id, dataset_id, version_label, release_date, citation, license | Immutable version/release |
| `source_asset` | asset_id, version_id, uri, media_type, checksum, size, footprint, time_start/end | Individual source or derived file |
| `processing_run` | run_id, pipeline, code_version, parameters, started_at, completed_at, status | Reproducibility record |
| `indicator` | indicator_id, code, name, theme, unit, value_type, aggregation_method | Meaning and measurement rules |
| `indicator_version` | indicator_version_id, indicator_id, definition_version, formula, valid_range, notes | Versioned scientific definition |
| `spatial_unit_set` | unit_set_id, name, unit_type, version_label, CRS, source_version | Versioned spatial framework |
| `spatial_unit` | spatial_unit_id, unit_set_id, unit_code, name, geom, area_km2 | One grid cell, basin or administrative polygon |
| `time_interval` | time_id, start_date, end_date, year, month, dekad, season | Explicit temporal support |
| `observation` | observation_id, indicator_version_id, spatial_unit_id, time_id, version_id, value, QA, coverage, run_id | Long-form measured/derived value |
| `area_statistic` | indicator_version_id, admin_unit_id, time_id, statistic, value, coverage, run_id | Reproducible administrative summary |
| `spatial_relationship` | from_unit_id, to_unit_id, area_intersection_km2, fraction | Grid/admin/basin overlap bridge |

### 5.2 Observation grain

The canonical observation grain is:

**one indicator × one dataset version × one spatial unit × one time interval × one processing run.**

If multiple products measure a similar concept, keep them as separate dataset/indicator observations. Do not overwrite one product with another or silently merge different units.

Recommended observation fields:
- `value_numeric` (nullable numeric)
- `value_text` only for categorical indicators where required
- `unit_code` inherited from the versioned indicator definition
- `valid_pixel_fraction` or `valid_area_fraction`
- `valid_observation_days` and `expected_days` where applicable
- `qa_status`, `qa_flags`, `missing_reason`
- `source_version_id`, `processing_run_id`
- `created_at`

A missing value must remain distinguishable from a measured zero. Store missingness/QA explicitly; never replace NoData with zero.

### 5.3 Spatial framework

Use a generic spatial-unit model with a typed unit set:
- National boundary
- Governorates (ADM1)
- Districts (ADM2)
- Sub-districts (ADM3)
- Hydrological basins/sub-basins
- Regular analysis grids
- Urban/locality polygons when authoritative data are acquired

Every boundary release is a new `spatial_unit_set` version. Never overwrite an old geometry if historical results depend on it. Keep source attribution, effective dates where known, geometry checksum and validation status.

For the current prototype, OCHA COD-AB Syria is a **candidate reference boundary source** requiring administrative review before official publication. The 266 reference/capital points are not city boundary polygons. Do not publish city-area statistics until valid urban/locality polygons are acquired.

### 5.4 Grid-to-administration relationship

Store grid/admin intersections in a bridge table, with:
- grid unit ID
- administrative unit ID and boundary version
- intersection area in an equal-area CRS
- fraction of grid area
- fraction of administrative area
- geometry or reproducible intersection reference if needed

Use area-weighted aggregation for continuous variables where scientifically appropriate. Report valid-area coverage alongside every aggregate. Do not assign a whole cell to an administrative unit using only its centroid when a cell crosses a boundary.

## 6. Time and units

Represent time as explicit intervals, not only a text month such as `2020-01`. Support daily, dekadal, 8-day, monthly, seasonal and annual intervals. Keep both the source temporal support and any derived aggregation method.

Each indicator definition must state:
- canonical unit and unit code (prefer UCUM-compatible codes)
- whether values are totals, rates, means, medians, percentages or indices
- scale factor and offset, if any
- valid range and special/missing values
- temporal aggregation rule
- spatial resampling/aggregation rule
- QA screening rule
- uncertainty/limitations notes

Examples from the current Syria prototype:
- CHIRPS monthly precipitation: mm/month.
- TerraClimate PET: mm/month; not actual evapotranspiration.
- WaPOR components: source dekadal mean mm/day converted using exact dekad duration, then monthly totals in mm/month.
- MOD16A2GF ET: 8-day accumulated ET in mm, later prorated across month overlaps; this is a temporal allocation approximation.
- ESA CCI ACTIVE soil moisture: percent saturation.
- ESA CCI PASSIVE/COMBINED: volumetric soil moisture in m³/m³.

These products must remain separate indicators/products. Standardized anomalies are derived indicators with a documented baseline and standardization method, not replacements for the original physical values.

## 7. Raster and EO asset management

Store raster files in a stable hierarchy such as:

`/data/{provider}/{dataset}/{version}/{year}/{asset}`

For each asset record:
- persistent asset ID and URI
- provider, dataset and version
- checksum (SHA-256)
- format, dimensions, band names and data types
- CRS, transform, resolution and NoData
- spatial footprint
- temporal start/end and nominal observation date
- scale/offset, units and QA information
- processing run and parent/source asset links
- license and citation

Use COG for tiled cloud-friendly GeoTIFF access. Keep original NetCDF where it is the authoritative source; create analysis-ready COGs only as derived assets. Introduce Zarr only when multidimensional query performance or storage efficiency warrants it. STAC Items/Collections should describe assets and be searchable by time, geometry and dataset.

## 8. APIs, maps and charts

### 8.1 Backend responsibilities
FastAPI should expose stable endpoints for:
- dataset catalogue and dataset versions
- indicator metadata and units
- spatial units and administrative hierarchy
- observations by indicator, geometry and time range
- administrative summaries with coverage
- processing run/provenance
- download/export jobs
- user and role administration

### 8.2 Map delivery
- Vector boundaries and selected features: OGC API Features.
- Pre-rendered/dynamic map tiles: OGC API Tiles.
- Styled map images where appropriate: OGC API Maps.
- Raster assets: COG-aware tile service or equivalent raster service.
- Client: MapLibre, with a consistent layer registry and metadata-driven legends.

The map client should request a named indicator, time range, spatial extent and style. It should not implement scientific calculations itself.

### 8.3 Chart delivery
The API returns time series and summary statistics with units, valid coverage and provenance. ECharts renders charts. Every chart should expose the selected spatial unit, indicator, time interval and data version.

## 9. Security, roles and governance

Initial roles:
- **Platform administrator:** users, configuration, backups and system health.
- **Data steward:** approve datasets, metadata and releases.
- **Analyst:** ingest, process and validate assigned thematic data.
- **Viewer:** read maps, charts and approved downloads.
- **Public viewer:** access only explicitly published open datasets.

Use least-privilege database roles and separate read-only API credentials. Keep secrets outside source code. Log administrative changes and publication events. Define a data classification and license for each dataset; open source does not mean every derived dataset is automatically open.

## 10. Backup, reliability and deployment

Initial deployment can be a single managed server or a single well-maintained host:
- PostgreSQL/PostGIS database with automated daily backups.
- Periodic full backup plus write-ahead-log/PITR strategy when operationally available.
- Separate copy of raster/source assets and manifests.
- Checksum verification and restore tests.
- Development, staging and production configurations kept separate.
- Schema migrations version-controlled.
- Monitoring for disk space, database health, failed ingestion and stale layers.

Do not deploy a multi-node cluster or microservices until measured workload, availability requirements or team boundaries justify them.

## 11. Migration from the current SQLite prototype

The existing SQLite file is a staging/prototype artifact, not the production system. Preserve it unchanged as a reproducible snapshot.

Migration sequence:
1. Inspect SQLite tables, columns, indexes, constraints, row counts, duplicate keys and spatial tables.
2. Reconcile catalogue and QA JSON files against actual database contents.
3. Define PostgreSQL schemas and constraints from the approved canonical model.
4. Load provider/dataset/version and indicator metadata first.
5. Load spatial-unit sets and geometries; validate geometry, CRS, area and hierarchy.
6. Load time intervals and source assets.
7. Load observations with explicit product-specific units, support and QA.
8. Recompute a sample of spatial summaries independently and compare with prototype outputs.
9. Run duplicate, null, foreign-key, coverage, unit and lineage checks.
10. Freeze a migration manifest with source/target row counts and checksums before declaring migration complete.

Do not rename or relabel the current SQLite database as a newer version unless the actual file and schema are verified.

## 12. Phased implementation plan

### Phase A — Architecture and audit (now)
- Freeze this architecture baseline.
- Inspect and reconcile current SQLite prototype and manifests.
- Finalize canonical field dictionary and ERD.
- Confirm spatial boundary/grid versioning and time model.

### Phase B — Database foundation
- Install PostgreSQL/PostGIS in a controlled environment.
- Create schemas, roles, constraints, spatial indexes and migrations.
- Import the current Syria prototype as the first controlled data release.
- Build automated QA and provenance checks.

### Phase C — First usable map application
- Create catalogue and indicator API.
- Build MapLibre map with national boundary, governorates, grid and selected indicators.
- Add time slider, legend, coverage display and metadata panel.
- Add ECharts time-series chart and administrative summaries.

### Phase D — Thematic expansion
- Add new water, climate, soil, agriculture and land-cover datasets through repeatable ingestion templates.
- Introduce raster tile access and STAC discovery.
- Add thematic access control and publication workflow.

### Phase E — Operational national service
- Formal data stewardship, backups, restore drills, monitoring and service-level targets.
- Public/open-data portal only after licensing and quality review.
- Scale storage and services based on measured use.

## 13. Acceptance criteria before frontend development

The schema is ready for frontend work only when:
- Each dataset and version has a unique stable identity.
- Every indicator has a documented unit, temporal support and aggregation rule.
- Every observation references a valid spatial unit, time interval, dataset version and processing run.
- Missing values, QA flags and coverage are represented separately.
- Administrative boundaries and grid definitions are versioned.
- Grid/admin area weights are reproducible and validated.
- Database constraints prevent duplicate observation grains.
- A sample query can return map-ready values and metadata without hard-coded product-specific logic.
- A sample administrative summary includes both value and valid-area coverage.
- The prototype-to-new-database migration is reconciled and documented.

## 14. Explicit limitations and non-goals

- This document is a technical design baseline, not evidence that a production platform has been deployed.
- Existing remote-sensing products do not constitute independent field validation.
- Do not infer city-level statistics from capital/reference points.
- Do not assume complete spatial coverage across all products.
- Do not merge unlike physical units into one field without indicator metadata.
- Do not build a microservice per theme.
- Do not put raw large raster cubes into ordinary relational observation rows.
- Do not expose unreviewed administrative boundaries as official national boundaries.

## 15. Standards and technical references

- PostgreSQL: https://www.postgresql.org/docs/
- PostGIS: https://postgis.net/documentation/
- PostGIS spatial indexes: https://postgis.net/documentation/faq/spatial-indexes/
- OGC API Features: https://ogcapi.ogc.org/features/
- OGC API Tiles: https://ogcapi.ogc.org/tiles/
- OGC API Maps: https://www.ogc.org/standards/ogcapi-maps/
- OGC Cloud Optimized GeoTIFF: https://www.ogc.org/standards/ogc-cloud-optimized-geotiff
- STAC: https://stacspec.org/ and https://docs.ogc.org/cs/25-004/25-004.html
- GeoPackage: https://www.geopackage.org/
- GDAL: https://gdal.org/
- UCUM: https://ucum.org/

---

**Decision for implementation:** PostgreSQL + PostGIS as the canonical spatial database; COG/NetCDF assets outside the database; STAC catalogue; FastAPI; OGC-compatible services; MapLibre + ECharts. Start as a modular monolith and expand only when justified by actual data volume and usage.
