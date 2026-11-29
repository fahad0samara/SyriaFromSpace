"""Quantify CHIRPS v3 station support around the extreme coastal/mountain pixels."""
from __future__ import annotations

import csv
import json
import math
import pathlib

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = ROOT / "data/external/chirps_v3_diagnostics"
REPORTS = ROOT / "outputs/reports"
CASES = [
    {
        "case_id": "dec2012_monthly_max",
        "period": "2012-12",
        "months": [(2012, 12)],
        "lon": 36.22500322200358,
        "lat": 35.32499963231385,
    },
    {
        "case_id": "winter_2002_2003_max",
        "period": "2002-10 to 2003-04",
        "months": [(2002, m) for m in range(10, 13)] + [(2003, m) for m in range(1, 5)],
        "lon": 36.22500322200358,
        "lat": 35.32499963231385,
    },
    {
        "case_id": "winter_2018_2019_max",
        "period": "2018-10 to 2019-04",
        "months": [(2018, m) for m in range(10, 13)] + [(2019, m) for m in range(1, 5)],
        "lon": 36.22500322200358,
        "lat": 35.27499963156879,
    },
]


def read_station_list(path):
    """Read CHC CSVs while preserving unquoted commas in station_name."""
    rows, repaired = [], 0
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            if len(row) > len(header):
                row = row[: len(header) - 1] + [",".join(row[len(header) - 1 :])]
                repaired += 1
            elif len(row) < len(header):
                row += [""] * (len(header) - len(row))
            rows.append(row)
    return pd.DataFrame(rows, columns=header), repaired


def haversine_distances(lon0, lat0, lons, lats):
    radius = 6371.0088
    p0 = math.radians(lat0)
    p = np.radians(lats.astype(float))
    dl = np.radians(lons.astype(float) - lon0)
    dp = p - p0
    a = np.sin(dp / 2) ** 2 + math.cos(p0) * np.cos(p) * np.sin(dl / 2) ** 2
    return 2 * radius * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def density_stats(path, lon, lat, prefix, radii):
    out = {}
    with rasterio.open(path) as ds:
        row, col = ds.index(lon, lat)
        for radius in radii:
            r0, r1 = max(0, row - radius), min(ds.height, row + radius + 1)
            c0, c1 = max(0, col - radius), min(ds.width, col + radius + 1)
            arr = ds.read(1, window=Window(c0, r0, c1 - c0, r1 - r0)).astype("float64")
            valid = np.isfinite(arr)
            vals = arr[valid]
            label = f"{2 * radius + 1}x{2 * radius + 1}"
            out[f"{prefix}_{label}_sum"] = float(vals.sum()) if vals.size else math.nan
            out[f"{prefix}_{label}_max"] = float(vals.max()) if vals.size else math.nan
            out[f"{prefix}_{label}_nonzero_cells"] = int(np.count_nonzero(vals > 0)) if vals.size else 0
            if radius == 0:
                out[f"{prefix}_pixel_count"] = float(arr[0, 0])
        out[f"{prefix}_pixel_size_deg"] = abs(float(ds.transform.a))
    return out


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    monthly_rows, nearest_rows = [], []
    for case in CASES:
        lon0, lat0 = case["lon"], case["lat"]
        for year, month in case["months"]:
            ym = f"{year}.{month:02d}"
            station_path = BASE / "stations_used_monthly" / f"global.stationsUsed.v3.{ym}.csv"
            if not station_path.exists():
                raise FileNotFoundError(station_path)
            stations, repaired_station_names = read_station_list(station_path)
            raw_station_rows = int(len(stations))
            stations["latitude"] = pd.to_numeric(stations["latitude"], errors="coerce")
            stations["longitude"] = pd.to_numeric(stations["longitude"], errors="coerce")
            stations = stations.dropna(subset=["latitude", "longitude"]).copy()
            stations["country_name"] = stations["country_name"].fillna("Unknown").astype(str).str.strip()
            stations["station_name"] = stations["station_name"].fillna("Unknown").astype(str).str.strip()
            stations["country_seqnum"] = stations["country_seqnum"].fillna("")
            stations = stations.drop_duplicates(
                subset=["latitude", "longitude", "country_name", "station_name"]
            ).copy()
            unique_station_records = int(len(stations))
            stations["distance_km"] = haversine_distances(
                lon0, lat0, stations["longitude"].to_numpy(), stations["latitude"].to_numpy()
            )

            within150 = stations[stations["distance_km"] <= 150].copy()
            by_country = (
                within150.groupby("country_name").size().sort_values(ascending=False).to_dict()
            )
            syria_mask = stations["country_name"].str.contains("syria", case=False, na=False)

            density05 = density_stats(
                BASE / "station_density" / "p05" / f"v3.stn_density.{ym}.tif",
                lon0, lat0, "p05", [0, 1, 2, 5, 12],
            )
            density25 = density_stats(
                BASE / "station_density" / "p25" / f"v3.stn_density.{ym}.tif",
                lon0, lat0, "p25", [0, 1, 2],
            )

            nearest = stations.sort_values("distance_km").head(10)
            nearest_station = nearest.iloc[0] if len(nearest) else None
            for rank, (_, station) in enumerate(nearest.iterrows(), start=1):
                nearest_rows.append({
                    "case_id": case["case_id"],
                    "period": case["period"],
                    "month": f"{year}-{month:02d}",
                    "rank": rank,
                    "distance_km": float(station["distance_km"]),
                    "station_name": station["station_name"],
                    "country_name": station["country_name"],
                    "country_seqnum": station["country_seqnum"],
                    "latitude": float(station["latitude"]),
                    "longitude": float(station["longitude"]),
                })

            row = {
                "case_id": case["case_id"],
                "period": case["period"],
                "month": f"{year}-{month:02d}",
                "target_lon": lon0,
                "target_lat": lat0,
                "station_list_rows_raw": raw_station_rows,
                "station_records_unique_by_coordinates": unique_station_records,
                "station_name_rows_repaired_for_unquoted_commas": int(repaired_station_names),
                "stations_used_in_syria": int(syria_mask.sum()),
                "stations_within_25km": int((stations["distance_km"] <= 25).sum()),
                "stations_within_50km": int((stations["distance_km"] <= 50).sum()),
                "stations_within_100km": int((stations["distance_km"] <= 100).sum()),
                "stations_within_150km": int((stations["distance_km"] <= 150).sum()),
                "syria_stations_within_150km": int(((stations["distance_km"] <= 150) & syria_mask).sum()),
                "nearest_station_km": float(nearest_station["distance_km"]) if nearest_station is not None else math.nan,
                "nearest_station_name": str(nearest_station["station_name"]) if nearest_station is not None else "",
                "nearest_station_country": str(nearest_station["country_name"]) if nearest_station is not None else "",
                "nearest_station_country_seqnum": nearest_station["country_seqnum"] if nearest_station is not None else "",
                "countries_within_150km": json.dumps(by_country, ensure_ascii=False, sort_keys=True),
                "station_list_file": station_path.name,
            }
            row.update(density05)
            row.update(density25)
            monthly_rows.append(row)

    monthly = pd.DataFrame(monthly_rows)
    nearest = pd.DataFrame(nearest_rows)
    monthly.to_csv(REPORTS / "chirps_v3_station_support_monthly.csv", index=False)
    nearest.to_csv(REPORTS / "chirps_v3_nearest_stations.csv", index=False)

    summary = monthly.groupby(["case_id", "period"], as_index=False).agg(
        months=("month", "count"),
        mean_stations_used_in_syria=("stations_used_in_syria", "mean"),
        min_stations_used_in_syria=("stations_used_in_syria", "min"),
        max_stations_used_in_syria=("stations_used_in_syria", "max"),
        mean_stations_within_50km=("stations_within_50km", "mean"),
        min_stations_within_50km=("stations_within_50km", "min"),
        max_stations_within_50km=("stations_within_50km", "max"),
        mean_stations_within_150km=("stations_within_150km", "mean"),
        min_stations_within_150km=("stations_within_150km", "min"),
        max_stations_within_150km=("stations_within_150km", "max"),
        mean_nearest_station_km=("nearest_station_km", "mean"),
        mean_p05_1x1_count=("p05_pixel_count", "mean"),
        mean_p05_25x25_sum=("p05_25x25_sum", "mean"),
        mean_p25_1x1_count=("p25_pixel_count", "mean"),
        mean_p25_5x5_sum=("p25_5x5_sum", "mean"),
    )
    summary.to_csv(REPORTS / "chirps_v3_station_support_summary.csv", index=False)
    print("MONTHLY_ROWS", len(monthly), "NEAREST_ROWS", len(nearest),
          "SUMMARY_ROWS", len(summary), flush=True)
    for _, r in summary.iterrows():
        print(
            "CASE", r["case_id"],
            "SYRIA_STATIONS", round(r["mean_stations_used_in_syria"], 2),
            "WITHIN_50KM", round(r["mean_stations_within_50km"], 2),
            "WITHIN_150KM", round(r["mean_stations_within_150km"], 2),
            "NEAREST_KM", round(r["mean_nearest_station_km"], 1),
            "P05_LOCAL_SUM", round(r["mean_p05_25x25_sum"], 1),
            flush=True,
        )


if __name__ == "__main__":
    main()
