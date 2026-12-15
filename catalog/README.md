# Central project catalog

Start here before touching data or building a new map.

> **AI agents:** Read [../AGENTS.md](../AGENTS.md) before changing data, scripts, paths, or web assets.

## Source data and repository inventory

- `datasets.csv`: dataset-family registry with canonical path, provider, product role, provenance references, confidence/status and file counts.
- `dataset_source_details.csv`: source URL/DOI, license/terms, version, temporal coverage, spatial resolution, CRS and cadence for 22 dataset families. Unknowns remain explicit.
- `dataset_source_details_summary.json`: completeness counters; 0 family lacks a recorded upstream URL.
- `empty_data_folders.csv`: 10 empty/manifest-only data folders; script references are flagged as legacy/inactive candidates.
- `text_encoding_audit.csv` and `text_encoding_audit_summary.json`: 658 text files scanned; 3 non-UTF-8 or anomalous files flagged, not modified.
- `file_inventory.csv`: current file-level inventory with size, timestamp and SHA-256. It excludes Git internals, virtual environments and caches.
- `inventory_summary.json`: scan date, area counts and exclusions.
- `data_file_provenance.csv`: provider, source URL/DOI, license/terms and registry mapping for 394 non-documentation data files.
- `exact_duplicate_groups.json`: exact SHA-256 matches. This is not a deletion list.

## Code, processing and product lineage

- `script_data_links.csv`: 817 static path references found in Python, JS, HTML, CSS and PowerShell; 28 unresolved as written.
- `dataset_processing_graph.csv`: 406 candidate dataset -> script -> output-reference links. Candidate links are not proof of write direction.
- `dataset_processing_graph_summary.json`: source families with script links and those still unlinked.
- `product_script_lineage.csv`: 725 files under outputs/ and data/processed/; 173 direct script references, 552 directory-only, 0 unmapped.
- `products.csv`: central product index for 725 processed/output files, with theme/time/geography hints and explicit unknown metadata fields.
- `products_summary.json`: product theme/geography classification counts.

## Web portal assets and page consumers

- `web_page_data_links.csv`: local references extracted from each top-level HTML page.
- `web_reference_resolution.csv` and `web_reference_resolution_summary.json`: 340 local references checked; 0 do not resolve from the web folder. Some are documentation links that exist in docs/; missing assets are not assumed safe to delete.
- `web_asset_manifest.csv`: 234 unique page data/media assets; 78 have exact SHA-256 matches to output candidates.
- `web_asset_build_manifest.csv`: 85 canonical-product to web-delivery mappings; statuses: {'already_present_exact': 65, 'refreshed_from_canonical_after_schema_check': 2, 'refreshed_from_canonical_after_numeric_equivalence_check': 11, 'pixel_identical_png_metadata_only': 7}.
- `tools/audit/build_web_asset_deployment.py`: repeatable hash-checked web delivery builder; only explicitly approved CSV targets may be refreshed after schema or numeric-equivalence checks.
- `web_asset_source_candidates.csv`: page-level source candidates and hash comparisons.

## Decisions and reports

- `DATA_CONSOLIDATION_PLAN_AR.md`: canonical storage rules and safe migration gates.
- `docs/REORGANIZATION_AUDIT_2026-12-14.md`: repository structure and duplicate audit.
- `docs/DATA_PRODUCT_LINEAGE_AUDIT_2026-12-14.md`: product-to-script candidate lineage.
- `docs/DATASET_TO_PRODUCT_TRACEABILITY_2026-12-14.md`: file-level provenance and dataset processing graph.
- `docs/WEB_ASSET_RECONCILIATION_2026-12-14.md`: web distribution copy and missing-asset review.
- `docs/CHIRPS_DAILY_RNL_PACKAGE_RECONCILIATION.md`: canonical CHIRPS daily RNL package decision.
- `docs/PRODUCT_CATALOG_SCHEMA.md`: product catalog fields and uncertainty rules.

## Rebuild

Run `powershell -ExecutionPolicy Bypass -File tools/audit/run_audit.ps1` from the repository root. The audit refreshes inventory, source registry, source details, code/page references, product lineage and documentation. It never moves or deletes canonical source data; it may create missing web delivery copies and refresh only allowlisted web copies after schema/numeric-equivalence checks. It does not stage or commit Git changes.
- `chirps_migration_impact.csv` and `chirps_migration_snapshot.json`: CHIRPS consumer inventory and immutable source-file SHA-256 snapshot.
- `../docs/CHIRPS_MIGRATION_READINESS.md`: CHIRPS source integrity checks, dependent-file inventory and safe migration decision.
- `modis_lst_product_manifest.csv` and `modis_lst_migration_snapshot.json`: MOD11A2 source inventory, derived outputs, web figures and SHA-256 lineage snapshot.
- `modis_ndvi_winter_product_manifest.csv` and `modis_ndvi_winter_snapshot.json`: MOD13Q1 seasonal NDVI files, missing valid-count rasters and SHA-256 reconciliation.
- `modis_ndvi_count_recovery_probe.json` and `../tools/audit/recover_modis_codab_valid_counts.py`: one-group exact-hash recovery probe and resumable count-only recovery; the full network rebuild has not been run.
- `duplicate_and_link_classification.json`: same-basename collisions and missing-web-reference audit; interpretation is in `../docs/SAME_BASENAME_COLLISION_REVIEW_2026-12-14.md`.
- `script_data_links.csv`: static code-to-data path references; unresolved rows are interpreted in `../docs/UNRESOLVED_CODE_PATH_REVIEW_2026-12-14.md`.
- `indicator_registry.csv`: initial verified/qualified indicator definitions for CHIRPS daily precipitation, MODIS winter NDVI, and MODIS LST day/night. Shared time semantics, units, grids, QA, baseline readiness and limitations are explicit; do not infer missing baseline metadata.
- `web_page_consolidation_map.csv`: maps all 22 current HTML pages into seven modules for one map-first application; it is a migration crosswalk, not a plan to add more pages.

## سجل المجموعات التحليلية — نقطة البدء الإلزامية

قبل إضافة تحليل أو إصلاح أو نقل ملف، راجع:
- `analysis_group_register.csv`: سجل كل مجموعة وفق التسلسل `الملف ← الكيان ← البيانات المتوفرة ← التحليل المنجز ← النواقص ← الخطوة التالية`.
- `analysis_group_file_links.csv`: ربط الملفات بالمجموعة ودور كل ملف ودرجة ثبوت العلاقة.
- `ANALYSIS_GROUP_REGISTER_AR.md`: تعريف الحقول وقواعد الإثبات والحالات.

بدأ السجل بمجموعة CHIRPS v3 Daily RNL كتجربة موثقة، وحالتها `PARTIALLY_REVIEWED`. لا يعني هذا اكتمال جرد بقية المجموعات. أداة إنشاء سجل البداية: `tools/audit/seed_analysis_group_register.py`.

ملاحظة عن الفهرس السابق: `products.csv` يحتوي 725 منتجاً، منها 627 ما زالت `unclassified_current_or_legacy`، و552 منتجاً لها إحالة مجلد فقط لا إحالة ملف/باني مباشر. لذلك لا يجوز التعامل مع الكتالوج السابق كأنه سجل مكتمل لقيمة كل منتج.
