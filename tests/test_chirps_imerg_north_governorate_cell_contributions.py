from pathlib import Path
import unittest
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/reports"

class NorthernGovernorateCellContributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells=pd.read_csv(OUT/"chirps_imerg_north_governorate_cell_contributions.csv")
        cls.summary=pd.read_csv(OUT/"chirps_imerg_north_governorate_cell_contribution_summary.csv")
        cls.top=pd.read_csv(OUT/"chirps_imerg_north_governorate_top_contributing_cells.csv")

    def test_cell_contributions_reconstruct_partial_correlations(self):
        for (episode,governorate),g in self.cells.groupby(["episode","governorate"]):
            rho=g.contribution.sum()
            expected=g.partial_rho_recomputed.iloc[0]
            self.assertAlmostEqual(rho,expected,places=10)

    def test_expected_cells_and_top_five(self):
        self.assertEqual(len(self.cells),2*(209+191+175+245))
        self.assertEqual(len(self.top),2*4*5)
        self.assertTrue(self.top.contribution.gt(0).all())

    def test_terrain_lookup_is_nearest_and_finite(self):
        for c in ["elevation_m","slope_deg","tri_m","roughness_m","tpi_m"]:
            self.assertTrue(np.isfinite(self.cells[c]).all())
        self.assertLess(self.cells.terrain_match_distance_deg.max(),0.08)

    def test_known_episode_specific_patterns(self):
        x=self.summary.set_index(["episode","governorate","group"])
        self.assertGreater(x.loc[("2002-03","Deir-ez-Zor","association_median_abs_difference_mm"),"median_contribution"],0.5)
        self.assertGreater(x.loc[("2018-19","Aleppo","top_positive_decile"),"sum_cell_contribution"],0.14)
        self.assertLess(abs(x.loc[("2018-19","Aleppo","association_slope_deg"),"median_contribution"]),0.05)

    def test_publication_assets_and_page(self):
        self.assertTrue((ROOT/"docs/CHIRPS_IMERG_NORTH_GOVERNORATE_CELL_CONTRIBUTIONS.md").is_file())
        for name in ["chirps-imerg-north-governorate-cell-contributions.png","chirps-imerg-north-governorate-terrain-influence.png"]:
            self.assertTrue((ROOT/"web"/name).is_file())
        page=(ROOT/"web/spatial-clusters.html").read_text(encoding="utf-8")
        self.assertIn("Where do northern governorate diagnostic associations come from?",page)
