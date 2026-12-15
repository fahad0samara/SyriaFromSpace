import json,hashlib
from pathlib import Path
m=json.loads(Path('outputs/reports/imerg_v07b_download_manifest.json').read_text(encoding='utf-8-sig'));rows=[]
for x in m['files']:
 p=Path(x['path']);h=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None;rows.append((p.name,p.exists(),p.stat().st_size if p.exists() else 0,h==x['sha256']))
print('MANIFEST_TOTAL',len(rows),'EXISTS',sum(r[1] for r in rows),'SIZE_MATCH_HASH_MATCH',sum(r[3] for r in rows),'TOTAL_BYTES',sum(r[2] for r in rows));[print(r) for r in rows]
try:
 import h5py
 print('H5PY',h5py.__version__)
 for x in m['files'][:3]:
  p=Path(x['path'])
  with h5py.File(p,'r') as f:
   print('\nHDF5',p.name,'rootkeys',list(f.keys()))
   def visit(n,o):
    if isinstance(o,h5py.Dataset):print('DATASET',n,'shape',o.shape,'dtype',o.dtype)
   f.visititems(visit)
except Exception as e:print('HDF5_INSPECTION_ERROR',repr(e))
