import pathlib,pandas as pd,json
R=pathlib.Path('outputs/reports')
for p in sorted(R.glob('*merra*'))+sorted(R.glob('*power*')):
 if p.is_file():
  print('\nFILE',p,'BYTES',p.stat().st_size)
  if p.suffix.lower()=='.csv':
   try:
    d=pd.read_csv(p,nrows=4); print('COLS',list(d.columns)); print(d.head(2).to_dict('records'))
   except Exception as e: print('ERR',e)
  elif p.suffix.lower()=='.json':
   try:
    x=json.loads(p.read_text(encoding='utf-8')); print('KEYS',list(x)[:20]); print(str(x)[:700])
   except Exception as e: print('ERR',e)
print('\nSCRIPT CANDIDATES')
for p in pathlib.Path('src').glob('*merra*'): print(p)
for p in pathlib.Path('src').glob('*power*'): print(p)
