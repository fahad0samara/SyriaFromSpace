from pathlib import Path
import pandas as pd, subprocess
root=Path('.'); w=root/'outputs/work/chirps_v3_rnl_rebuild_20261215'
for fn in ['tools/audit/calculate_chirps_ndvi_cellwise_isolated.py','tools/audit/calculate_chirps_ndvi_associations_isolated.py','tools/audit/final_chirps_rebuild_integrity_check.py']:
 p=root/fn; print('\n###',fn,'exists',p.exists())
 if p.exists():
  lines=p.read_text(encoding='utf-8-sig').splitlines()
  for i,line in enumerate(lines,1):
   if i<=220: print(f'{i}: {line}')
print('\n### git status')
r=subprocess.run(['git','status','--short'],capture_output=True,text=True); print(r.stdout[:12000])
print('\n### group register CHIRPS rows')
p=root/'catalog/analysis_group_register.csv'
d=pd.read_csv(p); print(d[d.group_id.astype(str).str.contains('chirps',case=False,na=False)].to_string(index=False))
