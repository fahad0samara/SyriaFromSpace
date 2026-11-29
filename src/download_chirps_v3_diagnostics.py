"""Download CHIRPS v3 monthly station-support diagnostics for extreme-pixel periods."""
from __future__ import annotations

import concurrent.futures
import datetime as dt
import hashlib
import json
import pathlib
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/diagnostics"
OUT = ROOT / "data/external/chirps_v3_diagnostics"
REPORT = ROOT / "outputs/reports/chirps_v3_diagnostics_download_manifest.json"
MONTHS = (
    [(2012, 12)]
    + [(2002, m) for m in range(10, 13)]
    + [(2003, m) for m in range(1, 5)]
    + [(2018, m) for m in range(10, 13)]
    + [(2019, m) for m in range(1, 5)]
)
COUNTRY_CHART = (
    f"{BASE}/stations-perMonth-byCountry/"
    "Syria.231.station.count.CHIRPS-v3.0.png"
)


def digest(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_one(item):
    url, relpath, expected_min = item
    path = OUT / relpath
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size >= expected_min:
        return {
            "path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "source_url": url,
            "size_bytes": path.stat().st_size,
            "sha256": digest(path),
            "status": "cached",
        }
    last_error = None
    for attempt in range(3):
        tmp = path.with_suffix(path.suffix + ".part")
        try:
            with requests.get(url, stream=True, timeout=(25, 120)) as response:
                response.raise_for_status()
                with tmp.open("wb") as f:
                    for block in response.iter_content(1024 * 1024):
                        if block:
                            f.write(block)
            if tmp.stat().st_size < expected_min:
                raise RuntimeError(f"unexpected size: {tmp.stat().st_size}")
            tmp.replace(path)
            return {
                "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                "source_url": url,
                "size_bytes": path.stat().st_size,
                "sha256": digest(path),
                "status": "downloaded",
            }
        except Exception as exc:
            last_error = exc
            tmp.unlink(missing_ok=True)
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Download failed: {url}: {last_error}")


def main():
    jobs = []
    for year, month in MONTHS:
        ym = f"{year}.{month:02d}"
        jobs.extend([
            (
                f"{BASE}/global_monthly_station_density/tifs/p05/v3.stn_density.{ym}.tif",
                f"station_density/p05/v3.stn_density.{ym}.tif",
                50_000,
            ),
            (
                f"{BASE}/global_monthly_station_density/tifs/p25/v3.stn_density.{ym}.tif",
                f"station_density/p25/v3.stn_density.{ym}.tif",
                10_000,
            ),
            (
                f"{BASE}/list_of_stations_used/monthly/global.stationsUsed.v3.{ym}.csv",
                f"stations_used_monthly/global.stationsUsed.v3.{ym}.csv",
                10_000,
            ),
            (
                f"{BASE}/global_monthly_qc_pngs/stn.gt.5xchirp.{ym}.png",
                f"qc_maps/stn.gt.5xchirp.{ym}.png",
                50_000,
            ),
            (
                f"{BASE}/chirps-n-stations_byCountry/Syria/Syria.{ym}.png",
                f"country_maps/Syria.{ym}.png",
                50_000,
            ),
        ])
    jobs.append((COUNTRY_CHART, "country_counts/Syria.231.station.count.CHIRPS-v3.0.png", 50_000))

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(download_one, job) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)
            print("FILE", result["status"], result["path"], result["size_bytes"], flush=True)

    results.sort(key=lambda x: x["path"])
    manifest = {
        "dataset": "CHIRPS v3.0 diagnostics: monthly station density, stations used, country maps, and QC maps",
        "producer": "Climate Hazards Center, UC Santa Barbara",
        "retrieval_date": dt.date.today().isoformat(),
        "periods": [f"{y}-{m:02d}" for y, m in MONTHS],
        "resolutions": ["0.05 degree", "0.25 degree"],
        "station_list_fields": ["latitude", "longitude", "country_seqnum", "country_name", "station_name"],
        "files_downloaded_or_cached": len(results),
        "files": results,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("MANIFEST", REPORT.relative_to(ROOT), "FILES", len(results),
          "TOTAL_BYTES", sum(x["size_bytes"] for x in results), flush=True)


if __name__ == "__main__":
    main()
