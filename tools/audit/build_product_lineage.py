from pathlib import Path
import csv,json,collections,re,datetime,hashlib,os
R=Path.cwd(); cat=R/'catalog'
read=lambda f:list(csv.DictReader((cat/f).open(encoding='utf-8-sig',newline='')))
inv=read('file_inventory.csv'); links=read('script_data_links.csv'); pages=read('web_page_data_links.csv'); webrefs=read('web_reference_resolution.csv')
files={x['path'].replace('\\','/').lower():x for x in inv}
bybase=collections.defaultdict(list)
for x in inv: bybase[Path(x['path']).name.lower()].append(x['path'])
refs=collections.defaultdict(list)
for x in links:
 p=x['referenced_path'].replace('\\','/').strip('./').lower()
 refs[p].append(x['code_file'])

# Read/write intent is heuristic, based on API calls present in each candidate script.
writer_tokens=['to_csv(','to_file(','to_parquet(','to_excel(','savefig(','write_text(','write_bytes(','json.dump(','np.save(','np.savez(','shutil.copy','copy2(','rasterio.open(','fiona.open(','write(','writestr(']
reader_tokens=['read_csv(','read_parquet(','read_excel(','read_file(','json.load(','np.load(','rasterio.open(','open(','read_text(','read_bytes(']
script_text={}
for sp in (R/'src').glob('*.py'):
 try: script_text['src/'+sp.name]=sp.read_text(encoding='utf-8',errors='ignore').lower()
 except Exception: script_text['src/'+sp.name]=''
def intent(script):
 text=script_text.get(script,'')
 wr=[z for z in writer_tokens if z in text]; rd=[z for z in reader_tokens if z in text]
 if wr and rd: role='mixed read/write API present'
 elif wr: role='write API present (candidate producer)'
 elif rd: role='read API present (candidate consumer)'
 else: role='no recognized read/write API'
 return role,', '.join(wr),', '.join(rd)
# Product file -> scripts: distinguish explicit file reference and directory-level references
products=[]
for x in inv:
 p=x['path'].replace('\\','/'); low=p.lower()
 if not low.startswith(('outputs/','data/processed/')) or low.startswith('outputs/work/') or Path(p).suffix.lower() in {'.md'} or Path(p).name.lower()=='.gitkeep': continue
 direct=sorted(set(refs.get(low,[])))
 directory=[]
 parts=low.split('/')[:-1]
 for i in range(1,len(parts)+1):
  directory += refs.get('/'.join(parts[:i]),[])
 directory=sorted(set(directory)-set(direct))
 products.append({'product_path':p,'area':p.split('/')[0],'extension':Path(p).suffix.lower(),'size_bytes':int(x['size_bytes']),'sha256':x['sha256'],'direct_builder_candidates':direct,'directory_reference_candidates':directory,'direct_script_intents':{s:intent(s)[0] for s in direct},'directory_script_write_candidates':[s for s in directory if intent(s)[0].startswith('write API') or intent(s)[0].startswith('mixed')],'lineage_status':'direct file reference' if direct else ('directory reference only' if directory else 'no static script reference'),'confidence':'medium' if direct else ('low' if directory else 'unmapped')})
with (cat/'product_script_lineage.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(products[0])); w.writeheader();
 for x in products: w.writerow({**x,'direct_builder_candidates':' | '.join(x['direct_builder_candidates']),'directory_reference_candidates':' | '.join(x['directory_reference_candidates']),'direct_script_intents':json.dumps(x['direct_script_intents'],ensure_ascii=False),'directory_script_write_candidates':' | '.join(x['directory_script_write_candidates'])})
# Page -> local asset -> candidate canonical product by basename
webmap=[]
asset_exts={'.csv','.json','.geojson','.gpkg','.tif','.tiff','.png','.jpg','.jpeg','.webp','.gif','.pdf','.parquet','.npy','.npz','.zip'}
for x in webrefs:
 ref=x['reference']; ext=Path(ref).suffix.lower()
 if ext not in asset_exts: continue
 candidates=bybase.get(Path(ref).name.lower(),[])
 output_candidates=[p for p in candidates if p.lower().startswith(('outputs/','data/processed/')) and not p.lower().startswith('outputs/work/')]
 web_path=x['resolved_path'].replace('\\','/').lower(); web_rec=files.get(web_path); candidate_rows=[files.get(p.lower()) for p in output_candidates]; candidate_rows=[z for z in candidate_rows if z]; exact_candidates=[z['path'] for z in candidate_rows if web_rec and z['sha256']==web_rec['sha256']]; size_candidates=[z['path'] for z in candidate_rows if web_rec and z['size_bytes']==web_rec['size_bytes']]; webmap.append({'page':x['page'],'reference':ref,'resolved_path':x['resolved_path'],'exists_in_web':x['exists'],'web_sha256':web_rec['sha256'] if web_rec else '', 'web_size_bytes':web_rec['size_bytes'] if web_rec else '', 'same_basename_canonical_candidates':' | '.join(output_candidates),'candidate_count':len(output_candidates),'exact_hash_source_matches':' | '.join(exact_candidates),'exact_hash_match_count':len(exact_candidates),'same_size_source_candidates':' | '.join(size_candidates),'status':'present web copy; exact source hash match' if exact_candidates else ('present web copy; candidate source needs provenance' if x['exists']=='True' and output_candidates else ('missing web asset; candidate source found' if x['exists']!='True' and output_candidates else ('present without source mapping' if x['exists']=='True' else 'missing; no same-name candidate')))})
with (cat/'web_asset_source_candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(webmap[0])); w.writeheader(); w.writerows(webmap)
# Deduplicated web asset manifest: one row per resolved asset path, with all page consumers.
asset_groups=collections.defaultdict(list)
for x in webmap: asset_groups[x['resolved_path'].replace('\\','/').lower()].append(x)
asset_manifest=[]
for path,rows in sorted(asset_groups.items()):
 first=rows[0]; pages=sorted(set(z['page'] for z in rows)); refs=sorted(set(z['reference'] for z in rows)); candidates=sorted(set(c for z in rows for c in z['same_basename_canonical_candidates'].split(' | ') if c)); exact=sorted(set(c for z in rows for c in z['exact_hash_source_matches'].split(' | ') if c)); asset_manifest.append({'web_asset_path':first['resolved_path'],'reference_paths':' | '.join(refs),'consumer_pages':' | '.join(pages),'consumer_page_count':len(pages),'exists':first['exists_in_web'],'web_sha256':first['web_sha256'],'web_size_bytes':first['web_size_bytes'],'canonical_source_candidates':' | '.join(candidates),'exact_hash_source_matches':' | '.join(exact),'status':first['status']})
with (cat/'web_asset_manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(asset_manifest[0])); w.writeheader(); w.writerows(asset_manifest)
# Script classification based naming and whether any path references
scripts=sorted({x['code_file'] for x in links})
allpy=sorted([p.relative_to(R).as_posix() for p in (R/'src').glob('*.py')]+[p.relative_to(R).as_posix() for p in R.glob('*.py')])
script_rows=[]
for s in allpy:
 name=Path(s).name; refs_for=[x for x in links if x['code_file']==s]
 if name.startswith(('acquire_','download_','fetch_')): role='acquisition'
 elif name.startswith(('process_',)): role='preprocessing'
 elif name.startswith(('analyze_','compare_','detect_','bootstrap_')): role='analysis'
 elif name.startswith(('build_','render_','publish_')): role='product_or_visualization_build'
 elif name.startswith(('plot_','polish_')): role='visualization'
 elif name.startswith(('audit_','diagnose_','inspect_','inventory_','check_','stac_')): role='QA_or_discovery'
 elif name.startswith(('test_',)): role='test_or_probe'
 elif name.startswith(('patch_','update_','finalize_','mark_')): role='maintenance_or_documentation'
 else: role='utility_or_unclassified'
 path_obj=R/s; raw=path_obj.read_bytes()
 try: source=raw.decode('utf-8-sig'); encoding_status='utf-8'
 except UnicodeDecodeError: source=raw.decode('cp1252'); encoding_status='legacy non-UTF-8 (cp1252 fallback)'
 replacement_count=source.count('\ufffd')
 if replacement_count: encoding_status += '; contains U+FFFD replacement characters'
 script_rows.append({'script':s,'scope':'src' if s.startswith('src/') else 'repository root','role':role,'static_path_references':len(refs_for),'referenced_paths':' | '.join(sorted(set(x['referenced_path'] for x in refs_for))),'encoding_status':encoding_status,'replacement_char_count':replacement_count,'status':'has static path references' if refs_for else 'no static path references; inspect before archive'})
with (cat/'script_role_inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(script_rows[0])); w.writeheader(); w.writerows(script_rows)
# summary
status=collections.Counter(x['lineage_status'] for x in products); webstatus=collections.Counter(x['status'] for x in webmap); roles=collections.Counter(x['role'] for x in script_rows)
summary={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'product_file_count':len(products),'product_lineage_status':dict(status),'product_files_with_direct_builder_candidates':status.get('direct file reference',0),'product_files_directory_only':status.get('directory reference only',0),'product_files_unmapped':status.get('no static script reference',0),'web_asset_rows':len(webmap),'unique_web_assets':len(asset_manifest),'unique_assets_with_exact_hash_source_match':sum(bool(x['exact_hash_source_matches']) for x in asset_manifest),'unique_assets_with_source_candidate':sum(bool(x['canonical_source_candidates']) for x in asset_manifest),'web_asset_mapping_status':dict(webstatus),'web_assets_exact_hash_source_matches':sum(x['exact_hash_match_count']>0 for x in webmap),'web_assets_with_basename_candidates':sum(x['candidate_count']>0 for x in webmap),'web_assets_without_basename_candidates':sum(x['candidate_count']==0 for x in webmap),'python_scripts':len(script_rows),'src_python_scripts':sum(x['scope']=='src' for x in script_rows),'root_python_scripts':sum(x['scope']=='repository root' for x in script_rows),'scripts_with_encoding_warnings':sum(x['replacement_char_count']>0 or 'legacy non-UTF-8' in x['encoding_status'] for x in script_rows),'script_role_counts':dict(roles),'scripts_without_static_path_references':sum(x['static_path_references']==0 for x in script_rows)}
(cat/'lineage_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
# Human report
report=f'''# Data-product lineage audit — 2026-12-14\n\n## Scope and method\n\nThis pass links every inventoried file under `outputs/` and `data/processed/` to static path references in Python source, maps web page assets to same-basename candidate products, and classifies every top-level `src/*.py` script by its filename role and detected path references. It is static analysis: dynamically assembled paths, imports, runtime behavior and actual execution history are not fully inferred. A directory reference is not treated as proof that a script created every file in that directory.\n\n## Product lineage results\n\n- Product/output files assessed: **{len(products)}**.\n- Exact file-path references to candidate builders: **{status.get('direct file reference',0)}**.\n- Directory-level references only: **{status.get('directory reference only',0)}**.\n- No static script reference found: **{status.get('no static script reference',0)}**.\n\nSee `catalog/product_script_lineage.csv`. Direct references are candidate builders/consumers, not automatically a unique producer: some scripts only read a file. The CSV now records read/write API hints and directory-level scripts with write-capable APIs; these are still heuristic candidates and require inspection of the exact call and runtime parameters. Directory-only matches remain lower-confidence.\n\n## Web distribution and source candidates\n\n- Page-level web data/media asset references assessed: **{len(webmap)}**.\n- Unique web data/media assets: **{len(asset_manifest)}**; **{sum(bool(x['exact_hash_source_matches']) for x in asset_manifest)}** have an exact-hash source match.\n- Status counts: `{json.dumps(dict(webstatus),ensure_ascii=False)}`.\n\nSee `catalog/web_asset_source_candidates.csv`. A same-basename match is only a candidate, not proof of equivalence. The CSV now records exact SHA-256 matches separately; only those are byte-identical copies. Different hashes require schema/visual review before redirecting a page to a canonical source.\n\n## Script inventory\n\n- Python scripts indexed (top-level `src/` plus repository-root scripts): **{len(script_rows)}** ({summary['src_python_scripts']} in `src/`, {summary['root_python_scripts']} at repository root).\n- Role counts: `{json.dumps(dict(roles),ensure_ascii=False)}`.\n- Scripts with no static path references: **{summary['scripts_without_static_path_references']}**. Encoding warnings are listed in `catalog/script_role_inventory.csv`; do not execute an unreferenced repair/patch script merely because it exists.\n\nSee `catalog/script_role_inventory.csv`. Naming-based roles are preliminary. Scripts with no path references may use shared helpers, config files, environment variables, or be old experiments; they are not safe to archive solely on this result.\n\n## Confirmed structural risks\n\n1. `outputs/reports/` is a mixed collection: primary analysis tables, QA reports, intermediate diagnostics, test-generated files and publication/report artifacts share one directory. Separate by product family and purpose only after reference mapping.\n2. Several output directory references are broad (for example `outputs/reports` or `outputs/figures`) and do not identify a unique builder.\n3. Multiple scripts reference the same products. Some are downstream readers or QA scripts, not competing builders. Read/write inspection is required before naming a canonical producer.\n4. Web assets are duplicated/distributed separately from output products. A build manifest should identify source product ID, destination, hash and page consumers.\n5. The MODIS LST raw staging folders contain no source granules; derived products must not be presented as if their raw input package is archived in this repository.\n\n## Migration decision\n\nNo data movement is recommended yet. The safe next action is a targeted read/write scan of the highest-value product families (national metrics, governorate metrics, drought/event products, LST and 2024–25 hotspot products), then establish producer → product → consumer manifests. Only after these are verified should physical folder consolidation begin.\n'''
(R/'docs'/'DATA_PRODUCT_LINEAGE_AUDIT_2026-12-14.md').write_text(report,encoding='utf-8')
# Web distribution reconciliation report.
manifest=asset_manifest; exact=sum(bool(x['exact_hash_source_matches']) for x in manifest); cand=sum(bool(x['canonical_source_candidates']) for x in manifest); missing=sum(x['exists']=='False' for x in manifest); review=sum(x['exists']=='True' and bool(x['canonical_source_candidates']) and not x['exact_hash_source_matches'] for x in manifest); native=sum(x['exists']=='True' and not x['canonical_source_candidates'] for x in manifest)
web_report=f'''# Web asset source reconciliation — 2026-12-14\n\nUnique web data/media assets: **{len(manifest)}**. Exact SHA-256 matches to an output/processed candidate: **{exact}**. Assets with a same-basename source candidate: **{cand}**. Missing web assets: **{missing}**. Present assets requiring source review because hashes differ: **{review}**. Present assets without same-basename output candidates: **{native}**.\n\nSee `catalog/web_asset_manifest.csv` for one row per unique asset and its consuming pages. `catalog/web_asset_source_candidates.csv` retains page-level references.\n\n## Decision\n\n- Exact hash matches are byte-identical distribution copies; the canonical source candidate is recorded. Keep the web copy until the static-site build is changed to regenerate it automatically.\n- Same-basename but different-hash candidates are not safe to replace; compare schema, transformations, and expected page fields.\n- Missing assets with source candidates need a page-path/build repair after confirming the candidate is the correct product.\n- Missing assets without candidates require checking for obsolete links, removed assets, or externally hosted references.\n- Present web assets with no same-basename output candidate may be web-native assets or products whose canonical source is elsewhere; do not treat them as orphans without further inspection.\n\nNo web assets were copied, moved, replaced, or deleted in this audit.\n'''
(R/'docs'/'WEB_ASSET_RECONCILIATION_2026-12-14.md').write_text(web_report,encoding='utf-8')
# catalog readme append
p=cat/'README.md'; t=p.read_text(encoding='utf-8')
if 'product_script_lineage.csv' not in t:
 t += """
## Product lineage files

- `product_script_lineage.csv`: output/processed files with direct and directory-level script references.
- `web_asset_source_candidates.csv`: page data/media asset references, same-basename candidates, and exact SHA-256 source matches.
- `web_asset_manifest.csv`: one row per unique web asset, with all page consumers and its candidate canonical source.
- `script_role_inventory.csv`: preliminary role classification of top-level Python scripts.
- `lineage_summary.json`: counts and status summary.
- Detailed interpretation: `docs/DATA_PRODUCT_LINEAGE_AUDIT_2026-12-14.md`.
"""
p.write_text(t,encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
