import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path('src').resolve()))
from terrain_derivatives import derive_terrain_metrics
class Test(unittest.TestCase):
 def test_tri_eight_neighbours(self):
  z=np.zeros((3,3)); z[0,0]=1; self.assertAlmostEqual(derive_terrain_metrics(z,250)[1][1,1],1.0,12)
 def test_flat_offset_surface(self):
  z=np.full((7,7),123.4); a,b,c=derive_terrain_metrics(z,250); self.assertTrue(np.allclose(a,0,atol=1e-12)); self.assertTrue(np.allclose(b,0,atol=1e-12)); self.assertTrue(np.allclose(c,0,atol=1e-12))
 def test_local_sd_matches_numpy(self):
  z=np.arange(9,dtype=float).reshape(3,3); sd=derive_terrain_metrics(z,1)[2]; self.assertAlmostEqual(float(sd[1,1]),float(np.std(z)),12)
 def test_plane_slope(self):
  y,x=np.mgrid[0:9,0:9]; z=200*x+300*y; a,_,_=derive_terrain_metrics(z,100); expected=np.degrees(np.arctan(np.sqrt(13))); self.assertTrue(np.allclose(a,expected,atol=1e-10))
 def test_nan_fill(self):
  z=np.arange(25,dtype=float).reshape(5,5); z[2,2]=np.nan; self.assertTrue(all(np.isfinite(x).all() for x in derive_terrain_metrics(z,250)))
if __name__=='__main__': unittest.main()
