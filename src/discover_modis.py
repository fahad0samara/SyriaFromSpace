"""Audit AOI geometry and discover long-record MODIS vegetation archive availability."""
import json,pathlib,statistics
from shapely.geometry import shape
from pystac_client import Client
ROOT=pathlib.Path(__file__).resolve().parents[1]
b=json.loads((ROOT/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))
g=shape(b['features'][0]['geometry'])
print('AOI valid:',g.is_valid,'type:',g.geom_type,'bounds:',g.bounds,'area_deg2:',g.area)
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
for c in ['modis-13Q1-061','modis-13A1-061','modis-13Q1','terraclimate']:
 try:
  col=cat.get_collection(c); print('COLLECTION',c,'title',col.title,'extent',col.extent.temporal.to_dict())
  s=cat.search(collections=[c],intersects=g,datetime='2001-01-01/2025-12-31',limit=10)
  its=list(s.items()); print('SAMPLE_COUNT',len(its),'IDS',[i.id for i in its[:3]])
  if its: print('ASSETS',list(its[0].assets.keys()))
 except Exception as e: print('COLLECTION_ERROR',c,repr(e))
