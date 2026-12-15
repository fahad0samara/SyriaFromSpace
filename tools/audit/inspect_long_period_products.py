import pandas as pd, pathlib, json
root=pathlib.Path('outputs')
terms=['imerg','chirps_imerg']
files=[]
for base in [root/'reports',root/'figures',root/'work'/'imerg_recovery_20261215']:
 if base.exists():
  files += [p for p in base.rglob('*') if p.is_file() and p.suffix.lower() in ['.csv','.json','.png','.md'] and ('full_period' in p.name.lower() or '168' in p.name.lower() or '24_season' in p.name.lower())]
print('CANDIDATES',len(files))
for p in sorted(set(files)):
 print('\nFILE',p,'BYTES',p.stat().st_size)
 if p.suffix.lower()=='.csv':
  try:
   d=pd.read_csv(p,nrows=5); print('COLS',list(d.columns)); print('SAMPLE',d.head(2).to_dict('records'))
  except Exception as e: print('CSVERR',e)
 elif p.suffix.lower()=='.json':
  try:
   x=json.loads(p.read_text(encoding='utf-8')); print('JSON_KEYS',list(x)[:25]); print('JSON',str(x)[:1200])
  except Exception as e: print('JSONERR',e)
