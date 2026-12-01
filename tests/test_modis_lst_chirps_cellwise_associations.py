import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
ASSET=ROOT/'web/assets/modis_lst_spatial'
class TestSpatialLST(unittest.TestCase):
 def test_summary(self):
  d=pd.read_csv(ASSET/'relationship_summary.csv'); self.assertEqual(len(d),6); self.assertGreater(d.cells.min(),6000); self.assertTrue(d.median_raw.notna().all())
  r=d.set_index('relationship'); self.assertLess(r.loc['Day-night LST difference -> NDVI','median_raw'],-.4); self.assertGreater(r.loc['Nighttime LST -> NDVI','median_raw'],.2)
 def test_bootstrap(self):
  d=pd.read_csv(ASSET/'macroregion_landcover_block_bootstrap.csv'); self.assertEqual(len(d),96); self.assertEqual(set(d.block_width_degrees),{.5}); self.assertTrue(set(d.bootstrap_replicates)<= {0,500}); self.assertTrue((d.spatial_blocks>=1).all())
if __name__=='__main__': unittest.main()
