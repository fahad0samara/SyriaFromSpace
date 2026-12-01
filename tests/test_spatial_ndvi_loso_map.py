from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
class SpatialNDVILOSOMapTests(unittest.TestCase):
 def test_map_and_page_reference_exist(self):
  self.assertTrue((ROOT/'web/chirps-v3-rnl-spatial-ndvi-loso-stability.png').is_file())
  page=(ROOT/'web/rainfall-event-vegetation.html').read_text(encoding='utf-8')
  self.assertIn('chirps-v3-rnl-spatial-ndvi-loso-stability.png',page)
  self.assertIn('spatial_ndvi_cellwise_leave_one_season_out.csv',page)
if __name__=='__main__':unittest.main()
