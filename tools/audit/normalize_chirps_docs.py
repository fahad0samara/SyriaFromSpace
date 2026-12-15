from pathlib import Path
for f in ['docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md','docs/STATUS.md','outputs/work/chirps_v3_rnl_rebuild_20261215/README_AR.md']:
 p=Path(f);p.write_text(p.read_text(encoding='utf-8-sig').rstrip()+'\n',encoding='utf-8')
import csv
p=Path('catalog/file_inventory.csv')
with p.open(encoding='utf-8-sig',newline='') as f:r=list(csv.DictReader(f)); fields=list(r[0])
for f in ['docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md','docs/STATUS.md','outputs/work/chirps_v3_rnl_rebuild_20261215/README_AR.md']:
 print('INVENTORY',f,any(x.get('path')==f for x in r))
