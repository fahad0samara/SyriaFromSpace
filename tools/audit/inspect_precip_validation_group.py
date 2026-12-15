from pathlib import Path
import pandas as pd
for f in ['docs/CHIRPS_MIGRATION_READINESS.md','docs/CHIRPS_DAILY_RNL_PACKAGE_RECONCILIATION.md','docs/DATA_PRODUCT_LINEAGE_AUDIT_2026-12-14.md','docs/DATASET_TO_PRODUCT_TRACEABILITY_2026-12-14.md']:
 p=Path(f);print('\n###',f,'exists',p.exists())
 if p.exists():
  s=p.read_text(encoding='utf-8-sig');print(s[:11000])
print('\n### IMERG/MERRA outputs')
for pat in ['*imerg*','*merra2*']:
 for p in Path('outputs/reports').glob(pat):
  if p.is_file():
   print('\n',p,p.stat().st_size)
   if p.suffix=='.csv':
    d=pd.read_csv(p);print('shape',d.shape,'cols',list(d.columns));print(d.head(3).to_string(index=False))
   elif p.suffix=='.json':print(p.read_text(encoding='utf-8-sig')[:3000])
print('\n### SOURCE DATA DIRS')
for f in ['data/external/gpm_imerg_final_v07b','data/external/nasa_power_merra2_monthly_syria','data/external/chirps_v3_daily_rnl_syria']:
 p=Path(f);print('\n',f,'exists',p.exists())
 if p.exists():
  for x in list(p.rglob('*'))[:20]:
   if x.is_file():print(x,x.stat().st_size)
