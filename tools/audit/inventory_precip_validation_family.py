from pathlib import Path
import json,hashlib,pandas as pd
root=Path('.'); m=json.loads(Path('outputs/reports/imerg_v07b_download_manifest.json').read_text(encoding='utf-8-sig'))
print('IMERG manifest files',len(m['files']))
for x in m['files']:
 p=root/x['path'];print(p.exists(),x['path'],p.stat().st_size if p.exists() else 'MISSING')
print('\nALL HDF/NETCDF FILES')
for base in [Path('data'),Path('outputs'),Path('.')]:
 hits=[p for p in base.rglob('*') if p.is_file() and p.suffix.lower() in ['.h5','.hdf5','.nc','.nc4']]
 print(str(base),len(hits),[(str(x),x.stat().st_size) for x in hits[:10]])
print('\nRelated report products')
files=[]
for p in Path('outputs').rglob('*'):
 if p.is_file() and any(k in p.name.lower() for k in ['chirps_imerg','chirps_merra2','nasa_power_merra2']):files.append(p)
print('count',len(files),'total bytes',sum(p.stat().st_size for p in files))
for p in sorted(files):print(p.as_posix(),p.stat().st_size)
print('\nRelated scripts/tests')
for base in ['src','tests']:
 fs=[p for p in Path(base).glob('*.py') if any(k in p.name.lower() for k in ['imerg','merra2','nasa_power'])]
 print(base,len(fs));print('\n'.join(p.as_posix() for p in sorted(fs)))
print('\nInventory matches')
d=pd.read_csv('catalog/file_inventory.csv').fillna('');s=d[d.path.str.contains('chirps_imerg|chirps_merra2|nasa_power_merra2',case=False,regex=True)];print('rows',len(s),'areas',s.area.value_counts().to_dict())
