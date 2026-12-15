#!/usr/bin/env python3
"""Build a read-only, normalized governorate-season dataset for the unified web app.
Original source files are never modified.
"""
from __future__ import annotations
import csv, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "web/assets/unified/governorate_seasonal_indicators.json"
SOURCES = {
    "vegetation_rainfall": ROOT / "web/assets/governorate_winter_metrics.json",
    "integrated_climate": ROOT / "web/assets/climate_intelligence/climate_intelligence.json",
    "anomaly_watch": ROOT / "web/assets/drought_watch.json",
    "surface_temperature": ROOT / "web/assets/lst/modis_lst_governorate_winter_summary.csv",
}
GEOMETRY_SOURCE = SOURCES["integrated_climate"]

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def season_key(year: int) -> str:
    return f"{year}-{year + 1}"

def index_rows(rows, source_name, year_getter):
    out = {}
    for row in rows:
        pcode = row.get("adm1_pcode")
        if not pcode:
            raise ValueError(f"{source_name}: missing adm1_pcode")
        key = (pcode, season_key(int(year_getter(row))))
        if key in out:
            raise ValueError(f"{source_name}: duplicate key {key}")
        out[key] = row
    return out

def main():
    base = load_json(SOURCES["vegetation_rainfall"])
    climate_doc = load_json(SOURCES["integrated_climate"])
    drought_doc = load_json(SOURCES["anomaly_watch"])
    with SOURCES["surface_temperature"].open(encoding="utf-8-sig", newline="") as f:
        lst = list(csv.DictReader(f))

    indexed = {
        "vegetation_rainfall": index_rows(base, "vegetation_rainfall", lambda r: int(r["season"][:4])),
        "integrated_climate": index_rows(climate_doc["records"], "integrated_climate", lambda r: int(r["winter_season"][:4])),
        "anomaly_watch": index_rows(drought_doc["records"], "anomaly_watch", lambda r: int(r["winter_season"])),
        "surface_temperature": index_rows(lst, "surface_temperature", lambda r: int(r["season_start_year"])),
    }
    key_sets = {name: set(rows) for name, rows in indexed.items()}
    base_keys = key_sets["vegetation_rainfall"]
    for name, keys in key_sets.items():
        if keys != base_keys:
            raise ValueError(f"{name} key mismatch: missing={len(base_keys-keys)} extra={len(keys-base_keys)}")
    if len(base_keys) != 336:
        raise ValueError(f"Expected 336 governorate-season records, found {len(base_keys)}")

    features = climate_doc["geojson"].get("features", [])
    geometry_codes = {f.get("properties", {}).get("adm1_pcode") for f in features}
    governorate_codes = {k[0] for k in base_keys}
    if len(features) != 14 or geometry_codes != governorate_codes:
        raise ValueError(f"Geometry mismatch: features={len(features)} codes={len(geometry_codes)}")

    records = []
    for pcode, season in sorted(base_keys, key=lambda x: (x[1], x[0])):
        a = indexed["vegetation_rainfall"][(pcode, season)]
        b = indexed["integrated_climate"][(pcode, season)]
        c = indexed["anomaly_watch"][(pcode, season)]
        d = indexed["surface_temperature"][(pcode, season)]
        records.append({
            "adm1_pcode": pcode,
            "adm1_name": a["adm1_name"],
            "adm1_name_ar": a["adm1_name_ar"],
            "season": season,
            "vegetation_rainfall": a,
            "integrated_climate": b,
            "anomaly_watch": c,
            "surface_temperature": d,
        })

    input_hashes = {name: sha256(path) for name, path in SOURCES.items()}
    document = {
        "metadata": {
            "title": "Syria From Space ? Unified Governorate Seasonal Indicators",
            "schema_version": 1,
            "record_count": len(records),
            "governorate_count": len(governorate_codes),
            "season_count": len({k[1] for k in base_keys}),
            "season_start": "2001-2002",
            "season_end": "2024-2025",
            "join_key": ["adm1_pcode", "season_start_year"],
            "geometry_source": "HDX/OCHA COD-AB Syria ADM1 v02; analytical reference only",
            "source_files": {name: {"path": path.relative_to(ROOT).as_posix(), "sha256": input_hashes[name]} for name, path in SOURCES.items()},
            "interpretation_notes": [
                "MODIS NDVI is a vegetation spectral indicator, not crop yield.",
                "CHIRPS precipitation is gridded rainfall, not a station observation.",
                "MODIS LST is land-surface skin temperature, not 2-m air temperature.",
                "Strict-QA and detailed-review LST estimates are distinct and must not be mixed.",
                "The 2022-2023 integrated climate season contains one missing MODIS composite date; no interpolation was applied.",
                "Anomaly-watch z-score -1 is an exploratory flag, not a formal drought classification.",
            ],
        },
        "geojson": climate_doc["geojson"],
        "records": records,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUT.with_suffix(OUT.suffix + ".tmp")
    temp.write_text(json.dumps(document, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    json.loads(temp.read_text(encoding="utf-8"))
    temp.replace(OUT)
    print(json.dumps({"output": OUT.relative_to(ROOT).as_posix(), "bytes": OUT.stat().st_size, "sha256": sha256(OUT), "records": len(records), "governorates": len(governorate_codes), "seasons": len({k[1] for k in base_keys}), "all_source_key_sets_equal": True, "source_hashes": input_hashes}, ensure_ascii=True, indent=2))

if __name__ == "__main__":
    main()
