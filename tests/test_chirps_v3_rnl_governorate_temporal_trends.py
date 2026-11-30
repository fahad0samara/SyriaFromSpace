import sys, tempfile, unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from analyze_chirps_v3_rnl_governorate_temporal_trends import summarize_series, METRICS, run, DEFAULT_INPUT, DEFAULT_NATIONAL, DEFAULT_OUT

class GovernorateTemporalTrendTests(unittest.TestCase):
    def test_linear_increase_slope_and_period_medians(self):
        frame = pd.DataFrame({'season':[f'{y}-{y+1}' for y in range(2001,2025)], 'season_start_year':list(range(2001,2025)), METRICS.keys().__iter__().__next__():[10 + i for i in range(24)]})
        row = summarize_series(frame, next(iter(METRICS)), 'governorate', 'Test')
        self.assertAlmostEqual(row['theil_sen_slope_per_decade'], 10.0)
        self.assertEqual(row['direction'], 'increasing')
        self.assertGreater(row['recent_minus_early_median'], 0)
    def test_linear_decrease(self):
        metric = next(iter(METRICS))
        frame = pd.DataFrame({'season':[str(y) for y in range(2001,2025)], 'season_start_year':list(range(2001,2025)), metric:[100 - 2*i for i in range(24)]})
        row = summarize_series(frame, metric, 'governorate', 'Test')
        self.assertAlmostEqual(row['theil_sen_slope_per_decade'], -20.0)
        self.assertEqual(row['direction'], 'decreasing')
    def test_real_panel_has_14_governorates_and_national_series_for_all_metrics(self):
        result, trajectories = run(DEFAULT_INPUT, DEFAULT_NATIONAL, DEFAULT_OUT)
        self.assertEqual(len(result), 75)
        self.assertEqual(len(trajectories), 336)
        self.assertEqual((result.geography_type == 'governorate').sum(), 70)
        self.assertEqual((result.geography_type == 'national').sum(), 5)
        wet = result[(result.geography_type == 'governorate') & (result.metric == 'wet_day_frequency_pct_area_weighted_mean')]
        self.assertEqual(int((wet.theil_sen_slope_per_decade < 0).sum()), 14)
        dry = result[(result.geography_type == 'governorate') & (result.metric == 'longest_dry_spell_days_area_weighted_mean')]
        self.assertEqual(int((dry.theil_sen_slope_per_decade > 0).sum()), 12)
        self.assertTrue((DEFAULT_OUT / 'governorate_temporal_event_trends.csv').exists())

    def test_leave_one_out_sensitivity_is_finite(self):
        metric = next(iter(METRICS))
        frame = pd.DataFrame({'season':[str(y) for y in range(2001,2025)], 'season_start_year':list(range(2001,2025)), metric:[10 + i + (8 if i == 12 else 0) for i in range(24)]})
        row = summarize_series(frame, metric, 'governorate', 'Test')
        self.assertTrue(pd.notna(row['leave_one_season_out_min_slope_per_decade']))
        self.assertLessEqual(row['leave_one_season_out_min_slope_per_decade'], row['leave_one_season_out_max_slope_per_decade'])

if __name__ == '__main__': unittest.main()
