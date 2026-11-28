import csv,json,unittest
from pathlib import Path
from shapely.geometry import shape
import rasterio
ROOT=Path(__file__).resolve().parents[1]
class ProjectTests(unittest.TestCase):
 def test_boundary_valid(self):
  d=json.loads((ROOT/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))
  self.assertTrue(d['features']); self.assertTrue(shape(d['features'][0]['geometry']).is_valid)
 def test_inventory_populated(self):
  p=ROOT/'outputs/reports/winter_scene_inventory.csv'
  if not p.exists(): self.skipTest('Large generated candidate-scene inventory is intentionally not versioned; regenerate using the documented inventory workflow.')
  with p.open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
  self.assertGreater(len(rows),1000)
  self.assertTrue({'landsat-c2-l2','sentinel-2-l2a'} <= {r['collection'] for r in rows})
 def test_seasonal_rainfall_if_present(self):
  p=ROOT/'data/processed/chirps_winter'
  if p.exists():
   for f in p.glob('CHIRPSv3_PPT_OctApr_*.tif'):
    with rasterio.open(f) as ds:
     a=ds.read(1,masked=True)
     self.assertIsNotNone(ds.crs); self.assertEqual(ds.count,1)
     self.assertGreater(float(a.max()),0)
 def test_modis_seasonal_ndvi_if_present(self):
  p=ROOT/'data/processed/modis_national'
  if p.exists():
   for f in p.glob('NDVI_????-????.tif'):
    with rasterio.open(f) as ds:
     a=ds.read(1,masked=True); self.assertIsNotNone(ds.crs)
     if a.count()>0:
      self.assertGreaterEqual(float(a.min()),-0.2); self.assertLessEqual(float(a.max()),1.0)
 def test_chirps_24_winter_summaries(self):
  p=ROOT/'outputs/reports'; rows=[]
  for n in ['chirps_early_winter_summary.json','chirps_winter_summary.json']:
   f=p/n
   if f.exists(): rows.extend(json.loads(f.read_text(encoding='utf-8')))
  if rows:
   self.assertEqual(len(rows),24)
   self.assertEqual(len({r['season'] for r in rows}),24)
   self.assertTrue(all(r['months_opened']==7 for r in rows))
if __name__=='__main__': unittest.main()

