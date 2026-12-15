import pandas as pd,pathlib,json
P=pathlib.Path('data/external/nasa_power_merra2_monthly_syria')
files=sorted(P.glob('*.json'))
rows=[]; annual=[]; bad=[]
for f in files:
 x=json.loads(f.read_text(encoding='utf-8')); pars=x.get('properties',{}).get('parameter',{})
 v=pars.get('PRECTOTCORR',{})
 monthly={k:z for k,z in v.items() if len(k)==6 and k.isdigit() and k.endswith(tuple(f'{m:02d}' for m in range(1,13)))}
 years=[k for k in v if len(k)==6 and k.endswith('13')]
 rows.append((f.name,len(monthly),len(years),min(monthly) if monthly else None,max(monthly) if monthly else None, x.get('header',{}).get('fill_value')))
 if len(monthly)!=300 or len(years)!=25: bad.append((f.name,len(monthly),len(years)))
print('JSON_FILES',len(files),'BAD',bad)
d=pd.DataFrame(rows,columns=['file','monthly_keys','annual_keys','first_month','last_month','fill_value'])
print('MONTHLY_KEYS_UNIQUE',d.monthly_keys.value_counts().to_dict(),'ANNUAL',d.annual_keys.value_counts().to_dict(),'PERIOD',d.first_month.min(),d.last_month.max())
print('FILE_SIZES',sum(f.stat().st_size for f in files),'BYTES')
