# Web asset source reconciliation — 2026-12-14

Unique web data/media assets: **228**. Exact SHA-256 matches to an output/processed candidate: **72**. Assets with a same-basename source candidate: **79**. Missing web assets: **0**. Present assets requiring source review because hashes differ: **7**. Present assets without same-basename output candidates: **149**.

See `catalog/web_asset_manifest.csv` for one row per unique asset and its consuming pages. `catalog/web_asset_source_candidates.csv` retains page-level references.

## Decision

- Exact hash matches are byte-identical distribution copies; the canonical source candidate is recorded. Keep the web copy until the static-site build is changed to regenerate it automatically.
- Same-basename but different-hash candidates are not safe to replace; compare schema, transformations, and expected page fields.
- Missing assets with source candidates need a page-path/build repair after confirming the candidate is the correct product.
- Missing assets without candidates require checking for obsolete links, removed assets, or externally hosted references.
- Present web assets with no same-basename output candidate may be web-native assets or products whose canonical source is elsewhere; do not treat them as orphans without further inspection.

No web assets were copied, moved, replaced, or deleted in this audit.
