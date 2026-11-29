import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs/reports'
class TestFullGridRegionalChirpsImerg(unittest.TestCase):
 def test_complete_grid_and_region_assignment(self):
  d=pd.read_csv(R/'chirps_imerg_full_syria_regional_cell_summary.csv')
  self.assertEqual(len(d),7428)
  self.assertEqual(d[['lon','lat']].drop_duplicates().shape[0],7428)
  self.assertTrue(d.macro_region.notna().all()); self.assertTrue(d.adm1_name.notna().all())
  self.assertEqual(d.groupby('macro_region').size().to_dict(),{'Northern and northeastern interior':3430,'Southern highlands and Damascus basin':1486,'Western coastal and upland belt':2512})
 def test_full_grid_panel_coverage(self):
  d=pd.read_csv(R/'chirps_imerg_full_syria_regional_monthly_metrics.csv')
  self.assertEqual(len(d),45)
  self.assertEqual(d.groupby('macro_region').month.nunique().to_dict(),{'Northern and northeastern interior':15,'Southern highlands and Damascus basin':15,'Western coastal and upland belt':15})
  self.assertTrue((d.n_cells==d.macro_region.map({'Northern and northeastern interior':3430,'Southern highlands and Damascus basin':1486,'Western coastal and upland belt':2512})).all())
 def test_episode_summaries_and_month_lengths(self):
  d=pd.read_csv(R/'chirps_imerg_full_syria_regional_episode_summary.csv')
  self.assertEqual(len(d),9)
  self.assertEqual(set(d.n_months),{1,7})
  self.assertEqual(d[d.event_period=='December 2012 event'].n_months.unique().tolist(),[1])
  self.assertTrue((d[d.event_period!='December 2012 event'].n_months==7).all())
  west=d[(d.macro_region=='Western coastal and upland belt')&(d.event_period=='2002-03 wet-season episode')].iloc[0]
  self.assertAlmostEqual(west.median_cell_ratio,0.683467,places=5)
  south=d[(d.macro_region=='Southern highlands and Damascus basin')&(d.event_period=='2018-19 wet-season episode')].iloc[0]
  self.assertGreater(south.median_cell_ratio,1)
 def test_high_rain_recurrence_cells_are_western(self):
  d=pd.read_csv(R/'chirps_imerg_full_syria_regional_summary.csv')
  self.assertEqual(int(d.n_ever_ge500_cells.sum()),206)
  west=d[d.macro_region=='Western coastal and upland belt'].iloc[0]
  self.assertEqual(int(west.n_ever_ge500_cells),206)
 def test_spatial_block_sensitivity_grid(self):
  d=pd.read_csv(R/'chirps_imerg_full_syria_regional_spatial_block_sensitivity.csv')
  self.assertEqual(len(d),36)
  self.assertEqual(set(d.block_width_deg),{0.5,1.0,1.5,2.0})
  self.assertTrue((d.replicates==10000).all())
  self.assertTrue((d.block_median_bootstrap_2_5pct<=d.block_median_bootstrap_97_5pct).all())
  dec=d[d.event_period=='December 2012 event']
  self.assertTrue((dec[dec.block_width_deg==1.0].block_median_bootstrap_97_5pct<1).all())
 def test_approximate_area_weighting_does_not_change_main_medians_much(self):
  d=pd.read_csv(R/'chirps_imerg_full_syria_regional_summary.csv')
  self.assertTrue(((d.median_cell_15month_ratio-d.area_weighted_median_cell_15month_ratio).abs()<0.01).all())

 def test_recurrent_extreme_cells_drive_western_chirps_contribution(self):
  d=pd.read_csv(R/'chirps_imerg_full_syria_extreme_cell_contribution.csv')
  z=d[(d.macro_region=='Western coastal and upland belt')&(d.ever_ge500_full168m==True)]
  self.assertEqual(len(z),3)
  self.assertTrue((z.n_cells==206).all())
  self.assertTrue((z.chirps_area_weighted_fraction_of_region_total>z.imerg_area_weighted_fraction_of_region_total).all())
  dec=z[z.event_period=='December 2012 event'].iloc[0]
  self.assertAlmostEqual(dec.chirps_area_weighted_fraction_of_region_total,0.425820,places=5)
  self.assertAlmostEqual(dec.imerg_area_weighted_fraction_of_region_total,0.252658,places=5)
 def test_extreme_recurrence_group_is_absent_outside_west(self):
  d=pd.read_csv(R/'chirps_imerg_full_syria_extreme_cell_contribution.csv')
  z=d[d.ever_ge500_full168m==True]
  self.assertEqual(set(z.macro_region),{'Western coastal and upland belt'})
  self.assertEqual(len(z),3)
if __name__=='__main__': unittest.main()
