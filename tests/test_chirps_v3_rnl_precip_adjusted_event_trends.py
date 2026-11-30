import sys,unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from analyze_chirps_v3_rnl_precip_adjusted_event_trends import fit_one, METRICS, DEFAULT_INPUT, DEFAULT_NATIONAL, DEFAULT_OUT, run
class PrecipAdjustedTrendTests(unittest.TestCase):
 def test_partial_time_slope_recovers_when_precip_is_controlled(self):
  metric=next(iter(METRICS)); x=list(range(2001,2025)); p=[200-2*i for i in range(24)]; z=[__import__('numpy').log1p(v) for v in p]
  y=[3*(i/10)+4*zz for i,zz in enumerate(z)]
  frame=pd.DataFrame({'season':[f'{v}-{v+1}' for v in x],'season_precip_mm_area_weighted_mean':p,metric:y})
  out=fit_one(frame,metric,'governorate','Synthetic')
  self.assertAlmostEqual(out['metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade'],3.0,places=7)
  self.assertAlmostEqual(out['metric_ols_slope_unadjusted_per_decade'],3.0+10*4*__import__('numpy').polyfit(x,z,1)[0],places=5)
 def test_rejects_incomplete_season_series(self):
  metric=next(iter(METRICS)); frame=pd.DataFrame({'season':['2001-2002'],'season_precip_mm_area_weighted_mean':[200],metric:[10]})
  with self.assertRaises(ValueError): fit_one(frame,metric,'governorate','Synthetic')
 def test_full_real_panel_has_expected_shapes_and_direction_counts(self):
  result=run(DEFAULT_INPUT,DEFAULT_NATIONAL,DEFAULT_OUT)
  self.assertEqual(len(result),75)
  self.assertEqual(len(result[result.geography_type=='governorate']),70)
  self.assertEqual(len(result[result.geography_type=='national']),5)
  wet=result[(result.geography_type=='governorate')&(result.metric=='wet_day_frequency_pct_area_weighted_mean')]
  self.assertEqual(int((wet.metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade<0).sum()),8)
  top=result[(result.geography_type=='governorate')&(result.metric=='top_event_share_season_pct_area_weighted_mean')]
  self.assertEqual(int((top.metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade>0).sum()),12)
  national=result[(result.geography_type=='national')&(result.metric=='wet_day_frequency_pct_area_weighted_mean')].iloc[0]
  self.assertAlmostEqual(national.metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade,0.007,places=2)
if __name__=='__main__': unittest.main()
