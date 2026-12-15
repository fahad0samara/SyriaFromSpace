from pathlib import Path
import pandas as pd
for base in ['data/external/chirps_v3_daily_rnl_syria','data/processed']:
 p=Path(base);print('\nBASE',base)
 for x in list(p.iterdir())[:80]:
  print(('DIR ' if x.is_dir() else 'FILE'),x.name, (sum(y.stat().st_size for y in x.rglob('*') if y.is_file()) if x.is_dir() else x.stat().st_size))
print('\nPotential monthly builders')
for base in ['src','tools']:
 for p in Path(base).rglob('*.py'):
  try:s=p.read_text(encoding='utf-8-sig')
  except:continue
  if ('CHIRPS_' in s or 'chirps_v3_daily_rnl_syria' in s) and any(t in s.lower() for t in ['monthly','resample','month_start','calendar.monthrange']):
   print(p)
