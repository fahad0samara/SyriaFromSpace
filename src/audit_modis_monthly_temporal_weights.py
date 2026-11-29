"""Post-rebuild QA for monthly MOD13Q1 weighted calendar-day rasters."""
from __future__ import annotations

import calendar
import csv
import json
import re
from pathlib import Path

import numpy as np
import rasterio

ROOT = Path(__file__).resolve().parents[1]
RASTER_DIR = ROOT / "data/processed/modis_codab_monthly"
REPORT_DIR = ROOT / "outputs/reports"
EXPECTED_MONTHS = {
    f"{year}-{month:02d}"
    for year in range(2001, 2026)
    for month in (10, 11, 12, 1, 2, 3, 4)
    if (year, month) >= (2001, 10) and (year, month) <= (2025, 4)
}
TILES = {"h20v5", "h21v5"}


def main() -> int:
    files = sorted(RASTER_DIR.glob("VALID_DAYS_*.tif"))
    rows = []
    errors = []
    seen = set()
    for path in files:
        match = re.fullmatch(r"VALID_DAYS_(\d{4}-\d{2})_(h\d+v\d+)\.tif", path.name)
        if not match:
            errors.append(f"Unexpected filename: {path.name}")
            continue
        month, tile = match.groups()
        seen.add((month, tile))
        year, month_number = map(int, month.split("-"))
        month_days = calendar.monthrange(year, month_number)[1]
        with rasterio.open(path) as dataset:
            values = dataset.read(1, masked=True).compressed().astype("float64")
        if values.size:
            minimum = float(values.min())
            maximum = float(values.max())
            mean = float(values.mean())
            over_month = int(np.count_nonzero(values > month_days + 1e-5))
            negative = int(np.count_nonzero(values < -1e-5))
            nonfinite = int(np.count_nonzero(~np.isfinite(values)))
        else:
            minimum = maximum = mean = None
            over_month = negative = nonfinite = 0
            errors.append(f"No valid pixels: {path.name}")
        if over_month or negative or nonfinite:
            errors.append(f"{path.name}: max={maximum}, over_month_pixels={over_month}, negative_pixels={negative}, nonfinite_pixels={nonfinite}")
        rows.append({
            "month": month, "tile": tile, "month_days": month_days,
            "valid_pixel_count": int(values.size), "min_days": minimum,
            "mean_days": mean, "max_days": maximum,
            "over_month_pixel_count": over_month, "negative_pixel_count": negative,
            "nonfinite_pixel_count": nonfinite,
        })

    expected_pairs = {(month, tile) for month in EXPECTED_MONTHS for tile in TILES}
    missing = sorted(expected_pairs - seen)
    unexpected = sorted(seen - expected_pairs)
    if missing:
        errors.append(f"Missing month/tile rasters: {missing[:20]}")
    if unexpected:
        errors.append(f"Unexpected month/tile rasters: {unexpected[:20]}")

    counts = {
        prefix: len(list(RASTER_DIR.glob(f"{prefix}*.tif")))
        for prefix in ("NDVI_", "COUNT_", "VALID_DAYS_")
    }
    summary = {
        "valid_days_raster_count": len(files),
        "expected_valid_days_raster_count": len(expected_pairs),
        "expected_month_count": len(EXPECTED_MONTHS),
        "tile_count": len(TILES),
        "companion_raster_counts": counts,
        "max_valid_days": max((row["max_days"] for row in rows if row["max_days"] is not None), default=None),
        "over_month_raster_count": sum(row["over_month_pixel_count"] > 0 for row in rows),
        "over_month_pixel_count": sum(row["over_month_pixel_count"] for row in rows),
        "negative_pixel_count": sum(row["negative_pixel_count"] for row in rows),
        "nonfinite_pixel_count": sum(row["nonfinite_pixel_count"] for row in rows),
        "errors": errors,
        "status": "PASS" if not errors and len(files) == len(expected_pairs) and all(v == len(expected_pairs) for v in counts.values()) else "FAIL",
    }
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = REPORT_DIR / "modis_monthly_temporal_weight_audit.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else [])
        writer.writeheader()
        writer.writerows(rows)
    json_path = REPORT_DIR / "modis_monthly_temporal_weight_audit_summary.json"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("CSV", csv_path.relative_to(ROOT))
    print("JSON", json_path.relative_to(ROOT))
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
