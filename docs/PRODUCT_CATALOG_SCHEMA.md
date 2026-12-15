# Product catalog schema and usage

`catalog/products.csv` is the central index of files under `outputs/` and `data/processed/`. It does not move or duplicate any products.

## Fields

- `product_id`: stable ID derived from the relative path.
- `product_path`: current physical path; this remains authoritative until a reviewed migration.
- `theme_candidate`, `time_candidate`, `geography_candidate`: filename-based classification hints only. Verify against product metadata before scientific use.
- `unit`: deliberately left unregistered until the product schema/method is inspected.
- `lifecycle_status`: identifies current validation products, deprecated outputs, atlas products or items needing review.
- `source_link_basis`: records whether a source link comes from metadata or static script references.
- `source_dataset_candidates`: source datasets connected through scripts with direct file-path references. Candidate linkage is not proof of producer direction.
- `script_reference_candidates`: scripts that statically reference the exact product path. Inspect read/write calls before designating a builder.
- `web_consumer_pages`: pages whose asset manifest points to a same-basename source candidate.
- `exact_hash_web_consumer_pages`: pages where the web copy and candidate output have identical SHA-256.
- `sha256`, `size_bytes`: current content identity.
- `lineage_status`, `metadata_status`, `classification_confidence`: explicit uncertainty markers.

## Rules

1. A filename-derived theme/time/geography is a hint, not a scientific definition.
2. Do not compare products until unit, temporal definition, grid/CRS, baseline and QA status are explicit.
3. Do not move a product based only on its theme candidate. Update scripts, tests and web consumers in a reversible migration.
4. Every newly created product should be added to this catalog by rerunning `tools/audit/run_audit.ps1`.
