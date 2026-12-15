from pathlib import Path
import csv,json,hashlib,re,collections,datetime
R=Path.cwd(); C=R/'catalog'
read=lambda f:list(csv.DictReader((C/f).open(encoding='utf-8-sig',newline='')))
products=read('product_script_lineage.csv'); graph=read('dataset_processing_graph.csv'); web=read('web_asset_manifest.csv')
script_ds=collections.defaultdict(set)
for x in graph:
 if x.get('source_folder_state','').startswith('empty_') or x.get('source_folder_state')=='external_sample_manifest_only_no_local_granules': continue
 script_ds[x['script']].add(x['dataset_id'])
web_consumers=collections.defaultdict(set); web_exact=collections.defaultdict(set)
for x in web:
 for p in x['canonical_source_candidates'].split(' | '):
  if p: web_consumers[p].update(x['consumer_pages'].split(' | '))
 for p in x['exact_hash_source_matches'].split(' | '):
  if p: web_exact[p].update(x['consumer_pages'].split(' | '))

def classify(path):
 n=Path(path).name.lower(); both_rain=any(z in n for z in ['rain','precip','chirps','imerg','merra2']); veg=any(z in n for z in ['ndvi','veget','worldcover','landcover','green_pulse']); lst=any(z in n for z in ['lst','land_surface_temperature'])
 if sum([both_rain,veg,lst])>1: theme='integrated_climate_vegetation_lst'
 elif any(z in n for z in ['drought','dry_spell','anomal']): theme='drought_and_anomalies'
 elif any(z in n for z in ['hotspot','cropland','locality','sentinel2','cluster']): theme='agriculture_hotspots_and_validation'
 elif lst: theme='land_surface_temperature'
 elif veg: theme='vegetation_and_landcover'
 elif both_rain: theme='precipitation_and_climate'
 elif any(z in n for z in ['terrain','dem','elevation','slope','aspect']): theme='terrain'
 elif any(z in n for z in ['governorate','admin','boundary','codab']): theme='administrative_geography'
 else: theme='other_or_unclassified'
 m=re.search(r'(20\d{2})[_-](20\d{2})',n)
 if m: period=m.group(1)+'-'+m.group(2)
 elif re.search(r'20\d{2}[_-]\d{2}',n): period=re.search(r'20\d{2}[_-]\d{2}',n).group(0).replace('_','-')
 elif '24season' in n or '24_season' in n: period='24-season series; exact endpoints verify in metadata'
 elif 'monthly' in n: period='monthly; exact dates verify in metadata'
 elif 'winter' in n or 'wet_season' in n: period='winter/wet-season; exact endpoints verify in metadata'
 elif '2001_2025' in n or '2001-2025' in n: period='2001-2025'
 else: period='not inferable from filename'
 if 'governorate' in n: geo='governorate-level'
 elif any(z in n for z in ['locality','cluster','hotspot']): geo='locality/cluster-level'
 elif any(z in n for z in ['cell','grid','pixel']): geo='grid/cell-level'
 elif any(z in n for z in ['national','syria','country']): geo='national-level'
 else: geo='not inferable from filename'
 return theme,period,geo
rows=[]
for x in products:
 path=x['product_path']; direct=[s for s in x['direct_builder_candidates'].split(' | ') if s]; directory=[s for s in x['directory_reference_candidates'].split(' | ') if s]
 scripts=sorted(set(direct+directory)); sources=sorted(set(d for s in scripts for d in script_ds.get(s,set())))
 theme,period,geo=classify(path); lifecycle='unclassified_current_or_legacy'; source_basis='static script references; direction not fully verified'
 if path.startswith('outputs/sentinel2_validation_2024_25/'):
  theme='cross_sensor_validation'; period='2023-24 and 2024-25'; geo='governorate/cluster-level'; sources=sorted(set(sources+['sentinel2_l2a_mpc']))
  source_basis='product metadata JSON identifies Microsoft Planetary Computer public STAC Sentinel-2 L2A; builder output directory verified'
  if '/deprecated_uncorrected_offset/' in path: lifecycle='deprecated_do_not_use'
  elif '/scaleup_top10/' in path:
   lifecycle='current_validation_top10_representative_cells'; scripts=sorted(set(scripts+['src/build_syria_top10_sentinel2_seasonal.py']))
  elif '/full_polygon_top3/' in path:
   lifecycle='current_validation_top3_full_polygon'; scripts=sorted(set(scripts+['src/build_syria_top3_full_polygon_sentinel2.py']))
  else: lifecycle='legacy_spot_check_review'
 elif path.startswith('outputs/atlas/'):
  lifecycle='publication_atlas_output'; theme='national_climate_atlas'; period='2001-2025'; geo='national and governorate-level'; source_basis='published atlas output; builder script not yet mapped'
 rows.append({'product_id':'prd_'+hashlib.sha256(path.encode()).hexdigest()[:12],'product_path':path,'theme_candidate':theme,'time_candidate':period,'geography_candidate':geo,'unit':'not registered','source_dataset_candidates':' | '.join(sources),'script_reference_candidates':' | '.join(scripts),'source_link_basis':source_basis,'lifecycle_status':lifecycle,'web_consumer_pages':' | '.join(sorted(web_consumers.get(path,set()))),'exact_hash_web_consumer_pages':' | '.join(sorted(web_exact.get(path,set()))),'sha256':x['sha256'],'size_bytes':x['size_bytes'],'lineage_status':x['lineage_status'],'metadata_status':'requires product-level verification','classification_confidence':'metadata-backed for Sentinel-2 source/lifecycle; filename heuristic elsewhere'})
with (C/'products.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
summary={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'products':len(rows),'theme_candidates':dict(collections.Counter(x['theme_candidate'] for x in rows)),'geography_candidates':dict(collections.Counter(x['geography_candidate'] for x in rows)),'lifecycle_status_counts':dict(collections.Counter(x['lifecycle_status'] for x in rows)),'products_with_source_dataset_candidates':sum(bool(x['source_dataset_candidates']) for x in rows),'products_with_web_consumers':sum(bool(x['web_consumer_pages']) for x in rows),'products_with_exact_hash_web_consumers':sum(bool(x['exact_hash_web_consumer_pages']) for x in rows),'products_requiring_metadata_verification':len(rows)}
(C/'products_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
doc='''# Product catalog schema and usage\n\n`catalog/products.csv` is the central index of files under `outputs/` and `data/processed/`. It does not move or duplicate any products.\n\n## Fields\n\n- `product_id`: stable ID derived from the relative path.\n- `product_path`: current physical path; this remains authoritative until a reviewed migration.\n- `theme_candidate`, `time_candidate`, `geography_candidate`: filename-based classification hints only. Verify against product metadata before scientific use.\n- `unit`: deliberately left unregistered until the product schema/method is inspected.
- `lifecycle_status`: identifies current validation products, deprecated outputs, atlas products or items needing review.
- `source_link_basis`: records whether a source link comes from metadata or static script references.\n- `source_dataset_candidates`: source datasets connected through scripts with direct file-path references. Candidate linkage is not proof of producer direction.\n- `script_reference_candidates`: scripts that statically reference the exact product path. Inspect read/write calls before designating a builder.\n- `web_consumer_pages`: pages whose asset manifest points to a same-basename source candidate.\n- `exact_hash_web_consumer_pages`: pages where the web copy and candidate output have identical SHA-256.\n- `sha256`, `size_bytes`: current content identity.\n- `lineage_status`, `metadata_status`, `classification_confidence`: explicit uncertainty markers.\n\n## Rules\n\n1. A filename-derived theme/time/geography is a hint, not a scientific definition.\n2. Do not compare products until unit, temporal definition, grid/CRS, baseline and QA status are explicit.\n3. Do not move a product based only on its theme candidate. Update scripts, tests and web consumers in a reversible migration.\n4. Every newly created product should be added to this catalog by rerunning `tools/audit/run_audit.ps1`.\n'''
(R/'docs'/'PRODUCT_CATALOG_SCHEMA.md').write_text(doc,encoding='utf-8')
# Catalog README
p=C/'README.md'; t=p.read_text(encoding='utf-8-sig')
if '`products.csv`' not in t: t+='\n- `products.csv`: central product index for every file under outputs/ and data/processed/, with explicit candidate/unknown metadata fields.\n- `products_summary.json`: theme/geography classification counts.\n- Schema and limitations: `docs/PRODUCT_CATALOG_SCHEMA.md`.\n'
p.write_text(t,encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
