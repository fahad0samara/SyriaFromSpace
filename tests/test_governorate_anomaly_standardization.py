import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "outputs" / "reports" / "governorate_winter_anomalies.csv"


class SeasonalAnomalyStandardizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pd.read_csv(DATA)
        cls.eligible = cls.data[cls.data["valid_months"] >= 6].copy()

    def test_qualifying_seasonal_zscores_are_centered_by_governorate(self):
        for _, group in self.eligible.groupby("adm1_pcode"):
            for column in ("ndvi_seasonal_zscore", "precipitation_seasonal_zscore"):
                self.assertAlmostEqual(float(group[column].mean()), 0.0, places=6)

    def test_qualifying_seasonal_zscores_use_unit_sample_standard_deviation(self):
        for _, group in self.eligible.groupby("adm1_pcode"):
            for column in ("ndvi_seasonal_zscore", "precipitation_seasonal_zscore"):
                self.assertAlmostEqual(float(group[column].std(ddof=1)), 1.0, places=6)

    def test_ineligible_seasons_are_not_classified(self):
        ineligible = self.data[self.data["valid_months"] < 6]
        if not ineligible.empty:
            self.assertTrue(ineligible["ndvi_seasonal_zscore"].isna().all())
            self.assertTrue(ineligible["precipitation_seasonal_zscore"].isna().all())


if __name__ == "__main__":
    unittest.main()
