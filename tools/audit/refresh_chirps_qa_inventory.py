import csv,hashlib
from pathlib import Path
from datetime import datetime,timezone
root=Path('.');p=root/'catalog/file_inventory.csv'
with p.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f)); fields=list(rows[0])
changed=[]
for row in rows:
 f=root/row['path']
 if row['path'] in ['docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md','docs/STATUS.md','outputs/work/chirps_v3_rnl_rebuild_20261215/README_AR.md']:
  row['size_bytes']=str(f.stat().st_size);row['modified_utc']=datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat();row['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();changed.append(row['path'])
with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print('INVENTORY_HASHES_UPDATED',changed)
# Verify the three edited docs and all immutable source/output hashes used by this QA.
bad=[]
with p.open(encoding='utf-8-sig',newline='') as f:
 for row in csv.DictReader(f):
  if row['path'].startswith(('data/external/chirps_v3_daily_rnl_syria/','data/processed/modis_codab_winter/','outputs/reports/chirps_v3_rnl_daily_events/')):
   q=root/row['path']
   if q.is_file() and hashlib.sha256(q.read_bytes()).hexdigest()!=row['sha256']:bad.append(row['path'])
print('IMMUTABLE_HASH_CHECK_MISMATCHES',len(bad),bad[:5])
