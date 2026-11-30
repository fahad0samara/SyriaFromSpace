import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from analyze_chirps_v3_rnl_daily_events import event_runs, longest_run

class DailyEventMetricTests(unittest.TestCase):
    def test_consecutive_wet_days_form_one_event(self):
        events, wet = event_runs(np.array([0, 1, 2, 0, 3], dtype=float), 1)
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]['duration_days'], 2)
        self.assertEqual(events[0]['event_precip_mm'], 3)
        self.assertEqual(int(wet.sum()), 3)

    def test_one_day_bridge_merges_runs_and_keeps_gap_in_event_total(self):
        values = np.array([0, 2, 0.2, 3, 0], dtype=float)
        events, wet = event_runs(values, 1, bridge_one_day=True)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['duration_days'], 3)
        self.assertEqual(events[0]['wet_days'], 2)
        self.assertEqual(events[0]['bridged_dry_days'], 1)
        self.assertAlmostEqual(events[0]['event_precip_mm'], 5.2)
        self.assertEqual(int(wet.sum()), 2)

    def test_no_bridge_when_gap_is_two_days(self):
        events, _ = event_runs(np.array([1, 0, 0, 1], dtype=float), 1, bridge_one_day=True)
        self.assertEqual(len(events), 2)

    def test_threshold_is_inclusive(self):
        events, wet = event_runs(np.array([0.1, 0.99, 1.0, 1.01]), 1)
        self.assertEqual(int(wet.sum()), 2)
        self.assertEqual(len(events), 1)

    def test_longest_dry_run(self):
        self.assertEqual(longest_run(np.array([1, 0, 0, 1, 0]), False), 2)

if __name__ == '__main__':
    unittest.main()
