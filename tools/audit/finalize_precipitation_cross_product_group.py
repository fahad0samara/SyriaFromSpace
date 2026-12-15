from pathlib import Path
import pandas as pd,csv,hashlib
from datetime import datetime,timezone
root=Path('.');gid='precipitation_cross_product_validation'
script=Path('tools/audit/register_precipitation_cross_product_group.py');ver=Path('tools/audit/verify_precipitation_cross_product_group.py');note=Path('docs/PRECIPITATION_CROSS_PRODUCT_GROUP_REVIEW.md')
# Add the group's reproducibility/audit scripts to its explicit file list and link register.
rp=Path('catalog/analysis_group_register.csv');r=pd.read_csv(rp,dtype=str).fillna('');i=r.index[r.group_id==gid][0]
paths=r.at[i,'files'].split(';')
for p in [note.as_posix(),script.as_posix(),ver.as_posix()]:
 if p not in paths:paths.append(p)
r.at[i,'files']=';'.join(paths);r.to_csv(rp,index=False,encoding='utf-8-sig')
lp=Path('catalog/analysis_group_file_links.csv');l=pd.read_csv(lp,dtype=str).fillna('')
for p,role,cls in [(note,'group_review_note','documentation'),(script,'register_builder','reproducibility'),(ver,'register_verifier','diagnostic_qa')]:
 if not ((l.group_id==gid)&(l.file_path==p.as_posix())).any():
  l.loc[len(l)]={'group_id':gid,'file_role':role,'file_path':p.as_posix(),'relationship_status':'verified_group_audit_artifact','evidence_or_note':'Created and executed during the 2026-12-15 group audit.','product_class':cls}
l.to_csv(lp,index=False,encoding='utf-8-sig')
# Append status note.
sp=Path('docs/STATUS.md');s=sp.read_text(encoding='utf-8-sig');marker='## Precipitation cross-product group (2026-12-15)'
section='''

## Precipitation cross-product group (2026-12-15)

- Registered `precipitation_cross_product_validation` as the second analysis group, separate from the canonical CHIRPS daily source group.
- Linked 180 existing output/figure files (119.5 MB), 76 NASA POWER/MERRA-2 JSON point responses, 50 candidate analysis scripts and 25 related test files, plus source manifests and documentation. These are catalogued associations; candidate script links are not asserted as unique producers.
- IMERG manifest lists 15 monthly V07B HDF5 granules, but all 15 are absent from their expected local paths. The source folder is manifest/README-only. Existing derived outputs cannot currently be independently reproduced from archived raw granules.
- NASA POWER/MERRA-2 has 76 local point JSON responses (PRECTOTCORR, mm/day); exact request manifest and license/attribution follow-up remain open. It is not a full native grid or station dataset.
- The 24 targeted IMERG test modules passed: 93 passed, 1 third-party deprecation warning. Pytest plugin autoload was disabled because the optional langsmith plugin fails to import `requests_toolbelt.adapters.ssl` in this environment.
- Group status: `PARTIALLY_REVIEWED`. No output was moved/deleted/overwritten/promoted; no Git commit/push or deployment.
- Detailed record: `docs/PRECIPITATION_CROSS_PRODUCT_GROUP_REVIEW.md`.
'''
if marker not in s:sp.write_text(s.rstrip()+section+'\n',encoding='utf-8')
# Refresh inventory hashes for modified catalog/docs and the two audit scripts.
ip=Path('catalog/file_inventory.csv')
with ip.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f));fields=list(rows[0])
for p in [rp,lp,sp,note,script,ver]:
 rel=p.as_posix();st=p.stat();val={'path':rel,'area':rel.split('/')[0],'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 old=next((x for x in rows if x['path']==rel),None)
 if old:old.update(val)
 else:rows.append(val)
with ip.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print('Updated group record, links, status and inventory.')
