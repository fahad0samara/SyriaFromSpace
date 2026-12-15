import json,h5py
from pathlib import Path
m=json.loads(Path('outputs/reports/imerg_v07b_download_manifest.json').read_text(encoding='utf-8-sig'))
rows=[]
for x in m['files']:
 p=Path(x['path'])
 with h5py.File(p,'r') as h:
  g=h['Grid']; d=g['precipitation']; lat=g['lat'][:];lon=g['lon'][:]; t=g['time'][:];tb=g['time_bnds'][:]
  rows.append((p.name,d.shape,str(d.dtype),float(lat.min()),float(lat.max()),float(lon.min()),float(lon.max()),int(t[0]),tuple(map(int,tb[0])),d.attrs.get('units'),d.attrs.get('_FillValue')))
print('HDF5_FILES_OPENED',len(rows))
for r in rows:print(r)
