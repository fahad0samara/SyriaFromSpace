from pathlib import Path
import pandas as pd,json,hashlib
for f in ['data/processed/chirps_codab_monthly/README.md','data/external/gpm_imerg_final_v07b/README.md','docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md','docs/CHIRPS_IMERG_FULL_PERIOD_GOVERNORATE_AREA_WEIGHTED.md']:
 p=Path(f);print('\n###',f,'exists',p.exists());
 if p.exists():print(p.read_text(encoding='utf-8-sig')[:7000])
# Check source and full-period products in file inventory and file hashes
inv=pd.read_csv('catalog/file_inventory.csv',dtype=str).fillna('');
for prefix in ['outputs/reports/chirps_imerg_full_period_','outputs/reports/chirps_imerg_native_cell_adm1','outputs/reports/chirps_imerg_governorate_','web/chirps-imerg-full-period','docs/CHIRPS_IMERG_FULL_PERIOD']:
 d=inv[inv.path.str.startswith(prefix)];print('\nINV',prefix,len(d));
 for _,r in d.iterrows():
  p=Path(r.path);ok=p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==r.sha256;print(r.path,'hash_ok',ok,'bytes',p.stat().st_size if p.exists() else None)
# tests for full-period scripts
for p in Path('tests').glob('*imerg*'):
 s=p.read_text(encoding='utf-8-sig',errors='replace')
 if 'full_period' in p.name:print('\nTEST',p,'\n',s[:2500])
