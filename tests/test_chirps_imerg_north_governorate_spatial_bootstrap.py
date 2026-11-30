from pathlib import Path
import unittest
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]

class NorthernGovernorateSpatialBootstrapTests(unittest.TestCase):
    def test_draw_counts_and_block_design(self):
        out=ROOT/"outputs/reports"
        d=pd.read_csv(out/"chirps_imerg_north_governorate_spatial_intervals.csv")
        self.assertEqual(len(d),48)
        self.assertTrue((d.n_bootstrap==400).all())
        c=pd.read_csv(out/"chirps_imerg_north_governorate_spatial_block_counts.csv")
        self.assertEqual(len(c),24)
        self.assertEqual(set(c.block_width_deg),{0.25,0.5,1.0})

    def test_aleppo_deir_contrast_2018_19_stable_across_widths(self):
        d=pd.read_csv(ROOT/"outputs/reports/chirps_imerg_north_governorate_pairwise_contrasts.csv")
        x=d[(d.episode=="2018-19")&(d.metric=="absolute_difference_mm")&(d.governorate_a=="Aleppo")&(d.governorate_b=="Deir-ez-Zor")]
        self.assertEqual(len(x),3)
        self.assertTrue((x.interval_95_low>0).all())
        self.assertTrue((x.point_difference_a_minus_b>0).all())

    def test_2002_deir_alhasakeh_contrast_not_stable_at_coarse_blocks(self):
        d=pd.read_csv(ROOT/"outputs/reports/chirps_imerg_north_governorate_pairwise_contrasts.csv")
        x=d[(d.episode=="2002-03")&(d.metric=="absolute_difference_mm")&(d.governorate_a=="Al-Hasakeh")&(d.governorate_b=="Deir-ez-Zor")].set_index("block_width_deg")
        self.assertLess(x.loc[0.25,"interval_95_high"],0)
        self.assertGreater(x.loc[0.5,"interval_95_high"],0)
        self.assertGreater(x.loc[1.0,"interval_95_high"],0)

    def test_spatial_bootstrap_publication_assets(self):
        self.assertTrue((ROOT/"docs/CHIRPS_IMERG_NORTH_GOVERNORATE_SPATIAL_BOOTSTRAP.md").is_file())
        for name in ["chirps-imerg-north-governorate-spatial-bootstrap.png","chirps-imerg-north-governorate-pairwise.png"]:
            self.assertTrue((ROOT/"web"/name).is_file())
        page=(ROOT/"web/spatial-clusters.html").read_text(encoding="utf-8")
        self.assertIn("Northern Syria governorates: spatial-block robustness",page)
