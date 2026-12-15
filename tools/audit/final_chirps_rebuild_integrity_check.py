from pathlib import Path
import csv,hashlib,json
root=Path.cwd()
with (root/'catalog/file_inventory.csv').open(encoding='utf-8-sig',newline='') as f: inv={r['path']:r for r in csv.DictReader(f)}
check_prefix=['data/external/chirps_v3_daily_rnl_syria/','data/processed/modis_codab_winter/','outputs/reports/chirps_v3_rnl_daily_events/']
checked=0;bad=[]
for rel,r in inv.items():
 if any(rel.startswith(p) for p in check_prefix):
  p=root/rel
  if p.is_file():
   checked+=1
   if hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:bad.append(rel)
# add README register link
lp=root/'catalog/analysis_group_file_links.csv'
with lp.open(encoding='utf-8-sig',newline='') as f: links=list(csv.DictReader(f)); fields=list(links[0])
rel='outputs/work/chirps_v3_rnl_rebuild_20261215/README_AR.md'
if not any(x['file_path']==rel for x in links): links.append({'group_id':'rainfall_chirps_v3_daily_rnl','file_role':'isolated_rebuild_readme','file_path':rel,'relationship_status':'generated_isolated_verified','evidence_or_note':'سجل موحد للكيان والبيانات والتحليل والنواقص والخطوة التالية.','product_class':'documentation'})
with lp.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(links)
print('IMMUTABILITY_CHECK files',checked,'hash_mismatches',len(bad),'examples',bad[:5])
print('OUTPUT_DIR_FILES',len(list((root/'outputs/work/chirps_v3_rnl_rebuild_20261215').iterdir())))
print('PRODUCTION_DIR_EXISTS', (root/'outputs/reports/chirps_v3_rnl_daily_events').exists())
if bad: raise SystemExit(2)
