from pathlib import Path
import csv
R=Path.cwd(); C=R/'catalog'
rows=list(csv.DictReader((C/'datasets.csv').open(encoding='utf-8-sig',newline='')))
links=list(csv.DictReader((C/'script_data_links.csv').open(encoding='utf-8-sig',newline='')))
details={x['canonical_location']:x for x in csv.DictReader((C/'dataset_source_details.csv').open(encoding='utf-8-sig',newline=''))}
empty=[]
for d in rows:
 folder=d['canonical_location']
 if not folder.startswith('data/'): continue
 p=R/folder
 if not p.is_dir(): continue
 files=[x for x in p.rglob('*') if x.is_file() and x.name not in {'README.md','.gitkeep'}]
 if files: continue
 if folder=='data/external/gpm_imerg_final_v07b':
  state='external_sample_manifest_only_no_local_granules'; note='The download manifest is in outputs/reports/imerg_v07b_download_manifest.json; no IMERG granules are archived in this folder.'
 elif folder=='data/raw/modis_lst_laads':
  state='empty_source_staging_no_raw_granules'; note='This is an inventory/staging location only. No MOD11A2.061 source granules are stored here.'
 elif folder=='data/raw/modis_lst_laads_test':
  state='empty_test_staging_no_raw_granules'; note='Test/staging directory only. No MOD11A2.061 granules are stored here; do not treat as canonical.'
 else:
  state='empty_legacy_processed_placeholder'; note='Legacy processed-data folder currently contains no non-documentation data files. Static script references are historical candidates, not proof of an active input. Do not use this folder as an analytical source.'
 d['file_count']='0'; d['total_bytes']='0'; d['data_files']=''; d['provenance_status']=state
 refs=sorted({x['code_file'] for x in links if x['referenced_path'].replace('\\','/').rstrip('/')==folder or x['referenced_path'].replace('\\','/').startswith(folder+'/')})
 sd=details.get(folder,{})
 empty.append({'folder':folder,'dataset_id':d['dataset_id'],'folder_state':state,'non_documentation_file_count':0,'script_reference_count':len(refs),'script_references':' | '.join(refs),'source_url_or_doi':sd.get('source_url_or_doi','not recorded'),'license_or_terms':sd.get('license_or_terms','not recorded'),'notes':note})
 readme=p/'README.md'
 if readme.exists():
  text=readme.read_text(encoding='utf-8-sig',errors='replace')
  import re
  text=re.sub(r'(?m)^- Status:.*$', '- Status: '+state, text)
  section='\n## Current data status\n\n- Lifecycle: `'+state+'`\n- Non-documentation data files: **0**\n- '+note+'\n- Static script references: '+(', '.join(refs) if refs else 'none recorded')+'.\n- The folder is preserved for traceability. Do not delete, move or populate it until the corresponding pipeline and canonical product location are verified.\n'
  if '## Current data status' in text:
   text=re.sub(r'\n## Current data status[\s\S]*$',section,text)
  else: text=text.rstrip()+'\n'+section
  readme.write_text(text,encoding='utf-8')
with (C/'datasets.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with (C/'empty_data_folders.csv').open('w',encoding='utf-8-sig',newline='') as f:
 fields=['folder','dataset_id','folder_state','non_documentation_file_count','script_reference_count','script_references','source_url_or_doi','license_or_terms','notes']
 w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(empty)
print('empty_data_folders',len(empty))
for x in empty: print(x['folder'],x['folder_state'],'script_refs',x['script_reference_count'])
