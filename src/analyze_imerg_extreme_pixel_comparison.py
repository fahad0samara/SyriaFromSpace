"""Compare CHIRPS extreme pixels with NASA GPM IMERG Final monthly V07B.

IMERG Grid/precipitation is a monthly mean rate in mm/hr. Convert to depth by
multiplying by the exact calendar-month hours before seasonal summation.
HDF5 array order is (time, lon, lat); spatial matching uses the nearest 0.1°
cell centre and a separate 3x3 neighborhood diagnostic.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import math
import pathlib
import sys

import h5py
import numpy as np
import rasterio

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data/external/gpm_imerg_final_v07b"
REPORTS = ROOT / "outputs/reports"
sys.path.insert(0, str(ROOT / "src"))
from imerg_utils import month_hours, monthly_accumulation

CASES = [
    {
        "case_id": "dec2012_monthly_max",
        "period": "2012-12",
        "months": [(2012, 12)],
        "lon": 36.22500322200358,
        "lat": 35.32499963231385,
        "chirps_reference": "data/processed/chirps_codab_monthly/CHIRPS_2012-12.tif",
        "chirps_seasonal": None,
    },
    {
        "case_id": "winter_2002_2003_max",
        "period": "2002-10 to 2003-04",
        "months": [(2002, m) for m in range(10, 13)] + [(2003, m) for m in range(1, 5)],
        "lon": 36.22500322200358,
        "lat": 35.32499963231385,
        "chirps_reference": None,
        "chirps_seasonal": "data/processed/chirps_codab_winter/CHIRPSv3_PPT_OctApr_2002-2003.tif",
    },
    {
        "case_id": "winter_2018_2019_max",
        "period": "2018-10 to 2019-04",
        "months": [(2018, m) for m in range(10, 13)] + [(2019, m) for m in range(1, 5)],
        "lon": 36.22500322200358,
        "lat": 35.27499963156879,
        "chirps_reference": None,
        "chirps_seasonal": "data/processed/chirps_codab_winter/CHIRPSv3_PPT_OctApr_2018-2019.tif",
    },
]

OSDF_BASE = "https://osdf-director.osg-htc.org/ncar/gdex/d736000/gpm_3imergm_v07"


def file_for(year: int, month: int) -> pathlib.Path:
    return DATA / f"IMERG_{year}-{month:02d}_V07B.HDF5"


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def chirps_sample(relative_path: str, lon: float, lat: float) -> float:
    path = ROOT / relative_path
    with rasterio.open(path) as ds:
        value = float(next(ds.sample([(lon, lat)]))[0])
        if not math.isfinite(value) or value == ds.nodata or value < 0:
            return math.nan
        return value


def haversine_km(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    radius = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def read_month(path: pathlib.Path, lon0: float, lat0: float, year: int, month: int):
    with h5py.File(path, "r") as f:
        g = f["Grid"]
        lon = g["lon"][:]
        lat = g["lat"][:]
        ix = int(np.argmin(np.abs(lon - lon0)))
        iy = int(np.argmin(np.abs(lat - lat0)))
        lon_c, lat_c = float(lon[ix]), float(lat[iy])
        hours = month_hours(year, month)

        def cell(name):
            value = float(g[name][0, ix, iy])
            return value if math.isfinite(value) and value > -9000 else math.nan

        rate = cell("precipitation")
        if not math.isfinite(rate) or rate < 0:
            raise ValueError(f"Invalid IMERG precipitation at {year}-{month:02d}: {rate}")
        accumulation = monthly_accumulation(rate, year, month)

        x0, x1 = max(0, ix - 1), min(len(lon), ix + 2)
        y0, y1 = max(0, iy - 1), min(len(lat), iy + 2)
        neighborhood = g["precipitation"][0, x0:x1, y0:y1].astype("float64")
        neighborhood[(~np.isfinite(neighborhood)) | (neighborhood < 0)] = np.nan
        neighborhood *= hours

        header = f.attrs.get("FileHeader", b"")
        if isinstance(header, bytes):
            header = header.decode("utf-8", errors="replace")
        version = "V07B" if "ProductVersion=V07B" in str(header) else "unknown"

        return {
            "year": year,
            "month": month,
            "hours": hours,
            "rate_mm_hr": rate,
            "accumulation_mm": accumulation,
            "gauge_weight_pct": cell("gaugeRelativeWeighting"),
            "quality_index": cell("precipitationQualityIndex"),
            "random_error_mm_hr": cell("randomError"),
            "grid_lon": lon_c,
            "grid_lat": lat_c,
            "distance_km": haversine_km(lon0, lat0, lon_c, lat_c),
            "neighborhood_accumulations": neighborhood,
            "version": version,
            "source_file": path.name,
        }


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    summaries, details, manifest_files = [], [], {}
    for case in CASES:
        lon, lat = case["lon"], case["lat"]
        month_results = []
        neighborhood_sum = None
        weighted_gauge = weighted_qi = weighted_error = 0.0
        gauge_hours = qi_hours = error_hours = 0.0
        neighborhood_count = None
        for year, month in case["months"]:
            path = file_for(year, month)
            if not path.exists() or path.stat().st_size < 10_000_000:
                raise FileNotFoundError(f"Missing/incomplete IMERG monthly file: {path}")
            item = read_month(path, lon, lat, year, month)
            neighborhood = item.pop("neighborhood_accumulations")
            if neighborhood_sum is None:
                neighborhood_sum = np.zeros(neighborhood.shape, dtype="float64")
                neighborhood_count = np.zeros(neighborhood.shape, dtype="uint8")
            if neighborhood.shape != neighborhood_sum.shape:
                raise RuntimeError("IMERG neighborhood shape changed across months")
            valid_neighborhood = np.isfinite(neighborhood)
            neighborhood_sum += np.where(valid_neighborhood, neighborhood, 0.0)
            neighborhood_count += valid_neighborhood.astype("uint8")
            h = item["hours"]
            if math.isfinite(item["gauge_weight_pct"]):
                weighted_gauge += item["gauge_weight_pct"] * h
                gauge_hours += h
            if math.isfinite(item["quality_index"]):
                weighted_qi += item["quality_index"] * h
                qi_hours += h
            if math.isfinite(item["random_error_mm_hr"]):
                weighted_error += item["random_error_mm_hr"] * h
                error_hours += h

            chirps_month_path = f"data/processed/chirps_codab_monthly/CHIRPS_{year}-{month:02d}.tif"
            chirps_month = chirps_sample(chirps_month_path, lon, lat)
            details.append({
                "case_id": case["case_id"],
                "period": case["period"],
                "month": f"{year}-{month:02d}",
                "month_hours": h,
                "chirps_monthly_mm": chirps_month,
                "imerg_monthly_mean_rate_mm_hr": item["rate_mm_hr"],
                "imerg_monthly_accumulation_mm": item["accumulation_mm"],
                "chirps_to_imerg_ratio": chirps_month / item["accumulation_mm"] if math.isfinite(chirps_month) else math.nan,
                "imerg_gauge_relative_weight_pct": item["gauge_weight_pct"],
                "imerg_quality_index_equivalent_gauges_per_2p5deg": item["quality_index"],
                "imerg_random_error_mm_hr": item["random_error_mm_hr"],
                "imerg_grid_lon": item["grid_lon"],
                "imerg_grid_lat": item["grid_lat"],
                "nearest_cell_offset_km": item["distance_km"],
                "source_file": item["source_file"],
            })
            month_results.append(item)
            if path.name not in manifest_files:
                source_name = (
                    f"3B-MO.MS.MRG.3IMERG.{year}{month:02d}01-S000000-E235959."
                    f"{month:02d}.V07B.HDF5"
                )
                manifest_files[path.name] = {
                    "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                    "size_bytes": path.stat().st_size,
                    "sha256": sha256(path),
                    "source_url": f"{OSDF_BASE}/{year}/{source_name}",
                }

        imerg_total = sum(x["accumulation_mm"] for x in month_results)
        neighborhood_sum[neighborhood_count < len(month_results)] = np.nan
        neighborhood_values = neighborhood_sum[np.isfinite(neighborhood_sum)]
        neighborhood_values = neighborhood_values[neighborhood_values >= 0]
        chirps_monthly_sum = sum(
            chirps_sample(
                f"data/processed/chirps_codab_monthly/CHIRPS_{y}-{m:02d}.tif", lon, lat
            )
            for y, m in case["months"]
        )
        chirps_reference = (
            chirps_sample(case["chirps_reference"], lon, lat)
            if case["chirps_reference"]
            else chirps_sample(case["chirps_seasonal"], lon, lat)
        )
        if case["chirps_seasonal"] and not math.isclose(
            chirps_monthly_sum, chirps_reference, rel_tol=0, abs_tol=0.15
        ):
            raise RuntimeError(
                f"CHIRPS monthly/seasonal mismatch for {case['case_id']}: "
                f"{chirps_monthly_sum} vs {chirps_reference}"
            )
        summaries.append({
            "case_id": case["case_id"],
            "period": case["period"],
            "target_lon": lon,
            "target_lat": lat,
            "chirps_pixel_mm": chirps_reference,
            "chirps_monthly_sum_mm": chirps_monthly_sum,
            "imerg_nearest_cell_total_mm": imerg_total,
            "chirps_to_imerg_ratio": chirps_reference / imerg_total,
            "difference_chirps_minus_imerg_mm": chirps_reference - imerg_total,
            "imerg_3x3_min_mm": float(neighborhood_values.min()),
            "imerg_3x3_median_mm": float(np.median(neighborhood_values)),
            "imerg_3x3_max_mm": float(neighborhood_values.max()),
            "imerg_grid_lon": month_results[0]["grid_lon"],
            "imerg_grid_lat": month_results[0]["grid_lat"],
            "nearest_cell_offset_km": month_results[0]["distance_km"],
            "imerg_hour_weighted_mean_gauge_relative_weight_pct": weighted_gauge / gauge_hours if gauge_hours else math.nan,
            "imerg_hour_weighted_mean_quality_index_equivalent_gauges_per_2p5deg": weighted_qi / qi_hours if qi_hours else math.nan,
            "imerg_hour_weighted_mean_random_error_mm_hr": weighted_error / error_hours if error_hours else math.nan,
            "months_compared": len(month_results),
            "product_version": month_results[0]["version"],
            "product": "GPM IMERG Final monthly V07B",
            "method": "Monthly mean rate (mm/hr) × exact calendar-month hours; seasonal sum; nearest 0.1° cell",
            "comparison_limit": "Different grid sizes; nearest-cell comparison, not collocated gauges or pixel-equivalent validation",
        })

    def write_csv(path, rows):
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    write_csv(REPORTS / "imerg_chirps_extreme_pixel_comparison.csv", summaries)
    write_csv(REPORTS / "imerg_chirps_monthly_details.csv", details)
    manifest = {
        "dataset": "GPM IMERG Final Precipitation L3 1 month 0.1 degree V07B",
        "dataset_doi": "10.5067/GPM/IMERG/3B-MONTH/07",
        "archive": "NSF NCAR Geoscience Data Exchange (GDEX), dataset d736000",
        "archive_doi": "10.5065/KRNV-Y644",
        "access_method": "Open Science Data Federation HTTPS",
        "retrieval_date": dt.date.today().isoformat(),
        "variable": "Grid/precipitation",
        "native_units": "mm/hr",
        "monthly_conversion": "mean rate × exact number of hours in the calendar month",
        "grid_dimensions": "time, lon, lat; 3600 × 1800 at 0.1 degree",
        "files": list(manifest_files.values()),
    }
    (REPORTS / "imerg_v07b_download_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    print("SUMMARY_ROWS", len(summaries), "MONTH_DETAIL_ROWS", len(details),
          "FILES", len(manifest_files), flush=True)
    for row in summaries:
        print("CASE", row["case_id"],
              "CHIRPS_MM", round(row["chirps_pixel_mm"], 1),
              "IMERG_MM", round(row["imerg_nearest_cell_total_mm"], 1),
              "RATIO", round(row["chirps_to_imerg_ratio"], 2),
              "3X3_MEDIAN", round(row["imerg_3x3_median_mm"], 1), flush=True)


if __name__ == "__main__":
    main()
