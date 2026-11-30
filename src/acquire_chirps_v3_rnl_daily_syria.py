#!/usr/bin/env python3
"""Acquire daily CHIRPS v3 RNL COGs and extract the Syria ADM0 footprint."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import time
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask, geometry_window

ROOT = Path(__file__).resolve().parents[1]
COLLECTION_URL = "https://data.source.coop/wfp/chirps-rnl-daily/collection.geoparquet"
DEFAULT_BOUNDARY = ROOT / "data/external/hdx_cod_ab_syr/syr_admin0.geojson"
DEFAULT_OUTPUT = ROOT / "data/external/chirps_v3_daily_rnl_syria"
NODATA = -9999.0


def expected_wet_season_dates(start_year: int, end_year: int) -> list[date]:
    """Return all dates from 1 October through 30 April for each winter."""
    if start_year > end_year:
        raise ValueError("start_year must be <= end_year")
    dates: list[date] = []
    for year in range(start_year, end_year + 1):
        dates.extend(pd.date_range(f"{year}-10-01", f"{year + 1}-04-30", freq="D").date)
    return dates


def audit_date_coverage(expected: list[date], available: list[date]) -> dict:
    """Audit missing and duplicate dates without silently filling gaps."""
    expected_set = set(expected)
    available_set = set(available)
    counts = Counter(available)
    duplicates = sorted(d for d, count in counts.items() if count > 1)
    return {
        "expected_count": len(expected),
        "available_expected_count": sum(d in available_set for d in expected),
        "missing_dates": sorted(expected_set - available_set),
        "duplicate_dates": duplicates,
        "unexpected_dates": sorted(available_set - expected_set),
    }


def load_collection(path: Path) -> pd.DataFrame:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(COLLECTION_URL, timeout=60) as response, path.open("wb") as out:
            out.write(response.read())
    frame = pd.read_parquet(path)
    frame["date"] = pd.to_datetime(frame["datetime"], utc=True).dt.date
    frame["asset_href"] = frame["assets"].map(lambda x: x["band"]["href"])
    return frame


def make_grid(boundary_path: Path, first_href: str):
    boundary = gpd.read_file(boundary_path)
    if boundary.empty:
        raise ValueError(f"Empty boundary: {boundary_path}")
    if boundary.crs is None:
        raise ValueError("Syria ADM0 boundary has no CRS")
    boundary = boundary.to_crs("EPSG:4326")
    geometries = [geom.__geo_interface__ for geom in boundary.geometry if geom is not None and not geom.is_empty]
    if not geometries:
        raise ValueError("Syria ADM0 boundary contains no valid geometries")
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_MULTIRANGE="YES"):
        with rasterio.open("/vsicurl/" + first_href) as ds:
            validate_raster(ds)
            window = geometry_window(ds, geometries).round_offsets().round_lengths()
            transform = ds.window_transform(window)
            inside = geometry_mask(geometries, out_shape=(int(window.height), int(window.width)), transform=transform, invert=True, all_touched=False)
            if not inside.any():
                raise ValueError("Boundary does not intersect the CHIRPS raster")
            rows, cols = np.where(inside)
            global_rows = rows + int(window.row_off)
            global_cols = cols + int(window.col_off)
            xs, ys = rasterio.transform.xy(ds.transform, global_rows, global_cols, offset="center")
            grid = pd.DataFrame({"cell_id": np.arange(len(rows), dtype=np.int32), "raster_row": global_rows, "raster_col": global_cols, "longitude": xs, "latitude": ys})
            return window, inside, grid, ds.transform, ds.crs.to_string(), (ds.width, ds.height)


def validate_raster(ds) -> None:
    if ds.count != 1 or ds.width != 7200 or ds.height != 2400:
        raise ValueError(f"Unexpected raster dimensions/bands: {ds.width}x{ds.height}, bands={ds.count}")
    if ds.crs is None or ds.crs.to_epsg() != 4326:
        raise ValueError(f"Unexpected raster CRS: {ds.crs}")
    if not np.allclose(ds.res, (0.05, 0.05), atol=1e-8):
        raise ValueError(f"Unexpected raster resolution: {ds.res}")
    if ds.nodata != NODATA:
        raise ValueError(f"Unexpected nodata: {ds.nodata}")
    if not ds.is_tiled:
        raise ValueError("Expected cloud-optimised tiled GeoTIFF")


def acquire(args) -> int:
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    collection_path = Path(args.collection_path)
    frame = load_collection(collection_path)
    snapshot_path = output / "collection.geoparquet"
    if collection_path.resolve() != snapshot_path.resolve():
        shutil.copy2(collection_path, snapshot_path)
    collection_sha256 = hashlib.sha256(snapshot_path.read_bytes()).hexdigest()
    expected = expected_wet_season_dates(args.start_year, args.end_year)
    available = frame["date"].tolist()
    audit = audit_date_coverage(expected, available)
    if audit["missing_dates"] or audit["duplicate_dates"]:
        raise RuntimeError(f"STAC calendar is incomplete/duplicated: {audit}")
    lookup = frame.set_index("date")["asset_href"].to_dict()
    selected_dates = expected[:args.max_days] if args.max_days else expected
    items = [(d, lookup[d]) for d in selected_dates]
    print(f"STAC dates: {len(frame)} unique; target dates: {len(expected)}; missing: 0; selected for this run: {len(items)}")
    print(f"Target: {selected_dates[0]} through {selected_dates[-1]}")
    if args.dry_run:
        return 0

    window, inside, grid, base_transform, base_crs, base_shape = make_grid(Path(args.boundary), items[0][1])
    n_cells = int(inside.sum())
    values_path = output / "daily_precipitation_mm.npy"
    manifest_path = output / "daily_manifest.csv"
    dates_path = output / "daily_dates.csv"
    grid_path = output / "grid_cells.csv"
    metadata_path = output / "metadata.json"

    if values_path.exists():
        values = np.lib.format.open_memmap(values_path, mode="r+")
        if values.shape != (len(expected), n_cells):
            raise ValueError(f"Existing array shape {values.shape} does not match {(len(expected), n_cells)}")
    else:
        values = np.lib.format.open_memmap(values_path, mode="w+", dtype="float32", shape=(len(expected), n_cells))
        values[:] = NODATA
        values.flush()
    if not grid_path.exists():
        grid.to_csv(grid_path, index=False)
    if not dates_path.exists():
        pd.DataFrame({"date": [d.isoformat() for d in expected], "array_row": np.arange(len(expected), dtype=np.int32)}).to_csv(dates_path, index=False)

    completed = set()
    if manifest_path.exists():
        old = pd.read_csv(manifest_path)
        completed = set(old.loc[old.status == "complete", "date"].astype(str))
    new_manifest = not manifest_path.exists()
    fields = ["date", "asset_href", "status", "inside_cells", "valid_cells", "missing_cells", "min_mm", "max_mm", "mean_mm", "elapsed_seconds", "error"]
    consecutive_failures = 0
    with manifest_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        if new_manifest:
            writer.writeheader()
        for index, (day, href) in enumerate(items):
            day_text = day.isoformat()
            if day_text in completed:
                continue
            started = time.monotonic()
            record = {"date": day_text, "asset_href": href, "status": "failed", "inside_cells": n_cells, "valid_cells": 0, "missing_cells": n_cells, "min_mm": "", "max_mm": "", "mean_mm": "", "elapsed_seconds": "", "error": ""}
            for attempt in range(1, args.retries + 1):
                try:
                    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_TIMEOUT="60", GDAL_HTTP_MAX_RETRY="3", GDAL_HTTP_RETRY_DELAY="1"):
                        with rasterio.open("/vsicurl/" + href) as ds:
                            validate_raster(ds)
                            if ds.transform != base_transform or ds.crs.to_string() != base_crs or (ds.width, ds.height) != base_shape:
                                raise ValueError("Raster grid changed within time series")
                            raw = ds.read(1, window=window).astype("float32", copy=False)
                    sample = raw[inside].copy()
                    valid = np.isfinite(sample) & (sample != NODATA)
                    if np.any(sample[valid] < 0):
                        raise ValueError("Negative precipitation values other than nodata")
                    sample[~valid] = NODATA
                    values[index, :] = sample
                    values.flush()
                    valid_values = sample[valid]
                    record.update({
                        "status": "complete" if valid.sum() == n_cells else "partial_missing",
                        "valid_cells": int(valid.sum()),
                        "missing_cells": int(n_cells - valid.sum()),
                        "min_mm": float(valid_values.min()) if valid_values.size else "",
                        "max_mm": float(valid_values.max()) if valid_values.size else "",
                        "mean_mm": float(valid_values.mean()) if valid_values.size else "",
                        "elapsed_seconds": round(time.monotonic() - started, 3),
                    })
                    break
                except Exception as exc:
                    record["error"] = f"attempt {attempt}: {type(exc).__name__}: {exc}"
                    if attempt < args.retries:
                        time.sleep(args.retry_backoff * attempt)
            writer.writerow(record)
            handle.flush()
            if record["status"] == "complete":
                consecutive_failures = 0
            else:
                consecutive_failures += 1
            if (index + 1) % 25 == 0 or index == len(items) - 1 or consecutive_failures:
                print(f"Progress {index + 1}/{len(items)}: {day_text} status={record['status']} valid={record['valid_cells']}/{n_cells}")
            if consecutive_failures >= args.max_consecutive_failures:
                print(f"Stopping after {consecutive_failures} consecutive incomplete/failed dates; rerun to resume.")
                break
            time.sleep(args.delay_seconds)

    values.flush()
    manifest = pd.read_csv(manifest_path).drop_duplicates("date", keep="last")
    target_manifest = manifest[manifest.date.isin([d.isoformat() for d in selected_dates])]
    summary = {
        "product": "CHIRPS v3.0 daily RNL final",
        "variant": "RNL; daily distribution of pentadal CHIRPS v3 totals using ERA5 reanalysis",
        "provider": "Climate Hazards Center; WFP Humanitarian Data Cube / Source Cooperative hosting",
        "source_collection": COLLECTION_URL,
        "collection_snapshot_file": snapshot_path.name,
        "collection_snapshot_sha256": collection_sha256,
        "license": "CC BY 4.0 (Source Cooperative collection documentation)",
        "citation_doi": "10.15780/G2JQ0P",
        "boundary": str(Path(args.boundary)),
        "boundary_source": "OCHA/HDX Syria COD-AB ADM0 GeoJSON",
        "crs": base_crs,
        "resolution_degrees": 0.05,
        "raster_shape": list(base_shape),
        "nodata": NODATA,
        "inside_boundary_cells": n_cells,
        "start_year": args.start_year,
        "end_year": args.end_year,
        "expected_days": len(expected),
        "selected_days_this_run": len(selected_dates),
        "complete_days_in_manifest": int((target_manifest.status == "complete").sum()),
        "partial_missing_days_in_manifest": int((target_manifest.status == "partial_missing").sum()),
        "failed_days_in_manifest": int((target_manifest.status == "failed").sum()),
        "daily_values_file": values_path.name,
        "manifest_file": manifest_path.name,
        "created_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "method_note": "Daily timing is derived by ERA5-based disaggregation of pentadal CHIRPS v3 totals; it is not independent daily gauge observation or daily gauge validation.",
    }
    metadata_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0 if summary["failed_days_in_manifest"] == 0 and summary["partial_missing_days_in_manifest"] == 0 else 2


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-year", type=int, default=2001)
    parser.add_argument("--end-year", type=int, default=2024)
    parser.add_argument("--max-days", type=int, default=0, help="Process only the first N selected days (pilot mode)")
    parser.add_argument("--delay-seconds", type=float, default=0.5)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--max-consecutive-failures", type=int, default=5)
    parser.add_argument("--retry-backoff", type=float, default=2.0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--collection-path", default=str(DEFAULT_OUTPUT / "collection.geoparquet"))
    parser.add_argument("--boundary", default=str(DEFAULT_BOUNDARY))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT))
    return parser.parse_args()


if __name__ == "__main__":
    raise SystemExit(acquire(parse_args()))
