import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from analyze_chirps_v3_rnl_event_leave_one_season_out import slope,run
import pandas as pd
class LeaveOneSeasonOutTests(unittest.TestCase):
 def test_slope_recovers_time_coefficient_with_control(self):
  years=np.arange(2001,2025); precip=np.linspace(100,300,24); x=years+.5; z=np.log1p(precip); y=2+0.3*(x-x.mean())+4*(z-z.mean())
  d=pd.DataFrame({'season':[f'{y0}-{y0+1}' for y0 in years],'season_precip_mm_area_weighted_mean':precip,'metric':y})
  self.assertAlmostEqual(slope(d,'metric'),3.0,places=8)
 def test_actual_complete_panel_produces_7200_loo_and_300_summaries(self):
  root=Path(__file__).resolve().parents[1]; out=root/'outputs/reports/chirps_v3_rnl_daily_events'
  loo,summary=run(out/'seasonal_total_adjusted_event_definition_trajectories.csv',out/'national_season_event_metrics.csv',out)
  self.assertEqual(len(loo),7200); self.assertEqual(len(summary),300)
  self.assertEqual((summary.geography_type=='governorate').sum(),280)
  self.assertEqual((summary.geography_type=='national').sum(),20)
  self.assertTrue((summary.loo_same_sign_count.between(0,24)).all())
  self.assertTrue(np.isfinite(loo.adjusted_ols_slope_per_decade).all())
if __name__=='__main__':unittest.main()
