from pathlib import Path
from collections import Counter, defaultdict
import csv, json
from datetime import datetime, timezone
import rasterio

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "outputs" / "reports"
OUT.mkdir(parents=True, exist_ok=True)
records = []
for path in sorted(DATA.rglob("*.tif")):
    rel = path.relative_to(ROOT).as_posix()
    row = {"path": rel, "size_bytes": path.stat().st_size, "status": "ok", "crs": "", "width": "", "height": "", "bands": "", "dtypes": "", "nodata": "", "xres": "", "yres": "", "bounds": "", "transform": "", "block_shapes": "", "compression": "", "scales": "", "offsets": "", "area_or_point": "", "error": ""}
    try:
        with rasterio.open(path) as ds:
            row.update({
                "crs": str(ds.crs) if ds.crs else "",
                "width": ds.width, "height": ds.height, "bands": ds.count,
                "dtypes": ";".join(ds.dtypes),
                "nodata": str(ds.nodata),
                "xres": abs(ds.transform.a), "yres": abs(ds.transform.e),
                "bounds": ",".join(f"{v:.10g}" for v in ds.bounds),
                "transform": ",".join(f"{v:.12g}" for v in ds.transform[:6]),
                "block_shapes": ";".join(f"{a}x{b}" for a,b in ds.block_shapes),
                "compression": str(ds.compression),
                "scales": ";".join(str(v) for v in ds.scales),
                "offsets": ";".join(str(v) for v in ds.offsets),
                "area_or_point": ds.tags().get("AREA_OR_POINT", "")
            })
            if not ds.crs or ds.width <= 0 or ds.height <= 0 or ds.count <= 0:
                row["status"] = "metadata_warning"
    except Exception as exc:
        row["status"] = "unreadable"
        row["error"] = f"{type(exc).__name__}: {exc}"
    records.append(row)

csv_path = OUT / "raster_metadata_audit.csv"
with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(records[0].keys()) if records else ["path"])
    w.writeheader()
    w.writerows(records)

def counts(key):
    c = Counter(str(r[key]) for r in records)
    return dict(c.most_common())
summary = {
    "generated_utc": datetime.now(timezone.utc).isoformat(),
    "raster_count": len(records),
    "status_counts": counts("status"),
    "crs_counts": counts("crs"),
    "band_counts": counts("bands"),
    "dtype_counts": counts("dtypes"),
    "nodata_counts": counts("nodata"),
    "resolution_counts": counts("xres"),
    "by_dataset_folder": {},
    "unreadable": [r for r in records if r["status"] == "unreadable"],
    "metadata_warnings": [r for r in records if r["status"] == "metadata_warning"],
    "csv": "outputs/reports/raster_metadata_audit.csv"
}
folders = defaultdict(list)
for r in records:
    parts = r["path"].split("/")
    key = "/".join(parts[:3]) if len(parts) >= 3 else "/".join(parts[:2])
    folders[key].append(r)
for key, arr in folders.items():
    summary["by_dataset_folder"][key] = {
        "count": len(arr),
        "status_counts": dict(Counter(x["status"] for x in arr)),
        "crs_counts": dict(Counter(x["crs"] for x in arr)),
        "dimensions": dict(Counter(f"{x['width']}x{x['height']}" for x in arr)),
        "resolution": dict(Counter(f"{x['xres']}x{x['yres']}" for x in arr))
    }
(OUT / "raster_metadata_audit_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items() if k not in ("unreadable","metadata_warnings","by_dataset_folder")}, indent=2))
print("DATASET FOLDERS")
for k,v in summary["by_dataset_folder"].items():
    print(k, v)
if summary["unreadable"] or summary["metadata_warnings"]:
    print("EXCEPTIONS")
    print(json.dumps(summary["unreadable"] + summary["metadata_warnings"], indent=2))
