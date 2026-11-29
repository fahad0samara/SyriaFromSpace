import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "outputs" / "reports" / "drought_joint_events.csv"
PUBLIC = ROOT / "web" / "assets" / "drought_joint_events.csv"


class DroughtWatchExportTests(unittest.TestCase):
    def test_public_event_catalogue_exists(self):
        self.assertTrue(PUBLIC.exists(), "Drought Watch event download asset is missing")

    def test_public_catalogue_matches_analysis_report(self):
        report = pd.read_csv(REPORT)
        public = pd.read_csv(PUBLIC)
        pd.testing.assert_frame_equal(report, public, check_dtype=False)

    def test_event_catalogue_has_expected_schema(self):
        events = pd.read_csv(PUBLIC)
        expected = {
            "governorate", "start_season", "end_season", "duration_seasons",
            "seasons", "mean_ndvi_z", "mean_rain_z", "minimum_ndvi_z",
            "minimum_rain_z", "method"
        }
        self.assertTrue(expected.issubset(events.columns))


if __name__ == "__main__":
    unittest.main()
