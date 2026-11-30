from pathlib import Path
import unittest
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
class NativeIntensityControlTests(unittest.TestCase):
    def test_analysis_outputs_and_expected_sample(self):
        report=ROOT/"docs/CHIRPS_IMERG_NATIVE_INTENSITY_CONTROL.md"
        figure=ROOT/"web/chirps-imerg-native-intensity-control.png"
        bins=pd.read_csv(ROOT/"outputs/reports/chirps_imerg_native_intensity_strata.csv")
        partial=pd.read_csv(ROOT/"outputs/reports/chirps_imerg_native_intensity_partial_rank.csv")
        boot=pd.read_csv(ROOT/"outputs/reports/chirps_imerg_native_intensity_spatial_bootstrap.csv")
        self.assertTrue(report.exists() and figure.exists() and figure.stat().st_size>10000)
        self.assertEqual(len(bins),10)
        self.assertEqual(int(bins[bins.metric == "absolute_difference_mm"].n.sum()),26820)
        self.assertEqual(len(partial),2)
        self.assertEqual(set(boot.block_width_deg),{0.5,1.0})
        self.assertTrue((boot.n_bootstrap>=50).all())
        value=partial.loc[partial.metric=="absolute_difference_mm","partial_rank_correlation"].iloc[0]
        self.assertGreater(value,0.05)
        self.assertLess(value,0.15)
if __name__=="__main__": unittest.main()

