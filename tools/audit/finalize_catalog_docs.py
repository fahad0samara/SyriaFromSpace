from pathlib import Path
import json,csv,re,datetime,collections
R=Path.cwd(); now=datetime.datetime.now(datetime.timezone.utc).isoformat(); s=json.loads((R/'catalog/inventory_summary.json').read_text(encoding='utf-8')); web=json.loads((R/'catalog/web_reference_resolution_summary.json').read_text(encoding='utf-8')); script_refs=list(csv.DictReader((R/'catalog/script_data_links.csv').open(encoding='utf-8-sig'))); datasets=list(csv.DictReader((R/'catalog/datasets.csv').open(encoding='utf-8-sig')))
# Correct provenance blocks for known sources
updates={
'data/external/hotosm_syria_populated_places_2026':'''## Dataset provenance (verified from local STAC item)\n\n- Provider: OpenStreetMap contributors; Geofabrik Syria extract.\n- Product: HOT/OpenStreetMap populated places, STAC item `hotosm_syr_populated_places-osm`, snapshot `2026-12-01`, OEX version `0.4.36`.\n- Coverage / geometry: Syria populated places; EPSG:4326; 30,264 features (21,103 polygons, 9,133 points, 27 multipolygons, 1 line).\n- License: Open Database License ODbL-1.0. Attribute OpenStreetMap contributors and observe share-alike obligations.\n- Metadata: `metadata.json`; archive: `hotosm_syr_populated_places_osm_gpkg.zip`; data: `populated_places.gpkg`.\n- Keep separate from the HDX humanitarian locations spreadsheet; they are not interchangeable.\n''',
'data/external/nasa_power_merra2_monthly_syria':'''## Dataset provenance (verified from local API response headers)\n\n- Provider/API: NASA POWER Monthly and Annual API v2.10.1.\n- Underlying source: MERRA-2.\n- Parameter: `PRECTOTCORR` (corrected precipitation), units mm/day.\n- Period in response header: 2001-01-01 to 2025-12-31; time standard LST.\n- Local files: 76 point JSON responses named by latitude/longitude; sample metadata in each file's `header`, `parameters`, and `geometry`.\n- Interpretation: gridded/model-derived climate product, not local station observations or ground truth.\n- Exact API query parameters and license/attribution still need to be recorded in a dedicated acquisition manifest.\n''',
'data/external/copernicus_dem_glo30_extremes':'''## Dataset provenance (verified from tile manifest)\n\n- Product: Copernicus DEM GLO-30, public AWS COG tiles.\n- Coverage: four selected 1-degree tiles used for terrain context around investigated locations; this is not a complete national DEM.\n- Exact filenames, byte sizes, SHA-256 and source URLs: `outputs/reports/copernicus_dem_extreme_pixel_tile_manifest.csv`.\n- Do not generalize the selected-tile coverage to all Syria. Preserve upstream attribution and terms for redistribution.\n''',
'data/external/chirps_v3_daily_rnl_syria':'''## Dataset provenance (verified and reconciled)

- Provider: Climate Hazards Center, UCSB; distributed via WFP Humanitarian Data Cube / Source Cooperative.
- Product: CHIRPS v3.0 daily RNL final; daily timing is ERA5-based disaggregation of pentadal totals.
- Collection: `https://data.source.coop/wfp/chirps-rnl-daily/collection.geoparquet`; DOI `10.15780/G2JQ0P`; license CC BY 4.0 as recorded in collection metadata.
- Coverage: 2001-10-01 through 2025-04-30; 24 October-April wet seasons (2001-02 through 2024-25); 5,094 complete daily slices; 7,428 cells; 0.05 degree; EPSG:4326. May-September gaps are intentional.
- Canonical production source: this folder. See `docs/CHIRPS_DAILY_RNL_PACKAGE_RECONCILIATION.md`.
- Daily timing is not independent daily gauge observation or daily gauge validation.
''',
'data/external/chirps_v3_daily_rnl_syria_pilot':'''## Dataset provenance (test-only subset; reconciled)

- Provider/product: CHIRPS v3 daily RNL final, Climate Hazards Center / Source Cooperative.
- This folder is not a production source. It contains 3 valid dates (2001-10-01 to 2001-10-03); its 212-row array has 209 NoData rows.
- The three valid array slices match the canonical production array exactly. `grid_cells.csv` and `collection.geoparquet` are byte-identical copies of the canonical files.
- Use `data/external/chirps_v3_daily_rnl_syria/` for production analysis. Keep this pilot for reproducibility until a separately approved cleanup.
- Reconciliation: `docs/CHIRPS_DAILY_RNL_PACKAGE_RECONCILIATION.md`.
'''}
for folder,block in updates.items():
 p=R/folder/'README.md'
 if p.exists():
  t=p.read_text(encoding='utf-8',errors='replace')
  if '## Dataset provenance' in t: t=t.split('## Dataset provenance')[0]
  p.write_text(t.rstrip()+'\n\n'+block,encoding='utf-8')
# Append source notes once
p=R/'docs'/'DATA_SOURCES.md'; t=p.read_text(encoding='utf-8',errors='replace')
if '## HOT / OpenStreetMap populated places' not in t:
 t += '''\n\n## HOT / OpenStreetMap populated places (2026 snapshot)\n- Provider: OpenStreetMap contributors; source extract identified in the local STAC metadata as Geofabrik Syria 2026-12-01.\n- Product: `hotosm_syr_populated_places-osm`, OEX version 0.4.36; 30,264 features; EPSG:4326.\n- License: Open Database License ODbL-1.0; attribution and share-alike obligations apply. License link: https://opendatacommons.org/licenses/odbl/1-0/.\n- Local files: `data/external/hotosm_syria_populated_places_2026/metadata.json`, `populated_places.gpkg`, and source archive ZIP.\n- Keep this dataset separate from OCHA/HDX humanitarian locations. The two datasets have different provenance and purpose.\n\n## HDX humanitarian locations (2020 file)\n- Local file: `data/external/hdx_syria_populated_places/syr_humanitarian_locations_20200816.xlsx`.\n- The filename indicates an August 2020 snapshot, but the upstream producer, original dataset URL, version and license have not yet been confirmed from a source manifest.\n- **Provenance incomplete:** do not redistribute or merge this file until its source record and terms are verified.\n\n## NASA POWER / MERRA-2 monthly point responses\n- API: NASA POWER Monthly and Annual API v2.10.1; underlying source listed in responses as MERRA2.\n- Parameter: `PRECTOTCORR` (corrected precipitation), mm/day; local response headers cover 2001-01-01 through 2025-12-31 in LST.\n- Local subset: 76 coordinate-named JSON responses under `data/external/nasa_power_merra2_monthly_syria/`.\n- These are gridded/model-derived data, not station observations. The exact API request parameters and license/attribution should be captured in an acquisition manifest before formal publication.\n\n## Copernicus DEM GLO-30 selected tiles\n- Product: Copernicus DEM GLO-30 public AWS COG tiles.\n- Four selected tiles are used for terrain context around investigated locations; they do not constitute complete Syrian national coverage.\n- Filenames, source URLs and local SHA-256 values: `outputs/reports/copernicus_dem_extreme_pixel_tile_manifest.csv`.\n- Preserve Copernicus attribution and terms; do not treat this subset as a national DEM.\n'''
 p.write_text(t,encoding='utf-8')
# Refresh README counts and links
p=R/'README.md'; t=p.read_text(encoding='utf-8')
t=re.sub(r'\*\*\d[\d,]* files\*\*, [\d.]+ GiB total, SHA-256 calculated for each inventoried file\. Exact duplicate analysis found \*\*\d+ identical-content groups\*\* \(\d+ file instances\)\.',f"**{s['files']:,} files**, {s['total_bytes']/1024**3:.2f} GiB total, SHA-256 calculated for each inventoried file. Exact duplicate analysis found **{s['exact_duplicate_groups']} identical-content groups** ({s['files_in_exact_duplicate_groups']} file instances).",t)
t=re.sub(r'(See `catalog/inventory_summary.json` and `catalog/file_inventory.csv`\.)(?: Web asset reference QA: `catalog/web_reference_resolution_summary\.json`\.)*', r'\1 Web asset reference QA: `catalog/web_reference_resolution_summary.json` and deployment lineage: `catalog/web_asset_build_manifest.csv`.', t)
p.write_text(t,encoding='utf-8')

# Refresh status stats
p=R/'docs'/'STATUS.md'; t=p.read_text(encoding='utf-8-sig')
t=re.sub(r'Files inventoried: \*\*[\d,]+\*\*', f"Files inventoried: **{s['files']:,}**", t)
t=re.sub(r'Total inventoried size: \*\*[\d.]+ GiB\*\*', f"Total inventoried size: **{s['total_bytes']/1024**3:.2f} GiB**", t)
t=re.sub(r'Exact duplicate groups: \*\*\d+\*\* \(\d+ file instances\)', f"Exact duplicate groups: **{s['exact_duplicate_groups']}** ({s['files_in_exact_duplicate_groups']} file instances)", t)
t=re.sub(r'^# Syria From Space.*project status$', '# Syria From Space - project status', t, count=1, flags=re.M)
t=re.sub(r'Dataset-folder records: \*\*\d+\*\*', f"Dataset-folder records: **{s.get('dataset_folder_records',0)}**", t)
lineage=json.loads((R/'catalog'/'lineage_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'lineage_summary.json').exists() else {}
graph=json.loads((R/'catalog'/'dataset_processing_graph_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'dataset_processing_graph_summary.json').exists() else {}
prod=json.loads((R/'catalog'/'products_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'products_summary.json').exists() else {}
source_details=json.loads((R/'catalog'/'dataset_source_details_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'dataset_source_details_summary.json').exists() else {}
encoding=json.loads((R/'catalog'/'text_encoding_audit_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'text_encoding_audit_summary.json').exists() else {}
asset_build=list(csv.DictReader((R/'catalog'/'web_asset_build_manifest.csv').open(encoding='utf-8-sig'))) if (R/'catalog'/'web_asset_build_manifest.csv').exists() else []
asset_status=collections.Counter(x['status'] for x in asset_build)
empty_folder_rows=list(csv.DictReader((R/'catalog'/'empty_data_folders.csv').open(encoding='utf-8-sig'))) if (R/'catalog'/'empty_data_folders.csv').exists() else []
web_assets=list(csv.DictReader((R/'catalog'/'web_asset_manifest.csv').open(encoding='utf-8-sig'))) if (R/'catalog'/'web_asset_manifest.csv').exists() else []
missing_docs=len({x.get('data-document','') for page in (R/'web').glob('*.html') for x in re.finditer(r'data-document="([^"]+)"',page.read_text(encoding='utf-8',errors='ignore'))})
start=t.find('Detailed artifacts:')
end=t.find('\\n**Important:**',start)
if start>=0:
 block=f'''Detailed artifacts:
- `catalog/file_inventory.csv` - file-level inventory and SHA-256.
- `catalog/inventory_summary.json` - scan date, area counts and exclusions.
- `catalog/datasets.csv` - dataset-family registry, source and provenance status.
- `catalog/dataset_source_details.csv` - source URL/DOI, license/terms, product version, coverage, resolution, CRS and cadence for {source_details.get('dataset_families',0)} dataset families.
- `catalog/dataset_source_details_summary.json` - source metadata completeness; {source_details.get('families_without_source_url',0)} family lacks a recorded upstream URL.
- `catalog/empty_data_folders.csv` - {len(empty_folder_rows)} empty/manifest-only data folders; these are not active local data inputs.
- `catalog/text_encoding_audit.csv` - {encoding.get('text_files_scanned',0)} Markdown/Python files scanned; {encoding.get('non_utf8_or_anomalous',0)} encoding exceptions flagged, without automatic modification.
- `catalog/data_file_provenance.csv` - provider/source/license mapping for {graph.get('data_files',0)} data files.
- `catalog/dataset_processing_graph.csv` - {graph.get('dataset_processing_graph_rows',0)} dataset-to-script-to-output candidate links.
- `catalog/products.csv` - central index of {prod.get('products',0)} processed/output files, with explicit uncertainty fields.
- `catalog/product_script_lineage.csv` - product-to-script candidate links; {lineage.get('product_files_with_direct_builder_candidates',0)} direct references, {lineage.get('product_files_directory_only',0)} directory-only, {lineage.get('product_files_unmapped',0)} unmapped.
- `catalog/web_asset_manifest.csv` - {lineage.get('unique_web_assets',0)} unique page data/media assets; {lineage.get('unique_assets_with_exact_hash_source_match',0)} have exact SHA-256 matches to output candidates.
- `catalog/web_asset_build_manifest.csv` - {len(asset_build)} canonical-product to web-delivery mappings; statuses: {dict(asset_status)}.
- `catalog/exact_duplicate_groups.json` - identical-content groups; not a deletion list.
- `catalog/script_data_links.csv` - {len(script_refs)} static code path references; {sum(x['exists'].lower()=='false' for x in script_refs)} unresolved as written.
- `catalog/web_reference_resolution.csv` - {web['references']} local page references checked; {web['missing']} unresolved after the web-asset repair. Local Markdown references remain in web/ when the report is part of the site; docs-only references link to tracked repository documents.
- Detailed reports: `docs/REORGANIZATION_AUDIT_2026-12-14.md`, `docs/DATA_PRODUCT_LINEAGE_AUDIT_2026-12-14.md`, `docs/DATASET_TO_PRODUCT_TRACEABILITY_2026-12-14.md`, `docs/WEB_ASSET_RECONCILIATION_2026-12-14.md`, `docs/CHIRPS_DAILY_RNL_PACKAGE_RECONCILIATION.md`.
'''
 t=t[:start]+block+t[end:]
t=t.replace('2. CHIRPS daily RNL main and pilot directories are distinct source/processing tracks; do not merge until manifests, dates, grids and checksums are reconciled.', '2. CHIRPS daily RNL package reconciliation is complete: the main folder is canonical; pilot is a three-day test subset with 209 NoData rows. Keep pilot test-only; do not use it in production.')
t=t.replace('1. Complete dataset provenance and exact source -> script -> product lineage.', '1. Complete product-level metadata (units, temporal definition, CRS/grid, QA and limitations) for the 725 indexed products; the current script/source links remain candidates where writer direction is unverified.')
t=t.replace('2. Resolve canonical vs pilot/divergent datasets and web distribution copies.', '2. Preserve the numeric-equivalence checks for the 11 CHIRPS event CSV delivery copies; do not allow future material differences to be overwritten automatically.')
t=t.replace('3. Map each HTML page to its JS/CSS/data assets and classify pages for eventual consolidation into the unified portal.', '3. Complete the six missing methodology notes and continue source-level provenance checks for the seven incomplete dataset families.')
p.write_text(t.rstrip()+'\n',encoding='utf-8')
# Complete catalog guide: source details must always be listed in the canonical index.
lineage=json.loads((R/'catalog'/'lineage_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'lineage_summary.json').exists() else {}
graph=json.loads((R/'catalog'/'dataset_processing_graph_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'dataset_processing_graph_summary.json').exists() else {}
prod=json.loads((R/'catalog'/'products_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'products_summary.json').exists() else {}
source_details=json.loads((R/'catalog'/'dataset_source_details_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'dataset_source_details_summary.json').exists() else {}
encoding=json.loads((R/'catalog'/'text_encoding_audit_summary.json').read_text(encoding='utf-8')) if (R/'catalog'/'text_encoding_audit_summary.json').exists() else {}
p=R/'catalog'/'README.md'
p.write_text(f'''# Central project catalog

Start here before touching data or building a new map.

## Source data and repository inventory

- `datasets.csv`: dataset-family registry with canonical path, provider, product role, provenance references, confidence/status and file counts.
- `dataset_source_details.csv`: source URL/DOI, license/terms, version, temporal coverage, spatial resolution, CRS and cadence for {source_details.get('dataset_families',0)} dataset families. Unknowns remain explicit.
- `dataset_source_details_summary.json`: completeness counters; {source_details.get('families_without_source_url',0)} family lacks a recorded upstream URL.
- `empty_data_folders.csv`: {len(empty_folder_rows)} empty/manifest-only data folders; script references are flagged as legacy/inactive candidates.
- `text_encoding_audit.csv` and `text_encoding_audit_summary.json`: {encoding.get('text_files_scanned',0)} text files scanned; {encoding.get('non_utf8_or_anomalous',0)} non-UTF-8 or anomalous files flagged, not modified.
- `file_inventory.csv`: current file-level inventory with size, timestamp and SHA-256. It excludes Git internals, virtual environments and caches.
- `inventory_summary.json`: scan date, area counts and exclusions.
- `data_file_provenance.csv`: provider, source URL/DOI, license/terms and registry mapping for {graph.get('data_files',0)} non-documentation data files.
- `exact_duplicate_groups.json`: exact SHA-256 matches. This is not a deletion list.

## Code, processing and product lineage

- `script_data_links.csv`: {len(script_refs)} static path references found in Python, JS, HTML, CSS and PowerShell; {sum(x['exists'].lower()=='false' for x in script_refs)} unresolved as written.
- `dataset_processing_graph.csv`: {graph.get('dataset_processing_graph_rows',0)} candidate dataset -> script -> output-reference links. Candidate links are not proof of write direction.
- `dataset_processing_graph_summary.json`: source families with script links and those still unlinked.
- `product_script_lineage.csv`: {lineage.get('product_file_count',0)} files under outputs/ and data/processed/; {lineage.get('product_files_with_direct_builder_candidates',0)} direct script references, {lineage.get('product_files_directory_only',0)} directory-only, {lineage.get('product_files_unmapped',0)} unmapped.
- `products.csv`: central product index for {prod.get('products',0)} processed/output files, with theme/time/geography hints and explicit unknown metadata fields.
- `products_summary.json`: product theme/geography classification counts.

## Web portal assets and page consumers

- `web_page_data_links.csv`: local references extracted from each top-level HTML page.
- `web_reference_resolution.csv` and `web_reference_resolution_summary.json`: {web['references']} local references checked; {web['missing']} do not resolve from the web folder. Some are documentation links that exist in docs/; missing assets are not assumed safe to delete.
- `web_asset_manifest.csv`: {lineage.get('unique_web_assets',0)} unique page data/media assets; {lineage.get('unique_assets_with_exact_hash_source_match',0)} have exact SHA-256 matches to output candidates.
- `web_asset_build_manifest.csv`: {len(asset_build)} canonical-product to web-delivery mappings; statuses: {dict(asset_status)}.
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
''',encoding='utf-8')
# summary resolution metrics
s['web_reference_count']=web['references']; s['web_reference_missing_count']=web['missing']; s['web_document_links_exist_under_docs']=sum(len(re.findall(r'https://github.com/fahad0samara/SyriaFromSpace/blob/main/docs/[^\" ]+\.md',page.read_text(encoding='utf-8',errors='ignore'))) for page in (R/'web').glob('*.html')); s['script_data_references']=len(script_refs); s['script_data_references_unresolved']=sum(x['exists'].lower()=='false' for x in script_refs); s['dataset_registry_rows']=len(datasets); s['generated_utc']=now
(R/'catalog'/'inventory_summary.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'files':s['files'],'size_gib':round(s['total_bytes']/1024**3,2),'duplicate_groups':s['exact_duplicate_groups'],'datasets':s['dataset_registry_rows'],'web_refs':web['references'],'missing_web_refs':web['missing']},ensure_ascii=False))
