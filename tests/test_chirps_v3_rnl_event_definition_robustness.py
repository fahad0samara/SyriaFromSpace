import sys,unittest,tempfile
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from analyze_chirps_v3_rnl_event_definition_robustness import CONFIGS,run
class EventDefinitionRobustnessTests(unittest.TestCase):
 def test_all_four_definitions_are_declared(self): self.assertEqual(len(CONFIGS),4)
 def test_real_panel_has_300_estimates_and_four_complete_summaries(self):
  root=Path(__file__).resolve().parents[1]; out=root/'outputs/reports/chirps_v3_rnl_daily_events'
  estimates,summary=run(output_dir=out)
  self.assertEqual(len(estimates),300); self.assertEqual(len(summary),20)
  self.assertEqual((estimates.geography_type=='governorate').sum(),280)
  self.assertEqual((estimates.geography_type=='national').sum(),20)
  self.assertTrue((summary.n_governorates==14).all())
  self.assertTrue((summary.direction_retained.between(0,14)).all())
  self.assertTrue(np.isfinite(estimates.metric_ols_slope_adjusted_for_log_seasonal_precip_per_decade).all())
if __name__=='__main__': unittest.main()
