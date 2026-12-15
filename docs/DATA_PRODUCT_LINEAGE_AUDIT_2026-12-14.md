# Data-product lineage audit — 2026-12-14

## Scope and method

This pass links every inventoried file under `outputs/` and `data/processed/` to static path references in Python source, maps web page assets to same-basename candidate products, and classifies every top-level `src/*.py` script by its filename role and detected path references. It is static analysis: dynamically assembled paths, imports, runtime behavior and actual execution history are not fully inferred. A directory reference is not treated as proof that a script created every file in that directory.

## Product lineage results

- Product/output files assessed: **835**.
- Exact file-path references to candidate builders: **173**.
- Directory-level references only: **662**.
- No static script reference found: **0**.

See `catalog/product_script_lineage.csv`. Direct references are candidate builders/consumers, not automatically a unique producer: some scripts only read a file. The CSV now records read/write API hints and directory-level scripts with write-capable APIs; these are still heuristic candidates and require inspection of the exact call and runtime parameters. Directory-only matches remain lower-confidence.

## Web distribution and source candidates

- Page-level web data/media asset references assessed: **233**.
- Unique web data/media assets: **228**; **72** have an exact-hash source match.
- Status counts: `{"present web copy; exact source hash match": 74, "present without source mapping": 152, "present web copy; candidate source needs provenance": 7}`.

See `catalog/web_asset_source_candidates.csv`. A same-basename match is only a candidate, not proof of equivalence. The CSV now records exact SHA-256 matches separately; only those are byte-identical copies. Different hashes require schema/visual review before redirecting a page to a canonical source.

## Script inventory

- Python scripts indexed (top-level `src/` plus repository-root scripts): **338** (246 in `src/`, 92 at repository root).
- Role counts: `{"utility_or_unclassified": 61, "analysis": 110, "product_or_visualization_build": 72, "acquisition": 8, "QA_or_discovery": 46, "maintenance_or_documentation": 13, "visualization": 23, "preprocessing": 2, "test_or_probe": 3}`.
- Scripts with no static path references: **79**. Encoding warnings are listed in `catalog/script_role_inventory.csv`; do not execute an unreferenced repair/patch script merely because it exists.

See `catalog/script_role_inventory.csv`. Naming-based roles are preliminary. Scripts with no path references may use shared helpers, config files, environment variables, or be old experiments; they are not safe to archive solely on this result.

## Confirmed structural risks

1. `outputs/reports/` is a mixed collection: primary analysis tables, QA reports, intermediate diagnostics, test-generated files and publication/report artifacts share one directory. Separate by product family and purpose only after reference mapping.
2. Several output directory references are broad (for example `outputs/reports` or `outputs/figures`) and do not identify a unique builder.
3. Multiple scripts reference the same products. Some are downstream readers or QA scripts, not competing builders. Read/write inspection is required before naming a canonical producer.
4. Web assets are duplicated/distributed separately from output products. A build manifest should identify source product ID, destination, hash and page consumers.
5. The MODIS LST raw staging folders contain no source granules; derived products must not be presented as if their raw input package is archived in this repository.

## Migration decision

No data movement is recommended yet. The safe next action is a targeted read/write scan of the highest-value product families (national metrics, governorate metrics, drought/event products, LST and 2024–25 hotspot products), then establish producer → product → consumer manifests. Only after these are verified should physical folder consolidation begin.
