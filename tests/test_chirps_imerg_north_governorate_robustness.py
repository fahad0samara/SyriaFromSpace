from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]

class NorthernGovernorateRobustnessTests(unittest.TestCase):
    def test_northern_governorate_support_and_estimates(self):
        out=ROOT/"outputs/reports"
        s=pd.read_csv(out/"chirps_imerg_north_governorate_summary.csv")
        self.assertEqual(len(s),16)
        self.assertEqual(set(s.governorate),{"Al-Hasakeh","Aleppo","Ar-Raqqa","Deir-ez-Zor"})
        self.assertEqual(set(s.episode),{"2002-03","2018-19"})
        self.assertEqual(set(s.n_cells),{209,191,175,245})
        self.assertTrue((s.n_cell_months==s.n_cells*7).all())
        a=s[s.metric=="absolute_difference_mm"].set_index(["episode","governorate"])
        self.assertAlmostEqual(a.loc[("2002-03","Deir-ez-Zor"),"partial_rank_correlation"],0.261092,places=5)
        self.assertAlmostEqual(a.loc[("2018-19","Deir-ez-Zor"),"partial_rank_correlation"],-0.036265,places=5)

    def test_leave_one_out_composition_sensitivity(self):
        d=pd.read_csv(ROOT/"outputs/reports/chirps_imerg_north_leave_one_governorate_out.csv")
        self.assertEqual(len(d),20)
        a=d[d.metric=="absolute_difference_mm"].set_index(["episode","omitted_governorate"])
        self.assertAlmostEqual(a.loc[("2002-03","Deir-ez-Zor"),"partial_rank_correlation"],0.009041,places=5)
        self.assertAlmostEqual(a.loc[("2018-19","Aleppo"),"partial_rank_correlation"],0.054885,places=5)
        self.assertTrue((d.n_cell_months==d.n_cells*7).all())

    def test_publication_assets(self):
        self.assertTrue((ROOT/"docs/CHIRPS_IMERG_NORTH_GOVERNORATE_ROBUSTNESS.md").is_file())
        for name in ["chirps-imerg-north-governorate.png","chirps-imerg-north-leave-one-out.png"]:
            self.assertTrue((ROOT/"web"/name).is_file())
        page=(ROOT/"web/spatial-clusters.html").read_text(encoding="utf-8")
        self.assertIn("Northern Syria: governorate-level robustness",page)
