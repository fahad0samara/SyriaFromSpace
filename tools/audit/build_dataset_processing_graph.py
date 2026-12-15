from pathlib import Path
import csv,json,collections,datetime
R=Path.cwd(); C=R/'catalog'
read=lambda f:list(csv.DictReader((C/f).open(encoding='utf-8-sig',newline='')))
datasets=read('datasets.csv'); inv=read('file_inventory.csv'); links=read('script_data_links.csv'); details=read('dataset_source_details.csv'); detail_by_path={x['canonical_location']:x for x in details}
# File-level data provenance: every file in data gets the closest registered dataset family.
roots=sorted([(x['canonical_location'].replace('\\','/').rstrip('/'),x) for x in datasets],key=lambda z:len(z[0]),reverse=True)
data_rows=[]
for f in inv:
 p=f['path'].replace('\\','/'); low=p.lower()
 if not low.startswith('data/'): continue
 if Path(p).suffix.lower()=='.md' or Path(p).name.lower()=='.gitkeep': continue
 match=next(((root,d) for root,d in roots if low==root.lower() or low.startswith(root.lower()+'/')),None)
 if match:
  root,d=match; did=d['dataset_id']; provider=d['provider']; status=d['provenance_status']; product=d['dataset_product_and_role']; sd=detail_by_path.get(root,{})
 else:
  did='UNREGISTERED'; provider='UNREGISTERED'; status='no dataset registry entry'; product='Needs source identification and catalog registration.'; sd={}
 data_rows.append({'file_path':p,'dataset_id':did,'dataset_root':root if match else '', 'provider':provider,'dataset_product_and_role':product,'provenance_status':status,'source_url_or_doi':sd.get('source_url_or_doi','not registered'),'license_or_terms':sd.get('license_or_terms','not registered'),'source_product_version':sd.get('source_product_version','not registered'),'temporal_coverage':sd.get('temporal_coverage','not registered'),'spatial_resolution':sd.get('spatial_resolution','not registered'),'crs':sd.get('crs','not registered'),'cadence':sd.get('cadence','not registered'),'source_details_status':sd.get('source_details_status','not registered'),'size_bytes':f['size_bytes'],'sha256':f['sha256']})
with (C/'data_file_provenance.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(data_rows[0])); w.writeheader(); w.writerows(data_rows)
# Dataset -> script -> output references. Only src scripts are included; output directory paths remain candidates.
by_script=collections.defaultdict(list)
for x in links:
 if x['code_file'].startswith('src/'): by_script[x['code_file']].append(x['referenced_path'].replace('\\','/').strip('./'))
script_text={}
for p in (R/'src').glob('*.py'):
 try: script_text['src/'+p.name]=p.read_text(encoding='utf-8',errors='ignore').lower()
 except Exception: script_text['src/'+p.name]=''
writer_tokens=['to_csv(','to_file(','to_parquet(','to_excel(','savefig(','write_text(','write_bytes(','json.dump(','np.save(','np.savez(','shutil.copy','copy2(','rasterio.open(','fiona.open(','write(','writestr(']
reader_tokens=['read_csv(','read_parquet(','read_excel(','read_file(','json.load(','np.load(','rasterio.open(','open(','read_text(','read_bytes(']
def api_hint(s):
 t=script_text.get(s,''); w=[z for z in writer_tokens if z in t]; r=[z for z in reader_tokens if z in t]
 return 'write-capable' if w else ('read-capable' if r else 'unknown'), '; '.join(w[:6])
# Only data sources and outputs. A code reference to a dataset folder is a dependency candidate.
source_sets=[d for d in datasets if d['canonical_location'].startswith(('data/external/','data/raw/','data/processed/','external://'))]
folder_states={}
for d in source_sets:
 root=d['canonical_location']
 if root.startswith('external://'): state='external_service_not_archived'
 else:
  folder=R/root
  actual=[x for x in folder.rglob('*') if x.is_file() and x.name not in {'README.md','.gitkeep'}] if folder.is_dir() else []
  if folder.is_file(): state='contains_data_file'
  elif actual: state='contains_data_files'
  elif d['provenance_status']=='external_sample_manifest_only_no_local_granules': state='external_sample_manifest_only_no_local_granules'
  elif 'test' in d['provenance_status'] or 'staging' in d['provenance_status']: state='empty_test_or_source_staging_no_data_files'
  else: state='empty_legacy_processed_placeholder'
 folder_states[d['dataset_id']]=state
flow=[]
for script,paths in by_script.items():
 paths=sorted(set(paths))
 srcs=[]
 for d in source_sets:
  root=d['canonical_location'].replace('\\','/').rstrip('/')
  hits=[p for p in paths if p.lower()==root.lower() or p.lower().startswith(root.lower()+'/')]
  if hits: srcs.append((d,hits))
 outs=[p for p in paths if p.lower().startswith(('outputs/','data/processed/'))]
 if not srcs: continue
 hint,apis=api_hint(script)
 for d,hits in srcs:
  state=folder_states.get(d['dataset_id'],'unknown')
  empty=state.startswith('empty_') or state=='external_sample_manifest_only_no_local_granules'
  if outs:
   for out in outs:
    flow.append({'dataset_id':d['dataset_id'],'dataset_root':d['canonical_location'],'provider':d['provider'],'provenance_status':d['provenance_status'],'source_folder_state':state,'source_url_or_doi':detail_by_path.get(d['canonical_location'],{}).get('source_url_or_doi','not registered'),'license_or_terms':detail_by_path.get(d['canonical_location'],{}).get('license_or_terms','not registered'),'script':script,'script_api_hint':hint,'write_api_tokens':apis,'input_reference':'; '.join(hits),'output_reference_candidate':out,'output_reference_type':'legacy_path_reference_not_active_input' if empty else 'file_or_folder_candidate','lineage_confidence':'low; source folder has no data files; static path reference only' if empty else ('medium' if hint=='write-capable' else 'low; script may only read or QA')})
  else:
   flow.append({'dataset_id':d['dataset_id'],'dataset_root':d['canonical_location'],'provider':d['provider'],'provenance_status':d['provenance_status'],'source_folder_state':state,'source_url_or_doi':detail_by_path.get(d['canonical_location'],{}).get('source_url_or_doi','not registered'),'license_or_terms':detail_by_path.get(d['canonical_location'],{}).get('license_or_terms','not registered'),'script':script,'script_api_hint':hint,'write_api_tokens':apis,'input_reference':'; '.join(hits),'output_reference_candidate':'','output_reference_type':'no output path detected','lineage_confidence':'low; source folder has no data files; static path reference only' if empty else 'input dependency only'})
# Verified Sentinel-2 external source -> builder -> output directory links from the builder constants and product metadata.
for script,outdir in [('src/build_syria_top10_sentinel2_seasonal.py','outputs/sentinel2_validation_2024_25/scaleup_top10'),('src/build_syria_top3_full_polygon_sentinel2.py','outputs/sentinel2_validation_2024_25/full_polygon_top3')]:
 d=next((z for z in source_sets if z['dataset_id']=='sentinel2_l2a_mpc'),None)
 if d:
  flow.append({'dataset_id':d['dataset_id'],'dataset_root':d['canonical_location'],'provider':d['provider'],'provenance_status':d['provenance_status'],'source_url_or_doi':detail_by_path.get(d['canonical_location'],{}).get('source_url_or_doi','not registered'),'license_or_terms':detail_by_path.get(d['canonical_location'],{}).get('license_or_terms','not registered'),'script':script,'script_api_hint':'write-capable; explicit output directory constant and CSV/figure writers verified','write_api_tokens':'OUT directory; pandas to_csv; matplotlib savefig','input_reference':'Microsoft Planetary Computer public STAC collection sentinel-2-l2a; scene item IDs in product metadata','source_folder_state':'external_service_not_archived','output_reference_candidate':outdir,'output_reference_type':'verified output directory','lineage_confidence':'high for source collection and output directory; exact run parameters still in product metadata'})
with (C/'dataset_processing_graph.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(flow[0])); w.writeheader(); w.writerows(flow)
# summarize by dataset and unresolved provenance
by_ds=collections.defaultdict(lambda:{'scripts':set(),'outputs':set(),'flow_rows':0})
for x in flow:
 z=by_ds[x['dataset_id']]; z['scripts'].add(x['script']); z['outputs'].add(x['output_reference_candidate']) if x['output_reference_candidate'] else None; z['flow_rows']+=1
empty_folder_rows=list(csv.DictReader((C/'empty_data_folders.csv').open(encoding='utf-8-sig'))) if (C/'empty_data_folders.csv').exists() else []
summary={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'data_files_with_registry_mapping':sum(x['dataset_id']!='UNREGISTERED' for x in data_rows),'data_files_without_registry_mapping':sum(x['dataset_id']=='UNREGISTERED' for x in data_rows),'data_files':len(data_rows),'data_files_with_source_url':sum(not x['source_url_or_doi'].startswith('not recorded') for x in data_rows),'data_files_with_license_terms':sum(not x['license_or_terms'].startswith('not recorded') for x in data_rows),'dataset_source_details_rows':len(details),'dataset_source_details_missing_url':sum(x['source_url_or_doi'].startswith('not recorded') for x in details),'dataset_processing_graph_rows':len(flow),'datasets_with_script_links':len(by_ds),'dataset_graph':{k:{'scripts':len(v['scripts']),'output_reference_candidates':len(v['outputs']),'rows':v['flow_rows']} for k,v in by_ds.items()},'datasets_without_script_links':sorted(set(d['dataset_id'] for d in source_sets)-set(by_ds)),'datasets_with_empty_source_folders':sorted(k for k,v in folder_states.items() if v.startswith('empty_') or v=='external_sample_manifest_only_no_local_granules'),'empty_source_folder_count':sum(v.startswith('empty_') or v=='external_sample_manifest_only_no_local_granules' for v in folder_states.values())}
(C/'dataset_processing_graph_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
# Update catalog readme
p=C/'README.md'; t=p.read_text(encoding='utf-8')
if 'empty_data_folders.csv' not in t:
 t+='\n- `empty_data_folders.csv`: folders with no non-documentation data files; static script references are flagged as inactive/legacy candidates.\n'
if 'data_file_provenance.csv' not in t:
 t+='\n## Dataset-to-product traceability\n\n- `data_file_provenance.csv`: file-level source/provider and registry status for every non-documentation file under `data/`.\n- `dataset_processing_graph.csv`: candidate dataset → Python script → output-reference links. A write-capable API hint is not proof of actual production; inspect the code call and runtime before migration.\n- `dataset_processing_graph_summary.json`: dataset coverage and unlinked-source summary.\n'
p.write_text(t,encoding='utf-8')
# Report
report=f'''# Dataset-to-product traceability — 2026-12-14\n\n## File-level provenance\n\n- Data files indexed: **{len(data_rows)}**.\n- Empty/manifest-only data folders: **{summary['empty_source_folder_count']}**; see `catalog/empty_data_folders.csv`. These are not active local data inputs.\n- Mapped to a registered dataset family: **{summary['data_files_with_registry_mapping']}**.\n- Without a registry entry: **{summary['data_files_without_registry_mapping']}**.\n- Dataset source detail records: **{summary['dataset_source_details_rows']}**; **{summary['dataset_source_details_missing_url']}** family lacks a recorded upstream URL.\n- Source URL/DOI and license/terms are joined from the dataset-level source details register; fields marked not recorded remain open follow-up items.\n\nSee `catalog/data_file_provenance.csv`. Each data file is mapped to the longest matching registered dataset root, with the provider and provenance status inherited from that record. This is a folder-level provenance assignment. Source URL/DOI, license/terms, version, temporal coverage, spatial resolution, CRS and cadence are inherited from `catalog/dataset_source_details.csv`; values explicitly marked not recorded remain open follow-up items.\n\n## Processing graph\n\n- Dataset → script → output candidate rows: **{len(flow)}**.\n- Registered dataset families with at least one linked script: **{len(by_ds)}**.\n- Registered source families without a static script link: **{len(summary['datasets_without_script_links'])}**.\n\nSee `catalog/dataset_processing_graph.csv`. The graph intentionally labels output paths as candidates. Dataset source URLs and license/terms are joined from `catalog/dataset_source_details.csv`. Static references and the presence of a write-capable API do not prove that the same script writes the same target; the code block and runtime configuration must be reviewed.\n\n## Empty or manifest-only data folders\n\n{chr(10).join('- `'+x['folder']+'` — '+x['folder_state']+'; static script references: '+x['script_reference_count'] for x in empty_folder_rows) or '- None'}\n\n## Dataset families lacking script linkage\n\n{chr(10).join('- `'+x+'`' for x in summary['datasets_without_script_links']) or '- None'}\n\n## Priority source/provenance follow-up\n\n1. CHIRPS package reconciliation is complete: use the main folder as canonical and keep the three-day pilot test-only.\n2. HDX populated places: record original HDX resource URL, provider, version/date, license and download timestamp.\n3. HOT/OSM populated places: retain ODbL attribution and record exact Geofabrik/STAC download endpoint and snapshot hash.\n4. NASA POWER: preserve the complete API request URL/parameters for all 76 point responses, API version, units and response headers.\n5. MODIS LST: raw staging currently has no granules; identify actual source/archive location and manifest before treating the LST pipeline as reproducible from this repository.\n6. Processed MODIS/CHIRPS families: connect each output raster/table to exact source granules, boundary version, processing script, parameters and QA report.\n\nNo canonical source datasets were moved or deleted. Web delivery copies are managed separately by the hash-checked allowlist in `catalog/web_asset_build_manifest.csv`.\n'''
(R/'docs'/'DATASET_TO_PRODUCT_TRACEABILITY_2026-12-14.md').write_text(report,encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
