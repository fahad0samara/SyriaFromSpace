from pathlib import Path
import pandas as pd, re, json, hashlib, ast, collections
root=Path('.')
inv=pd.read_csv(root/'catalog/file_inventory.csv',dtype=str).fillna('')
keys=('chirps_imerg','chirps_merra2','nasa_power_merra2')
sel=inv[inv.path.str.lower().apply(lambda p:any(k in p for k in keys))].copy()
print('INVENTORY_ROWS',len(sel),'EXTENSIONS',sel.extension.value_counts().to_dict())
# Actual outputs currently on disk (exclude code and tests)
outputs=sel[sel.path.str.startswith(('outputs/','web/'))]
print('OUTPUTS',len(outputs),'BY_FOLDER')
print(outputs.assign(folder=outputs.path.apply(lambda p:'/'.join(p.split('/')[:3]))).groupby('folder').size().sort_values(ascending=False).to_string())
print('\nPRODUCTS BY PREFIX')
for pref in ['chirps_imerg_full_period','chirps_imerg_native','chirps_imerg_governorate','chirps_imerg_macroregion','chirps_merra2','nasa_power_merra2']:
 d=outputs[outputs.path.str.contains(pref,case=False)];print(pref,len(d),d.extension.value_counts().to_dict())
# Match product filename stems to scripts that mention output path or filename.
scripts=list((root/'src').glob('*.py'))+list((root/'tools').rglob('*.py'))
for pref in ['chirps_imerg','chirps_merra2','nasa_power_merra2']:
 prods=outputs[outputs.path.str.contains(pref,case=False)]
 print('\nMATCHES',pref)
 for _,row in prods.iterrows():
  name=Path(row.path).name
  matches=[]
  for sp in scripts:
   try:s=sp.read_text(encoding='utf-8-sig',errors='replace')
   except:continue
   if name in s or Path(name).stem in s:matches.append(sp.as_posix())
  print(name,'=>',matches[:5] if matches else 'NO_LITERAL_WRITER')
