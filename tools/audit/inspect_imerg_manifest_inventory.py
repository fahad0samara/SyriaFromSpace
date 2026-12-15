from pathlib import Path
import json,pandas as pd
for f in ['outputs/reports/imerg_v07b_download_manifest.json','docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md']:
 p=Path(f);print('\n###',f,p.exists());
 if p.exists():print(p.read_text(encoding='utf-8-sig')[:10000])
print('\n### source files exact candidates')
for base in [Path('data'),Path('outputs'),Path('.')]:
 matches=[p for p in base.rglob('*') if p.is_file() and p.suffix.lower() in ['.h5','.hdf5','.nc','.nc4'] and ('imerg' in str(p).lower() or '3imerg' in p.name.lower())]
 print(base,[(str(x),x.stat().st_size) for x in matches[:30]],'n',len(matches))
print('\n### inventory IMERG MERRA relevant paths')
d=pd.read_csv('catalog/file_inventory.csv').fillna('')
sel=d[d.path.str.contains('imerg|merra2|nasa_power',case=False,regex=True)]
print('inventory rows',len(sel),'bytes',pd.to_numeric(sel.size_bytes,errors='coerce').sum())
print(sel.groupby(['area','extension']).size().to_string())
print('\n### related tests')
for p in Path('tests').glob('*imerg*'):
 print(p.name,p.stat().st_size)
