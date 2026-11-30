#!/usr/bin/env python3
"""Describe governorate-level temporal trends in CHIRPS v3 RNL daily-event metrics."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import theilslopes

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / 'outputs/reports/chirps_v3_rnl_daily_events/governorate_season_event_metrics.csv'
DEFAULT_NATIONAL = ROOT / 'outputs/reports/chirps_v3_rnl_daily_events/national_season_event_metrics.csv'
DEFAULT_OUT = ROOT / 'outputs/reports/chirps_v3_rnl_daily_events'
METRICS = {
    'wet_day_frequency_pct_area_weighted_mean': ('Wet-day frequency', 'percentage points/decade'),
    'event_count_area_weighted_mean': ('Event count', 'events/cell/season/decade'),
    'mean_event_duration_days_area_weighted_mean': ('Mean event duration', 'days/decade'),
    'longest_dry_spell_days_area_weighted_mean': ('Longest dry spell', 'days/decade'),
    'top_event_share_season_pct_area_weighted_mean': ('Top-event precipitation share', 'percentage points/decade'),
}

def summarize_series(frame: pd.DataFrame, metric: str, group: str, name: str) -> dict:
    d = frame.sort_values('season').reset_index(drop=True)
    x = pd.to_numeric(d['season_start_year'], errors='raise').to_numpy(dtype=float) + 0.5
    y = pd.to_numeric(d[metric], errors='raise').to_numpy(dtype=float)
    if len(y) != 24 or not np.isfinite(y).all():
        raise ValueError(f'{group} {name} {metric}: expected 24 finite seasons, got {len(y)}')
    slope, intercept, low, high = theilslopes(y, x)
    loo = [theilslopes(np.delete(y, i), np.delete(x, i))[0] * 10 for i in range(len(y))]
    return {
        'geography_type': group, 'geography': name, 'metric': metric,
        'unit': METRICS[metric][1], 'n_seasons': len(y),
        'median_24_seasons': float(np.median(y)),
        'early_8_season_median': float(np.median(y[:8])),
        'middle_8_season_median': float(np.median(y[8:16])),
        'recent_8_season_median': float(np.median(y[16:])),
        'recent_minus_early_median': float(np.median(y[16:]) - np.median(y[:8])),
        'theil_sen_slope_per_decade': float(slope * 10),
        'theil_sen_low_per_decade': float(low * 10),
        'theil_sen_high_per_decade': float(high * 10),
        'leave_one_season_out_min_slope_per_decade': float(min(loo)),
        'leave_one_season_out_max_slope_per_decade': float(max(loo)),
        'direction': 'increasing' if slope > 0 else ('decreasing' if slope < 0 else 'flat'),
        'early_to_recent_direction': 'increase' if np.median(y[16:]) > np.median(y[:8]) else ('decrease' if np.median(y[16:]) < np.median(y[:8]) else 'unchanged'),
    }

def run(governorate_path: Path, national_path: Path, output_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    gov = pd.read_csv(governorate_path)
    nat = pd.read_csv(national_path)
    gov = gov[(gov.configuration == 't1_consecutive') & (gov.threshold_mm_day == 1.0)].copy()
    nat = nat[(nat.configuration == 't1_consecutive') & (nat.threshold_mm_day == 1.0)].copy()
    gov['season_start_year'] = gov['season'].str.slice(0, 4).astype(int)
    nat['season_start_year'] = nat['season'].str.slice(0, 4).astype(int)
    if gov.governorate.nunique() != 14 or gov.season.nunique() != 24 or len(gov) != 336:
        raise ValueError('Expected exactly 14 governorates x 24 seasons for the primary >=1 mm/day definition')
    if nat.season.nunique() != 24 or len(nat) != 24:
        raise ValueError('Expected exactly 24 national seasons for the primary definition')
    rows = []
    for metric in METRICS:
        for name, part in gov.groupby('governorate'):
            rows.append(summarize_series(part, metric, 'governorate', name))
        rows.append(summarize_series(nat, metric, 'national', 'Syria'))
    result = pd.DataFrame(rows)
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / 'governorate_temporal_event_trends.csv'
    result.to_csv(out, index=False)
    trajectories = gov[['season','season_start_year','governorate','adm1_pcode', *METRICS.keys()]].sort_values(['governorate','season'])
    trajectories.to_csv(output_dir / 'governorate_temporal_event_trajectories.csv', index=False)
    print(f'WROTE {out} rows={len(result)}; trajectories={len(trajectories)}', flush=True)
    for metric, (label, unit) in METRICS.items():
        part = result[(result.geography_type == 'governorate') & (result.metric == metric)]
        inc = int((part.theil_sen_slope_per_decade > 0).sum())
        dec = int((part.theil_sen_slope_per_decade < 0).sum())
        print(f'{label}: {inc} increasing / {dec} decreasing; strongest+={part.loc[part.theil_sen_slope_per_decade.idxmax(), "geography"]} ({part.theil_sen_slope_per_decade.max():+.3f}); strongest-={part.loc[part.theil_sen_slope_per_decade.idxmin(), "geography"]} ({part.theil_sen_slope_per_decade.min():+.3f}) {unit}', flush=True)
    return result, trajectories

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--governorate-input', type=Path, default=DEFAULT_INPUT)
    ap.add_argument('--national-input', type=Path, default=DEFAULT_NATIONAL)
    ap.add_argument('--output-dir', type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    run(args.governorate_input, args.national_input, args.output_dir)
