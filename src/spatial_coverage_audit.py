import csv,json,collections
from shapely.geometry import shape,box
from shapely.ops import transform,unary_union
from pyproj import Transformer
from pathlib import Path
root=Path(__file__).resolve().parents[1]
geom=shape(json.loads((root/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))['features'][0]['geometry'])
t=Transformer.from_crs('EPSG:4326','EPSG:6933',always_xy=True).transform
g=transform(t,geom); area=g.area
by=collections.defaultdict(list); rows=0
with (root/'outputs/reports/winter_scene_inventory.csv').open(encoding='utf-8-sig') as f:
 for r in csv.DictReader(f):
  try:
   b=json.loads(r['bbox']); q=box(*b).intersection(geom)
   if not q.is_empty: by[(r['winter'],r['collection'])].append(transform(t,q)); rows+=1
  except Exception: pass
out=[]
for (winter,col),polys in sorted(by.items()):
 u=unary_union(polys); covered=u.area; out.append({'winter':winter,'collection':col,'scene_records':len(polys),'bbox_union_coverage_pct':round(100*covered/area,2),'overlap_excess_km2':round(max(0,covered-area)/1e6,2)})
import pandas as pd
pd.DataFrame(out).to_csv(root/'outputs/reports/winter_spatial_coverage.csv',index=False)
(root/'outputs/reports/winter_spatial_coverage.json').write_text(json.dumps({'aoi_area_km2':area/1e6,'inventory_rows':rows,'coverage':out},indent=2),encoding='utf-8')
print('AOI_KM2',round(area/1e6,2),'ROWS',rows)
for r in out: print(r)
