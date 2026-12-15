from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "external" / "chirps_v3_daily_rnl_syria"
ARRAY_PATH = DATA / "daily_precipitation_mm.npy"
DATES_PATH = DATA / "daily_dates.csv"
CELLS_PATH = DATA / "grid_cells.csv"
MANIFEST_PATH = DATA / "daily_manifest.csv"
OUT = ROOT / "outputs" / "reports"
OUT.mkdir(parents=True, exist_ok=True)
CSV_OUT = OUT / "chirps_v3_rnl_daily_seasonal_concentration_2026-12-14.csv"
JSON_OUT = OUT / "chirps_v3_rnl_daily_seasonal_concentration_2026-12-14_summary.json"

with DATES_PATH.open(encoding="utf-8-sig", newline="") as f:
    dates = [date.fromisoformat(r["date"]) for r in csv.DictReader(f)]
with CELLS_PATH.open(encoding="utf-8-sig", newline="") as f:
    cells = list(csv.DictReader(f))
with MANIFEST_PATH.open(encoding="utf-8-sig", newline="") as f:
    manifest = list(csv.DictReader(f))

arr = np.load(ARRAY_PATH, mmap_mode="r")
if arr.shape != (len(dates), len(cells)):
    raise ValueError(f"Array shape {arr.shape} does not match dates/cells {(len(dates), len(cells))}")
for i in range(len(dates) - 1):
    gap = (dates[i + 1] - dates[i]).days
    if gap == 1:
        continue
    if dates[i].month == 4 and dates[i].day == 30 and dates[i + 1].month == 10 and dates[i + 1].day == 1:
        continue  # deliberate May-September off-season gap
    raise ValueError(f"Unexpected date gap: {dates[i]} -> {dates[i + 1]}")
if len(manifest) != len(dates) or any(r["status"] != "complete" for r in manifest):
    raise ValueError("Manifest does not show complete coverage for every date")
if any(int(r["valid_cells"]) != len(cells) or int(r["missing_cells"]) != 0 for r in manifest):
    raise ValueError("Manifest contains incomplete spatial coverage")

lat = np.array([float(r["latitude"]) for r in cells], dtype="float64")
weights = np.cos(np.deg2rad(lat))
if np.any(weights <= 0):
    raise ValueError("Invalid latitude weights")

# Validate the stored cube's sentinel/non-finite values without materializing it all.
sentinel_count = 0
nonfinite_count = 0
minimum = float("inf")
maximum = float("-inf")
for start in range(0, arr.shape[0], 120):
    block = np.asarray(arr[start:start + 120])
    sentinel_count += int(np.count_nonzero(block == -9999.0))
    nonfinite_count += int(np.count_nonzero(~np.isfinite(block)))
    finite = block[np.isfinite(block) & (block != -9999.0)]
    if finite.size:
        minimum = min(minimum, float(finite.min()))
        maximum = max(maximum, float(finite.max()))
if sentinel_count or nonfinite_count or minimum < 0:
    raise ValueError(f"Unexpected values: nodata={sentinel_count}, nonfinite={nonfinite_count}, min={minimum}")

# Hydrological seasons run from October through September.
season_indices: dict[str, list[int]] = {}
for i, d in enumerate(dates):
    start_year = d.year if d.month >= 10 else d.year - 1
    label = f"{start_year}-{start_year + 1}"
    season_indices.setdefault(label, []).append(i)

records = []
for label, indices in sorted(season_indices.items()):
    block = np.asarray(arr[indices, :], dtype="float32")
    valid = np.isfinite(block) & (block != -9999.0)
    clean = np.where(valid, block, 0.0)
    cell_total = clean.sum(axis=0, dtype="float64")
    cell_wet_days = ((clean >= 1.0) & valid).sum(axis=0)
    cell_valid_days = valid.sum(axis=0)
    active = cell_total > 0
    cell_weights = weights * active
    total_weight = float(cell_weights.sum())
    if total_weight <= 0:
        raise ValueError(f"No valid precipitation for {label}")

    top_n = min(5, len(indices))
    top5 = np.partition(clean, len(indices) - top_n, axis=0)[-top_n:, :].sum(axis=0, dtype="float64")
    top10_n = min(10, len(indices))
    top10 = np.partition(clean, len(indices) - top10_n, axis=0)[-top10_n:, :].sum(axis=0, dtype="float64")
    daily_national_mean = np.average(clean, axis=1, weights=weights)
    season_total = float(np.average(cell_total, weights=weights))
    cell_top5_share = np.divide(top5, cell_total, out=np.zeros_like(top5), where=cell_total > 0)
    cell_top10_share = np.divide(top10, cell_total, out=np.zeros_like(top10), where=cell_total > 0)
    wet_days_mean = float(np.average(cell_wet_days, weights=weights))
    valid_days_mean = float(np.average(cell_valid_days, weights=weights))
    wet_day_intensity = float(np.average(np.divide(cell_total, cell_wet_days, out=np.zeros_like(cell_total), where=cell_wet_days > 0), weights=weights))
    top5_national_share = float(np.sort(daily_national_mean)[-top_n:].sum() / daily_national_mean.sum()) if daily_national_mean.sum() > 0 else 0.0
    top10_national_share = float(np.sort(daily_national_mean)[-top10_n:].sum() / daily_national_mean.sum()) if daily_national_mean.sum() > 0 else 0.0
    peak_local_idx = int(np.argmax(daily_national_mean))
    peak_date = dates[indices[peak_local_idx]].isoformat()
    start_date = dates[indices[0]]
    end_date = dates[indices[-1]]
    expected_days = (date(start_date.year + 1, 5, 1) - date(start_date.year, 10, 1)).days
    is_complete = len(indices) == expected_days and start_date.month == 10 and start_date.day == 1 and end_date.month == 4 and end_date.day == 30

    records.append({
        "hydrological_season": label,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "days_available": len(indices),
        "days_expected": expected_days,
        "season_complete": is_complete,
        "area_weighted_mean_total_mm": season_total,
        "area_weighted_mean_wet_days_ge1mm": wet_days_mean,
        "area_weighted_mean_wet_day_intensity_mm": wet_day_intensity,
        "mean_cell_top5_day_share": float(np.average(cell_top5_share, weights=cell_weights)),
        "mean_cell_top10_day_share": float(np.average(cell_top10_share, weights=cell_weights)),
        "national_top5_day_share": top5_national_share,
        "national_top10_day_share": top10_national_share,
        "max_national_daily_mean_mm": float(daily_national_mean[peak_local_idx]),
        "max_national_daily_mean_date": peak_date,
        "cells": len(cells),
        "area_weighted_valid_days_per_cell": valid_days_mean,
    })

with CSV_OUT.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)

complete = [r for r in records if r["season_complete"]]
summary = {
    "generated_utc": datetime.now(timezone.utc).isoformat(),
    "product": "CHIRPS v3.0 daily RNL final",
    "method_note": "Daily timing is derived by ERA5-based disaggregation of pentadal CHIRPS v3 totals. These are not independent daily gauge observations and do not constitute daily gauge validation.",
    "array_shape": list(arr.shape),
    "date_start": dates[0].isoformat(),
    "date_end": dates[-1].isoformat(),
    "continuous_daily_dates_within_wet_season": True,
    "temporal_coverage_note": "Each season covers 1 October through 30 April. May-September are not included; totals are wet-season totals, not full hydrological-year totals.",
    "complete_manifest_days": len(manifest),
    "complete_spatial_cells_per_day": len(cells),
    "nodata_sentinel_count": sentinel_count,
    "nonfinite_count": nonfinite_count,
    "valid_value_min_mm": minimum,
    "valid_value_max_mm": maximum,
    "season_count": len(records),
    "complete_seasons": len(complete),
    "partial_seasons": len(records) - len(complete),
    "highest_rainfall_complete_season": max(complete, key=lambda r: r["area_weighted_mean_total_mm"])["hydrological_season"],
    "lowest_rainfall_complete_season": min(complete, key=lambda r: r["area_weighted_mean_total_mm"])["hydrological_season"],
    "highest_top5_concentration_complete_season": max(complete, key=lambda r: r["mean_cell_top5_day_share"])["hydrological_season"],
    "lowest_top5_concentration_complete_season": min(complete, key=lambda r: r["mean_cell_top5_day_share"])["hydrological_season"],
    "csv": CSV_OUT.relative_to(ROOT).as_posix(),
    "seasons": records,
}
JSON_OUT.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in summary.items() if k != "seasons"}, indent=2, ensure_ascii=False))
print("SEASON TABLE")
for r in records:
    print(r["hydrological_season"], "complete=" + str(r["season_complete"]), "total_mm=", round(r["area_weighted_mean_total_mm"], 2), "top5_share=", round(r["mean_cell_top5_day_share"], 3), "wet_days=", round(r["area_weighted_mean_wet_days_ge1mm"], 1))
