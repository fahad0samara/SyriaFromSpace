#!/usr/bin/env python3
"""Derive daily CHIRPS v3 RNL wet-day and rainfall-event metrics for Syria."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data/external/chirps_v3_daily_rnl_syria'
DEFAULT_OUT = ROOT / 'outputs/reports/chirps_v3_rnl_daily_events'


def event_runs(values: np.ndarray, threshold: float, bridge_one_day: bool = False):
    wet = values >= threshold
    grouped = wet.copy()
    if bridge_one_day and len(wet) >= 3:
        grouped[1:-1] |= wet[:-2] & wet[2:]
    starts = np.flatnonzero(grouped & ~np.r_[False, grouped[:-1]])
    ends = np.flatnonzero(grouped & ~np.r_[grouped[1:], False])
    events = []
    for start, end in zip(starts, ends):
        segment = values[start:end + 1]
        events.append({
            'start_index': int(start), 'end_index': int(end),
            'duration_days': int(end - start + 1),
            'wet_days': int(wet[start:end + 1].sum()),
            'bridged_dry_days': int((end - start + 1) - wet[start:end + 1].sum()),
            'event_precip_mm': float(segment.sum()),
            'peak_daily_mm': float(segment.max()),
        })
    return events, wet


def longest_run(mask: np.ndarray, value: bool) -> int:
    best = current = 0
    for item in mask:
        if bool(item) == value:
            current += 1
            best = max(best, current)
        else:
            current = 0
    return best


def assign_governorates(grid: pd.DataFrame, boundary_path: Path) -> pd.DataFrame:
    points = gpd.GeoDataFrame(grid.copy(), geometry=gpd.points_from_xy(grid.longitude, grid.latitude), crs='EPSG:4326')
    admin = gpd.read_file(boundary_path).to_crs('EPSG:4326')
    joined = gpd.sjoin(points, admin[['adm1_name', 'adm1_pcode', 'geometry']], how='left', predicate='within')
    if joined.adm1_pcode.isna().any():
        missing = int(joined.adm1_pcode.isna().sum())
        raise ValueError(f'{missing} Syria grid cell centres did not join to an ADM1 polygon')
    if joined.cell_id.duplicated().any():
        raise ValueError('Grid cells matched multiple governorates; resolve boundary topology before aggregation')
    return joined[['cell_id', 'adm1_name', 'adm1_pcode']].sort_values('cell_id')


def run(data_dir: Path, output_dir: Path, boundary: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    arr = np.load(data_dir / 'daily_precipitation_mm.npy', mmap_mode='r')
    dates = pd.read_csv(data_dir / 'daily_dates.csv', parse_dates=['date'])
    grid = pd.read_csv(data_dir / 'grid_cells.csv')
    manifest = pd.read_csv(data_dir / 'daily_manifest.csv')
    expected_shape = (5094, 7428)
    if arr.shape != expected_shape or len(dates) != expected_shape[0] or len(grid) != expected_shape[1]:
        raise ValueError(f'Unexpected dimensions: array={arr.shape}, dates={len(dates)}, grid={len(grid)}')
    if not dates.date.is_monotonic_increasing or dates.date.nunique() != len(dates):
        raise ValueError('Date axis is not strictly chronological and unique')
    if len(manifest) != len(dates) or manifest.date.nunique() != len(dates) or not (manifest.status == 'complete').all():
        raise ValueError('Manifest does not certify every unique date as complete')
    if not np.isfinite(arr).all() or (arr < 0).any() or (arr == -9999).any():
        raise ValueError('Array contains non-finite, negative or nodata values')

    seasons = []
    for year in range(2001, 2025):
        start = pd.Timestamp(year=year, month=10, day=1)
        end = pd.Timestamp(year=year + 1, month=4, day=30)
        idx = np.flatnonzero((dates.date >= start) & (dates.date <= end))
        if len(idx) not in (212, 213):
            raise ValueError(f'Unexpected day count for {year}-{year+1}: {len(idx)}')
        seasons.append((year, year + 1, idx))

    admin_lookup = assign_governorates(grid, boundary)
    admin_lookup.to_csv(output_dir / 'cell_governorate_lookup.csv', index=False)
    grid_weights = grid[['cell_id', 'latitude']].copy()
    grid_weights['cell_area_weight'] = np.cos(np.deg2rad(grid_weights.latitude))
    thresholds = [(0.1, False, 't0p1_consecutive'), (1.0, False, 't1_consecutive'), (5.0, False, 't5_consecutive'), (1.0, True, 't1_bridge1day')]
    metrics = ['season_precip_mm', 'wet_days', 'wet_day_frequency_pct', 'event_count', 'mean_event_duration_days', 'median_event_duration_days', 'longest_event_duration_days', 'mean_event_precip_mm', 'max_event_precip_mm', 'max_event_peak_daily_mm', 'top_event_share_season_pct', 'longest_dry_spell_days', 'mean_interevent_dry_days']
    cell_path = output_dir / 'cell_season_event_metrics.csv'
    event_path = output_dir / 'event_catalogue.csv'
    gov_path = output_dir / 'governorate_season_event_metrics.csv'
    nat_path = output_dir / 'national_season_event_metrics.csv'
    for path in [cell_path, event_path, gov_path, nat_path]:
        if path.exists(): path.unlink()

    total_event_rows = total_summary_rows = 0
    for season_start, season_end, idx in seasons:
        season_dates = dates.loc[idx, 'date'].reset_index(drop=True)
        season_data = arr[idx, :]
        summary_rows, event_rows = [], []
        for cell_id in range(arr.shape[1]):
            x = np.asarray(season_data[:, cell_id], dtype=np.float32)
            seasonal_total = float(x.sum())
            for threshold, bridge, config in thresholds:
                events, wet = event_runs(x, threshold, bridge)
                top = max((e['event_precip_mm'] for e in events), default=0.0)
                summary_rows.append({
                    'season': f'{season_start}-{season_end}', 'season_start_year': season_start,
                    'cell_id': cell_id, 'threshold_mm_day': threshold, 'gap_bridge_days': 1 if bridge else 0,
                    'configuration': config, 'season_precip_mm': seasonal_total,
                    'wet_days': int(wet.sum()), 'wet_day_frequency_pct': float(wet.mean() * 100),
                    'event_count': len(events), 'mean_event_duration_days': float(np.mean([e['duration_days'] for e in events])) if events else 0.0,
                    'median_event_duration_days': float(np.median([e['duration_days'] for e in events])) if events else 0.0,
                    'longest_event_duration_days': max((e['duration_days'] for e in events), default=0),
                    'mean_event_precip_mm': float(np.mean([e['event_precip_mm'] for e in events])) if events else 0.0,
                    'max_event_precip_mm': top,
                    'max_event_peak_daily_mm': max((e['peak_daily_mm'] for e in events), default=0.0),
                    'top_event_share_season_pct': top / seasonal_total * 100 if seasonal_total > 0 else 0.0,
                    'longest_dry_spell_days': longest_run(wet, False),
                    'mean_interevent_dry_days': float(np.mean([events[j+1]['start_index'] - events[j]['end_index'] - 1 for j in range(len(events)-1)])) if len(events) > 1 else np.nan,
                })
                for event_no, e in enumerate(events, 1):
                    event_rows.append({
                        'season': f'{season_start}-{season_end}', 'cell_id': cell_id,
                        'threshold_mm_day': threshold, 'configuration': config, 'event_number': event_no,
                        'start_date': season_dates.iloc[e['start_index']].date().isoformat(),
                        'end_date': season_dates.iloc[e['end_index']].date().isoformat(),
                        'duration_days': e['duration_days'], 'wet_days': e['wet_days'],
                        'bridged_dry_days': e['bridged_dry_days'], 'event_precip_mm': e['event_precip_mm'],
                        'peak_daily_mm': e['peak_daily_mm'], 'season_precip_mm': seasonal_total,
                        'event_share_season_pct': e['event_precip_mm'] / seasonal_total * 100 if seasonal_total > 0 else 0.0,
                    })
        season_summary = pd.DataFrame(summary_rows).merge(admin_lookup, on='cell_id', how='left', validate='many_to_one').merge(grid_weights[['cell_id', 'cell_area_weight']], on='cell_id', validate='many_to_one')
        season_events = pd.DataFrame(event_rows).merge(admin_lookup, on='cell_id', how='left', validate='many_to_one')
        season_summary.to_csv(cell_path, mode='a', header=not cell_path.exists(), index=False)
        season_events.to_csv(event_path, mode='a', header=not event_path.exists(), index=False)
        total_summary_rows += len(season_summary); total_event_rows += len(season_events)

        gov_rows = []
        for keys, part in season_summary.groupby(['season', 'threshold_mm_day', 'configuration', 'adm1_name', 'adm1_pcode'], dropna=False):
            row = dict(zip(['season','threshold_mm_day','configuration','governorate','adm1_pcode'], keys))
            w = part.cell_area_weight.to_numpy()
            for metric in metrics:
                vals = part[metric].to_numpy(dtype=float); ok = np.isfinite(vals)
                row[metric + '_area_weighted_mean'] = float(np.average(vals[ok], weights=w[ok])) if ok.any() else np.nan
                row[metric + '_cell_median'] = float(np.median(vals[ok])) if ok.any() else np.nan
            row['cells'] = int(len(part)); gov_rows.append(row)
        pd.DataFrame(gov_rows).to_csv(gov_path, mode='a', header=not gov_path.exists(), index=False)

        nat_rows = []
        for keys, part in season_summary.groupby(['season','threshold_mm_day','configuration']):
            row = dict(zip(['season','threshold_mm_day','configuration'], keys)); w = part.cell_area_weight.to_numpy()
            for metric in metrics:
                vals = part[metric].to_numpy(dtype=float); ok = np.isfinite(vals)
                row[metric + '_area_weighted_mean'] = float(np.average(vals[ok], weights=w[ok])) if ok.any() else np.nan
                row[metric + '_cell_median'] = float(np.median(vals[ok])) if ok.any() else np.nan
            row['cells'] = int(len(part)); nat_rows.append(row)
        pd.DataFrame(nat_rows).to_csv(nat_path, mode='a', header=not nat_path.exists(), index=False)
        print(f'Completed season {season_start}-{season_end}: {len(idx)} days; cell rows={len(season_summary)}; events={len(season_events)}', flush=True)
        del season_summary, season_events, summary_rows, event_rows, gov_rows, nat_rows

    info = {
        'product': 'CHIRPS v3.0 daily RNL final', 'period': '2001-10-01 to 2025-04-30',
        'seasons': 24, 'days': int(arr.shape[0]), 'cells': int(arr.shape[1]),
        'thresholds_mm_day': [0.1, 1.0, 5.0], 'gap_bridge_sensitivity': 'one-day bridge only at 1.0 mm/day',
        'event_definition': 'A wet day is precipitation >= threshold. Events are consecutive wet-day runs; bridge sensitivity joins two wet runs separated by exactly one sub-threshold day. Event amount sums all daily precipitation between event start and end.',
        'caveat': 'RNL daily timing is ERA5-driven disaggregation of pentadal CHIRPS v3 totals, not independent daily gauge observation or daily gauge validation. Season boundaries censor events and dry spells. Cell summaries are descriptive; governorate and national summaries use cosine-latitude cell-area proxy weights and are not uncertainty estimates.',
        'governorate_join': 'OCHA/HDX Syria COD-AB ADM1 point-in-polygon join of cell centres; one unique governorate per cell required.',
        'rows': {'cell_season': total_summary_rows, 'events': total_event_rows}
    }
    (output_dir / 'analysis_metadata.json').write_text(__import__('json').dumps(info, indent=2), encoding='utf-8')
    print('OUTPUT', info, flush=True)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-dir', type=Path, default=DEFAULT_DATA)
    ap.add_argument('--output-dir', type=Path, default=DEFAULT_OUT)
    ap.add_argument('--boundary', type=Path, default=ROOT / 'data/external/hdx_cod_ab_syr/syr_admin1.geojson')
    args = ap.parse_args()
    run(args.data_dir, args.output_dir, args.boundary)
