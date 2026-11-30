import sys,unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from analyze_chirps_v3_rnl_spatial_event_trend_concentration import fit,run,REGIONS
class SpatialConcentrationTests(unittest.TestCase):
 def test_adjusted_slope(self):
  years=range(2001,2025);p=[100+i*4 for i in range(24)];x=[y+.5 for y in years];z=pd.Series(p).apply(lambda v:__import__('math').log1p(v)).to_numpy();xm=sum(x)/24;zm=z.mean();vals=[3+.2*(a-xm)+2*(b-zm) for a,b in zip(x,z)];d=pd.DataFrame({'season':[f'{y}-{y+1}' for y in years],'season_precip_mm_area_weighted_mean':p,'metric':vals});self.assertAlmostEqual(fit(d,'metric'),2.0,places=7)
 def test_macroregions_cover_each_governorate_once(self):
  names=[n for ns in REGIONS.values() for n in ns];self.assertEqual(len(names),14);self.assertEqual(len(set(names)),14)
 def test_complete_real_panel(self):
  root=Path(__file__).resolve().parents[1];g,r=run();self.assertEqual(len(g),280);self.assertEqual(len(r),60);self.assertTrue(g.adjusted_slope_per_decade.notna().all())
if __name__=='__main__':unittest.main()
