# Web assets

This directory contains static-site delivery assets consumed by pages under `web/`. It is not the authoritative store for analytical source data or derived products.

## Source-of-truth rule

- Analytical products should be maintained in their canonical locations under `outputs/` (or `data/processed/` where the product registry identifies that as canonical).
- A file copied here solely because a static page fetches it is a deployment artifact. Its source path, SHA-256, size and copy status are recorded in `catalog/web_asset_build_manifest.csv`.
- Do not edit a deployment copy by hand. Update the canonical product or its builder, then regenerate the web asset.
- The deployment builder only copies a missing target when exactly one same-basename candidate exists under `outputs/` or `data/processed/`. Existing targets are never overwritten except for the 13 explicitly approved CSV refreshes: two governorate anomaly files after schema/row checks and eleven CHIRPS event files after numeric-equivalence checks. Ambiguous or different-content candidates remain flagged.

## Rebuild

Run from the repository root:

```powershell
python tools/audit/build_web_asset_deployment.py
```
