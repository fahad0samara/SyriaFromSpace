from pathlib import Path
import csv, json, hashlib, sys
ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "wapor_v3_aeti_syria_archive"
OUT_JSON = ROOT / "wapor_aeti_syria_archive_inventory_v1.json"
OUT_CSV = ROOT / "wapor_aeti_syria_archive_inventory_v1.csv"

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

rows = []
for manifest_path in sorted(ARCHIVE.glob("*.json")):
    if manifest_path.name.endswith(".json.tmp"):
        continue
    m = json.loads(manifest_path.read_text(encoding="utf-8"))
    tif = Path(m["output_file"])
    if not tif.is_file():
        raise FileNotFoundError(tif)
    digest = sha256(tif)
    if digest != m["output_sha256"]:
        raise RuntimeError(f"SHA-256 mismatch: {tif}")
    if tif.stat().st_size != int(m["output_size_bytes"]):
        raise RuntimeError(f"File size mismatch: {tif}")
    rows.append({
        "dataset_code": "FAO_WAPOR_V3_L2",
        "version_id": 6,
        "asset_role": "intermediate",
        "mapset": m["mapset"],
        "raster_code": m["raster_code"],
        "time_start": m["temporal_start"],
        "time_end": m["temporal_end"],
        "asset_uri": tif.resolve().as_uri(),
        "local_path": str(tif),
        "manifest_path": str(manifest_path),
        "media_type": "image/tiff",
        "file_format": "GeoTIFF",
        "file_size_bytes": tif.stat().st_size,
        "sha256": digest,
        "crs": m["source_raster"]["crs"],
        "width_px": m["columns"],
        "height_px": m["rows"],
        "nodata": m["nodata"],
        "scale_factor": m["source_scale_factor"],
        "add_offset": m["source_offset"],
        "unit": m["source_unit"],
        "valid_pixel_count": m["valid_pixel_count"],
        "valid_raw_min": m["valid_raw_min"],
        "valid_raw_max": m["valid_raw_max"],
        "source_url": m["source_url"],
        "source_size_bytes": m["source_size_bytes"],
        "source_version_hash": m["source_version_hash"],
        "boundary_sha256": m["boundary_sha256"],
        "processing_note": "National OCHA Admin0 polygon-clipped derivative of official FAO WaPOR global COG; raw values preserved."
    })
rows.sort(key=lambda x: x["time_start"])
if len(rows) != 252 or len({x["time_start"] for x in rows}) != 252:
    raise RuntimeError(f"Expected 252 unique scenes, found {len(rows)}")
doc = {
    "inventory_version": "1.0",
    "created_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
    "dataset_code": "FAO_WAPOR_V3_L2",
    "dataset_version_id": 6,
    "dataset_version_label": "v3-L2",
    "product": "L2-AETI-D",
    "period": ["2018-01-01", "2024-12-21"],
    "catalog_scene_count": 252,
    "local_scene_count": len(rows),
    "unique_temporal_starts": len({x["time_start"] for x in rows}),
    "asset_role": "intermediate",
    "boundary_source": "OCHA COD-AB Syria Admin0",
    "boundary_sha256": rows[0]["boundary_sha256"],
    "crs": "EPSG:4326",
    "dimensions": [6925, 5130],
    "nodata": -9999,
    "scale_factor": 0.1,
    "offset": 0,
    "unit": "mm/day",
    "raw_values_preserved": True,
    "total_local_bytes": sum(x["file_size_bytes"] for x in rows),
    "unique_sha256_count": len({x["sha256"] for x in rows}),
    "assets": rows,
    "limitations": [
        "These are national clipped derivatives, not local copies of the original global COG files.",
        "The global COGs were read by HTTP range requests; no local upstream COG SHA-256 is asserted.",
        "All local derivative files have SHA-256 hashes.",
        "Two batch-script fingerprints were recorded across the 252 runs: 36 early scenes and 216 later scenes. Both run groups succeeded; preserve this provenance caveat.",
        "The original global product license, release date and access date remain incomplete in dataset governance."
    ]
}
OUT_JSON.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
fields = list(rows[0].keys())
with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print(json.dumps({
    "json": str(OUT_JSON), "csv": str(OUT_CSV),
    "scene_count": len(rows), "unique_dates": len({x["time_start"] for x in rows}),
    "total_bytes": doc["total_local_bytes"],
    "unique_sha256": doc["unique_sha256_count"],
    "date_range": [rows[0]["time_start"], rows[-1]["time_start"]]
}, ensure_ascii=False))
