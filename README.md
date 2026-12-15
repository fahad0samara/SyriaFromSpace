# SYRIA FROM SPACE (SFS)

> **AI agents and contributors:** Read [AGENTS.md](AGENTS.md) before changing data, scripts, paths, or web assets.

**منصة وطنية بحثية للاستشعار عن بُعد والذكاء الجغرافي المكاني لسوريا**

Syria From Space is a national, open-data geospatial research platform. It organizes satellite observations, climate grids, administrative geography, reproducible processing pipelines, scientific products and interactive maps into one traceable system. It is not a collection of unrelated HTML pages.

- **Public portal:** https://fahad0samara.github.io/SyriaFromSpace/
- **Repository:** https://github.com/fahad0samara/SyriaFromSpace
- **Project identity (Arabic):** [docs/PROJECT_IDENTITY_AR.md](docs/PROJECT_IDENTITY_AR.md)
- **Current status:** [docs/STATUS.md](docs/STATUS.md)
- **Latest organization audit:** [docs/REORGANIZATION_AUDIT_2026-12-14.md](docs/REORGANIZATION_AUDIT_2026-12-14.md)
- **Live demo (Hugging Face Space):** [Syria From Space](https://huggingface.co/spaces/samara12s/syria-from-space)
- **Hugging Face deployment notes:** [docs/HUGGINGFACE_SPACE_DEPLOYMENT.md](docs/HUGGINGFACE_SPACE_DEPLOYMENT.md)
- **Latest full project audit (2026-12-15):** [docs/PROJECT_FULL_AUDIT_AR_2026-12-15.md](docs/PROJECT_FULL_AUDIT_AR_2026-12-15.md)
- **Data-product lineage audit:** [docs/DATA_PRODUCT_LINEAGE_AUDIT_2026-12-14.md](docs/DATA_PRODUCT_LINEAGE_AUDIT_2026-12-14.md)
- **Dataset-to-product traceability:** [docs/DATASET_TO_PRODUCT_TRACEABILITY_2026-12-14.md](docs/DATASET_TO_PRODUCT_TRACEABILITY_2026-12-14.md)
- **Web asset reconciliation:** [docs/WEB_ASSET_RECONCILIATION_2026-12-14.md](docs/WEB_ASSET_RECONCILIATION_2026-12-14.md)
- **CHIRPS package reconciliation:** [docs/CHIRPS_DAILY_RNL_PACKAGE_RECONCILIATION.md](docs/CHIRPS_DAILY_RNL_PACKAGE_RECONCILIATION.md)
- **Sentinel-2 validation lineage:** [docs/SENTINEL2_VALIDATION_LINEAGE.md](docs/SENTINEL2_VALIDATION_LINEAGE.md)
- **HDX/OCHA populated places provenance:** [docs/HDX_POPULATED_PLACES_PROVENANCE.md](docs/HDX_POPULATED_PLACES_PROVENANCE.md)
- **Data sources and attribution:** [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)
- **Central data catalog:** [catalog/README.md](catalog/README.md)

## What belongs to this project?

The main SFS platform explores Syria and its governorates through a shared spatial, temporal and thematic context. Core themes include precipitation and drought screening, vegetation condition, land-surface temperature, land cover, terrain and environmental water indicators where suitable data exist. Every map, metric, table and comparison must be traceable to its source dataset, processing code, period, spatial coverage, unit, quality status and limitations.

## Important distinction: national database

`national_database/` is a companion but separately governed workstream: a local-first PostgreSQL/PostGIS environmental database and API, currently centered on FAO WaPOR dekadal inputs and SFS-derived monthly/admin products. It is part of the wider SFS ecosystem, but it is **not** the canonical home for every satellite dataset and must not be merged casually with the main `data/` tree. Large rasters and the live PostgreSQL cluster remain outside Git. Read [national_database/README.md](national_database/README.md) and [its storage/recovery register](national_database/docs/DATA_STORAGE_AND_RECOVERY.md) before touching it.

## How to navigate the repository

| Location | Responsibility |
|---|---|
| `catalog/` | Central inventories, dataset registry, checksums, page-to-data references and the 835-file product catalog (`products.csv`) |
| `data/external/` | Downloaded/externally sourced inputs with provider provenance |
| `data/raw/` | Original or minimally staged inputs; do not overwrite |
| `data/processed/` | Derived analytical datasets, reproducible from source and scripts |
| `src/` | Scientific acquisition, preprocessing, analysis, QA and product-building scripts |
| `tools/audit/` | Repository inventory, provenance and organization-audit utilities |
| `outputs/` | Figures, maps, reports, exports and presentation products |
| `web/` | Public static interface and its assets |
| `tests/` | Automated software and data-contract checks |
| `docs/` | Project identity, scientific methods, sources, status, QA and decisions |
| `national_database/` | Companion PostGIS/WaPOR data platform and its own documentation |

## Current file inventory snapshot

Fresh filesystem scan: **2,670 files**, 2.37 GiB (2.54 GB) total, SHA-256 calculated for each inventoried file. Exact duplicate analysis found **111 identical-content groups** (222 file instances). These are classified only; identical files may be required web copies or intentional snapshots and have not been deleted. Scan excludes `.git`, `.venv`, `.cache`, `.pytest_cache`, `__pycache__`, backup files and partial downloads. See `catalog/inventory_summary.json` and `catalog/file_inventory.csv`. Web asset reference QA: `catalog/web_reference_resolution_summary.json` and deployment lineage: `catalog/web_asset_build_manifest.csv`. ## Data governance rules

1. Do not infer a dataset's source from its filename. Check `catalog/datasets.csv`, its folder README and `docs/DATA_SOURCES.md`.
2. Do not modify or replace raw/external originals. Preserve provider, exact product/version, URL/DOI, license, attribution, access date, checksum, period, coverage, resolution and cadence.
3. A processed product must record input dataset IDs, processing script/version, parameters, temporal definition, CRS/grid, units, valid-data coverage, QA and limitations.
4. Store one canonical data asset and reference it; do not create page-specific copies unless a deployment copy is necessary and explicitly registered.
5. Never compare values unless metric definition, units, temporal window and baseline are compatible.
6. Software tests do not establish geophysical validity. NDVI is not yield; MODIS LST is not 2 m air temperature; gridded rainfall is not a station observation.
7. Do not delete, move, rename or consolidate files until dependencies are mapped, a backup is verified and the migration is approved.
8. Do not commit, push, publish or upload to Hugging Face unless explicitly requested.

## Operating instructions for developers and AI agents

Before work: read this README, `docs/PROJECT_IDENTITY_AR.md`, `docs/STATUS.md`, the README in the target folder and the relevant catalog records. Then trace source → processing script → derived product → web consumer. If lineage is unknown, mark it unknown; do not guess. Add new outputs to the catalog and update affected documentation/tests. Prefer the shared portal and reusable components over new standalone HTML pages.

## Reproducibility

Windows PowerShell (from repository root):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The commands above verify software workflows, not the scientific accuracy of satellite products. See `docs/REPRODUCIBILITY.md` and the dataset-specific method notes.

## Data migration readiness

- **Same-basename collision review:** [docs/SAME_BASENAME_COLLISION_REVIEW_2026-12-14.md](docs/SAME_BASENAME_COLLISION_REVIEW_2026-12-14.md)

- **CHIRPS migration readiness:** [docs/CHIRPS_MIGRATION_READINESS.md](docs/CHIRPS_MIGRATION_READINESS.md)
- **MODIS LST migration readiness:** [docs/MODIS_LST_MIGRATION_READINESS.md](docs/MODIS_LST_MIGRATION_READINESS.md)
- **MODIS NDVI winter migration readiness:** [docs/MODIS_NDVI_WINTER_MIGRATION_READINESS.md](docs/MODIS_NDVI_WINTER_MIGRATION_READINESS.md)

## Licensing

Project code/documentation use the MIT License unless stated otherwise. External datasets retain their own licenses and attribution requirements. See `LICENSE`, `docs/DATA_SOURCES.md`, and the relevant dataset README.
