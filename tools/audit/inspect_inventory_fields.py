import csv
from pathlib import Path
p=Path('catalog/file_inventory.csv')
with p.open(encoding='utf-8-sig',newline='') as f:r=list(csv.DictReader(f));print('FIELDS',list(r[0]));
for x in r:
 if x.get('path') in ['docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md','docs/STATUS.md','outputs/work/chirps_v3_rnl_rebuild_20261215/README_AR.md']:print(x)
