from __future__ import annotations
import argparse, csv, hashlib, json, os, platform, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
import requests
import rasterio
from rasterio.windows import from_bounds
from rasterio.windows import transform as window_transform
from rasterio.features import geometry_mask
from shapely.geometry import shape

API = "https://data.apps.fao.org/gismgr/api/v2/catalog/workspaces/WAPOR-3/mapsets"
LAYER = "L2-E-D"
COMPONENT = "E"
DB = {"host": "127.0.0.1", "port": "55440", "user": "postgres", "dbname": "syria_national_dev"}
VERSION_ID = 6
ROOT = Path(__file__).resolve().parents[1]
REPORTS = Path(__file__).resolve().parent
BOUNDARY = ROOT / "admin_boundaries" / "extracted" / "syr_admin0.geojson"
OUTDIR = REPORTS / "wapor_v3_e_syria_archive"
STATE = OUTDIR / "catalog_and_progress"
CATALOG_JSON = STATE / "wapor_v3_l2_e_d_catalog_2018_2024.json"
CATALOG_CSV = STATE / "wapor_v3_l2_e_d_catalog_2018_2024.csv"

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def sqlq(v):
    return "'" + str(v).replace("'", "''") + "'"

def jsonq(v):
    return sqlq(json.dumps(v, ensure_ascii=False, separators=(",", ":"))) + "::jsonb"

def psql(sql: str, tuples: bool = True) -> str:
    cmd = ["psql", "-X", "-v", "ON_ERROR_STOP=1", "-h", DB["host"], "-p", DB["port"],
           "-U", DB["user"], "-d", DB["dbname"]]
    if tuples:
        cmd += ["-At"]
    cmd += ["-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip() or "psql failed")
    return r.stdout.strip()

def collect_catalog(refresh: bool = False):
    STATE.mkdir(parents=True, exist_ok=True)
    if CATALOG_JSON.exists() and not refresh:
        doc = json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
        return doc["selected_scenes"], doc
    url = f"{API}/{LAYER}/rasters"
    items, pages = [], 0
    session = requests.Session()
    while url:
        response = session.get(url, timeout=(30, 120))
        response.raise_for_status()
        payload = response.json()["response"]
        items.extend(payload.get("items", []))
        url = next((x["href"] for x in payload.get("links", []) if x.get("rel") == "next"), None)
        pages += 1
        if pages > 40:
            raise RuntimeError("Catalog pagination exceeded 40 pages")
    selected = []
    for item in items:
        dims = item.get("dimensions") or []
        member = dims[0].get("member", {}) if dims else {}
        start = member.get("startDate")
        if start and "2018-01-01" <= start <= "2024-12-31":
            if item.get("mapsetCode") != LAYER:
                raise RuntimeError("Unexpected mapset in catalog")
            selected.append(item)
    selected.sort(key=lambda x: x["dimensions"][0]["member"]["startDate"])
    dates = [x["dimensions"][0]["member"]["startDate"] for x in selected]
    if len(selected) != 252 or len(set(dates)) != 252:
        raise RuntimeError(f"Expected 252 unique 2018-2024 dekads; found {len(selected)} scenes / {len(set(dates))} dates")
    if any(x.get("measureUnit") != "mm/day" or float(x.get("scale", 0)) != 0.1 for x in selected):
        raise RuntimeError("Unexpected WaPOR component unit or scale factor")
    doc = {
        "catalog_url": f"{API}/{LAYER}/rasters",
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "mapset": LAYER, "selected_period": ["2018-01-01", "2024-12-31"],
        "catalog_items_all_years": len(items), "pagination_pages": pages,
        "selected_scene_count": len(selected), "unique_start_dates": len(set(dates)),
        "selection_rule": "dekad startDate from 2018-01-01 through 2024-12-31 inclusive",
        "selected_scenes": selected
    }
    tmp = CATALOG_JSON.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, CATALOG_JSON)
    with CATALOG_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["start_date", "end_date", "raster_code", "download_url", "source_size_bytes",
                    "source_updated", "scale", "offset", "unit", "measure"])
        for x in selected:
            m = x["dimensions"][0]["member"]
            w.writerow([m["startDate"], m["endDate"], x["code"], x["downloadUrl"],
                        x.get("size", {}).get("bytes"), x.get("updated"), x.get("scale"),
                        x.get("offset"), x.get("measureUnit"), x.get("measureCaption")])
    return selected, doc

def validate_boundary():
    if not BOUNDARY.is_file():
        raise FileNotFoundError(BOUNDARY)
    doc = json.loads(BOUNDARY.read_text(encoding="utf-8"))
    crs_name = doc.get("crs", {}).get("properties", {}).get("name")
    if crs_name not in ("urn:ogc:def:crs:OGC:1.3:CRS84", "urn:ogc:def:crs:EPSG::4326"):
        raise RuntimeError(f"Unexpected boundary CRS: {crs_name}")
    features = doc.get("features", [])
    if len(features) != 1 or features[0].get("properties", {}).get("adm0_pcode") != "SYR":
        raise RuntimeError("Expected one OCHA Syria Admin0 feature")
    geom = shape(features[0]["geometry"])
    if geom.is_empty or not geom.is_valid:
        raise RuntimeError("Syria boundary geometry is empty or invalid")
    return geom, geom.bounds, sha256(BOUNDARY), features[0]["properties"]

def scene_identity(item):
    m = item["dimensions"][0]["member"]
    version = {
        "code": item["code"], "updated": item.get("updated"),
        "created": item.get("created"), "source_size": item.get("size", {}).get("bytes"),
        "scale": item.get("scale"), "offset": item.get("offset"),
        "unit": item.get("measureUnit"), "url": item["downloadUrl"]
    }
    version_hash = hashlib.sha256(json.dumps(version, sort_keys=True).encode()).hexdigest()[:10]
    return m, version, version_hash

def paths_for(item, version_hash):
    code = item["code"].replace(".", "_")
    return OUTDIR / f"{code}_syria_admin0_{version_hash}.tif"

def raster_clip(item, geom, bounds, boundary_hash, out: Path):
    meta = item
    member, version, version_hash = scene_identity(item)
    url = item["downloadUrl"]
    tmp = out.with_name(out.stem + ".part.tif")
    if tmp.exists():
        tmp.unlink()
    west, south, east, north = bounds
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                      CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
                      GDAL_HTTP_MULTIRANGE="YES",
                      GDAL_HTTP_MAX_RETRY="3",
                      GDAL_HTTP_RETRY_DELAY="2"):
        with rasterio.open(url) as src:
            if src.crs is None or src.crs.to_epsg() != 4326:
                raise RuntimeError(f"Unexpected source CRS {src.crs}")
            if src.width != int(item["width"]) or src.height != int(item["height"]):
                raise RuntimeError("Source raster dimensions differ from catalog")
            window = from_bounds(west, south, east, north, transform=src.transform)
            window = window.round_offsets().round_lengths()
            raw = src.read(1, window=window, masked=False)
            out_transform = window_transform(window, src.transform)
            inside = geometry_mask([geom.__geo_interface__], out_shape=raw.shape,
                                   transform=out_transform, invert=True, all_touched=False)
            nodata = src.nodata if src.nodata is not None else -9999
            valid = inside.copy()
            if src.nodata is not None:
                valid &= raw != src.nodata
            if not valid.any():
                raise RuntimeError("No valid pixels inside Syria polygon")
            clipped = raw.copy()
            clipped[~valid] = nodata
            profile = src.profile.copy()
            profile.update(driver="GTiff", height=raw.shape[0], width=raw.shape[1],
                           count=1, transform=out_transform, nodata=nodata,
                           compress="DEFLATE", predictor=2, tiled=True, BIGTIFF="IF_SAFER")
            with rasterio.open(tmp, "w", **profile) as dst:
                dst.write(clipped, 1)
                dst.update_tags(
                    source_provider="FAO WaPOR v3", source_layer=LAYER,
                    source_raster_code=item["code"], source_url=url,
                    source_updated=str(item.get("updated", "")),
                    temporal_start=member["startDate"], temporal_end=member["endDate"],
                    source_scale_factor=str(item.get("scale")),
                    source_offset=str(item.get("offset")),
                    source_unit=item.get("measureUnit", ""),
                    boundary_source="OCHA COD-AB Syria Admin0 local GeoJSON",
                    boundary_adm0_pcode="SYR", boundary_sha256=boundary_hash,
                    clip_method="exact polygon mask after COG bbox window read",
                    values_preserved_unscaled="true")
            source_info = {
                "crs": str(src.crs), "dtype": src.dtypes[0], "nodata": src.nodata,
                "source_width": src.width, "source_height": src.height,
                "source_transform": list(src.transform),
                "window": [int(window.col_off), int(window.row_off), int(window.width), int(window.height)]
            }
    with rasterio.open(tmp) as check:
        if check.crs.to_epsg() != 4326 or check.count != 1 or check.width <= 0 or check.height <= 0:
            raise RuntimeError("Output raster structural validation failed")
        if check.nodata != nodata or check.dtypes[0] != str(raw.dtype):
            raise RuntimeError("Output nodata or dtype validation failed")
        arr = check.read(1, masked=True)
        if int(arr.count()) != int(valid.sum()):
            raise RuntimeError("Output valid-pixel count mismatch")
        if tuple(check.transform) != tuple(out_transform):
            raise RuntimeError("Output transform mismatch")
    digest = sha256(tmp)
    size = tmp.stat().st_size
    os.replace(tmp, out)
    manifest = {
        "status": "validated", "created_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": f"FAO WaPOR v3 Level 2 {LAYER} dekadal", "mapset": LAYER,
        "raster_code": item["code"], "source_url": url,
        "source_size_bytes": item.get("size", {}).get("bytes"),
        "source_created": item.get("created"), "source_updated": item.get("updated"),
        "source_updates_log": item.get("updatesLog", []),
        "source_scale_factor": item.get("scale"), "source_offset": item.get("offset"),
        "source_unit": item.get("measureUnit"), "source_measure": item.get("measureCaption"),
        "temporal_start": member["startDate"], "temporal_end": member["endDate"],
        "source_version_fingerprint": version, "source_version_hash": version_hash,
        "boundary_file": str(BOUNDARY), "boundary_adm0_pcode": "SYR",
        "boundary_sha256": boundary_hash, "boundary_bounds_wgs84": list(bounds),
        "source_raster": source_info, "clip_method": "exact Admin0 polygon mask",
        "output_file": str(out), "output_size_bytes": size, "output_sha256": digest,
        "rows": int(raw.shape[0]), "columns": int(raw.shape[1]), "nodata": float(nodata),
        "valid_pixel_count": int(valid.sum()),
        "valid_raw_min": float(raw[valid].min()), "valid_raw_max": float(raw[valid].max()),
        "note": f"National polygon-clipped subset of official global COG; raw {raw.dtype} values retained without scaling. Apply source scale {item.get('scale')} and offset {item.get('offset')} for {item.get('measureUnit')}."
    }
    mtmp = out.with_suffix(".json.tmp")
    mtmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(mtmp, out.with_suffix(".json"))
    return manifest

def load_verified(out: Path):
    mf = out.with_suffix(".json")
    if not out.is_file() or not mf.is_file():
        return None
    m = json.loads(mf.read_text(encoding="utf-8"))
    if m.get("status") != "validated" or m.get("output_file") != str(out):
        return None
    if sha256(out) != m.get("output_sha256") or out.stat().st_size != int(m.get("output_size_bytes", -1)):
        raise RuntimeError(f"Existing output failed SHA-256/size verification: {out}")
    with rasterio.open(out) as ds:
        if ds.crs is None or ds.crs.to_epsg() != 4326 or ds.count != 1:
            raise RuntimeError(f"Existing output failed raster verification: {out}")
        if ds.width != int(m["columns"]) or ds.height != int(m["rows"]):
            raise RuntimeError(f"Existing output dimensions mismatch: {out}")
        if int(ds.read(1, masked=True).count()) != int(m["valid_pixel_count"]):
            raise RuntimeError(f"Existing output valid-pixel mismatch: {out}")
    return m

def register_scene(item, manifest, out: Path):
    member = item["dimensions"][0]["member"]
    m = manifest
    run_code = f"WAPOR_{COMPONENT}_SYR_" + member["startDate"].replace("-", "") + "_" + m["source_version_hash"]
    pipeline_name = f"wapor_v3_syria_admin0_{COMPONENT.lower()}_batch"
    # Existing successful registrations are idempotent; mismatched records are never silently reused.
    existing = psql("SELECT COALESCE((SELECT sha256 FROM platform.source_asset WHERE version_id="
                    + str(VERSION_ID) + " AND asset_uri=" + sqlq(out.resolve().as_uri()) + "), '');")
    digest = m["output_sha256"]
    if existing:
        if existing != digest:
            raise RuntimeError("Database already contains a different hash for this asset URI")
        return {"run_code": run_code, "status": "already_registered"}
    params = {
        "layer": LAYER, "raster_code": item["code"], "start_date": member["startDate"],
        "end_date": member["endDate"], "source_updated": item.get("updated"),
        "source_version_hash": m["source_version_hash"], "clip_method": "exact Syria Admin0 polygon mask",
        "raw_values_preserved": True, "scale_factor": item.get("scale"),
        "offset": item.get("offset"), "unit": item.get("measureUnit"),
        "valid_pixels": m["valid_pixel_count"], "raw_min": m["valid_raw_min"],
        "raw_max": m["valid_raw_max"], "output_sha256": digest
    }
    env = {"python": sys.version.split()[0], "platform": platform.platform(),
           "runner": "wapor_v3_component_batch.py", "database": "loopback PostgreSQL 17/PostGIS"}
    ios = [
        ("input", item["downloadUrl"], "remote_cog", None, item.get("size", {}).get("bytes"),
         None, "Official FAO WaPOR v3 global COG source; remote range-read, not locally downloaded",
         {"raster_code": item["code"], "source_updated": item.get("updated")}),
        ("input", BOUNDARY.resolve().as_uri(), "geojson", sha256(BOUNDARY), BOUNDARY.stat().st_size,
         None, "OCHA Syria Admin0 boundary GeoJSON", {"adm0_pcode": "SYR"}),
        ("input", Path(__file__).resolve().as_uri(), "file", sha256(Path(__file__).resolve()),
         Path(__file__).stat().st_size, None, "Batch extraction and validation script", {}),
        ("output", out.resolve().as_uri(), "geotiff", digest, out.stat().st_size,
         int(m["valid_pixel_count"]), f"Syria Admin0 polygon-clipped {LAYER} dekadal raster",
         {"width": m["columns"], "height": m["rows"], "crs": m["source_raster"]["crs"],
          "nodata": m["nodata"], "scale_factor": item.get("scale"), "unit": item.get("measureUnit")})
    ]
    asset_meta = {
        "provider": "FAO WaPOR v3", "layer": LAYER, "raster_code": item["code"],
        "source_url": item["downloadUrl"], "source_updated": item.get("updated"),
        "source_version_hash": m["source_version_hash"], "boundary_adm0_pcode": "SYR",
        "boundary_sha256": m["boundary_sha256"], "clip_method": m["clip_method"],
        "valid_pixel_count": m["valid_pixel_count"], "raw_min": m["valid_raw_min"],
        "raw_max": m["valid_raw_max"], "raw_values_preserved": True
    }
    sql = "DO $$ DECLARE rid bigint; BEGIN\n"
    sql += ("INSERT INTO platform.processing_run "
            "(run_code,pipeline_name,pipeline_version,parameters,environment_json,started_at,completed_at,status,operator_label,log_uri) VALUES ("
            + ",".join([sqlq(run_code), sqlq(pipeline_name), sqlq("1.0"),
                        jsonq(params), jsonq(env), "now()", "now()", sqlq("succeeded"),
                        sqlq("local development workflow"), sqlq(m["output_file"] + ".json")])
            + ") RETURNING run_id INTO rid;\n")
    for role, uri, typ, h, size, count, desc, meta in ios:
        sql += ("INSERT INTO platform.processing_run_io "
                "(run_id,io_role,resource_uri,resource_type,sha256,size_bytes,record_count,description,metadata) VALUES ("
                + ",".join(["rid", sqlq(role), sqlq(uri), sqlq(typ),
                            sqlq(h) if h else "NULL", str(size) if size is not None else "NULL",
                            str(count) if count is not None else "NULL", sqlq(desc), jsonq(meta)]) + ");\n")
    sql += ("INSERT INTO platform.source_asset "
            "(version_id,run_id,asset_role,asset_uri,media_type,file_format,file_size_bytes,sha256,crs,"
            "width_px,height_px,band_metadata,nodata_value,scale_factor,add_offset,time_start,time_end,metadata) VALUES ("
            + ",".join([str(VERSION_ID), "rid", sqlq("intermediate"), sqlq(out.resolve().as_uri()),
                        sqlq("image/tiff"), sqlq("GeoTIFF"), str(out.stat().st_size), sqlq(digest),
                        sqlq(m["source_raster"]["crs"]), str(m["columns"]), str(m["rows"]),
                        jsonq({"band_1": {"dtype": m["source_raster"]["dtype"], "unit": item.get("measureUnit"),
                                         "scale_factor": item.get("scale"), "offset": item.get("offset")}}),
                        str(m["nodata"]), str(item.get("scale", 0.1)), str(item.get("offset", 0)),
                        sqlq(member["startDate"] + "T00:00:00Z") + "::timestamptz",
                        sqlq(member["endDate"] + "T23:59:59Z") + "::timestamptz", jsonq(asset_meta)]) + ");\n")
    sql += "END $$;"
    psql(sql, tuples=False)
    return {"run_code": run_code, "status": "registered"}

def main():
    global LAYER, COMPONENT, OUTDIR, STATE, CATALOG_JSON, CATALOG_CSV
    ap = argparse.ArgumentParser(description="Resumable FAO WaPOR v3 E/I/T Syria national archive")
    ap.add_argument("--layer", choices=["L2-E-D", "L2-I-D", "L2-T-D"], required=True)
    ap.add_argument("--start-date", default="2018-01-01")
    ap.add_argument("--end-date", default="2024-12-31")
    ap.add_argument("--limit", type=int, default=0, help="Maximum scenes in this invocation; 0 means all selected")
    ap.add_argument("--stop-after", type=int, default=0, help="Clean checkpoint after N newly processed scenes")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--refresh-catalog", action="store_true")
    ap.add_argument("--sleep", type=float, default=1.0)
    ap.add_argument("--exclude-date", action="append", default=[], help="Skip a dekad start date already represented by a legacy registered asset; may be repeated")
    args = ap.parse_args()
    LAYER = args.layer
    COMPONENT = LAYER.split("-")[1]
    component_lower = COMPONENT.lower()
    OUTDIR = REPORTS / f"wapor_v3_{component_lower}_syria_archive"
    STATE = OUTDIR / "catalog_and_progress"
    CATALOG_JSON = STATE / f"wapor_v3_l2_{component_lower}_d_catalog_2018_2024.json"
    CATALOG_CSV = STATE / f"wapor_v3_l2_{component_lower}_d_catalog_2018_2024.csv"
    if args.start_date > args.end_date:
        raise ValueError("start-date must not be after end-date")
    OUTDIR.mkdir(parents=True, exist_ok=True)
    scenes, catalog = collect_catalog(args.refresh_catalog)
    scenes = [x for x in scenes if args.start_date <= x["dimensions"][0]["member"]["startDate"] <= args.end_date]
    scenes = [x for x in scenes if x["dimensions"][0]["member"]["startDate"] not in set(args.exclude_date)]
    if args.limit:
        scenes = scenes[:args.limit]
    geom, bounds, boundary_hash, _ = validate_boundary()
    print(json.dumps({"catalog_selected": catalog["selected_scene_count"], "scenes_this_run": len(scenes),
                      "start_date": args.start_date, "end_date": args.end_date,
                      "output_dir": str(OUTDIR), "dry_run": args.dry_run,
                      "boundary_sha256": boundary_hash}, ensure_ascii=False), flush=True)
    if args.dry_run:
        for x in scenes:
            member, version, vh = scene_identity(x)
            print(member["startDate"], member["endDate"], x["code"], vh, x.get("size", {}).get("bytes"))
        return 0
    newly_done = 0
    for i, item in enumerate(scenes, 1):
        member, version, vh = scene_identity(item)
        out = paths_for(item, vh)
        try:
            manifest = load_verified(out)
            if manifest is None:
                manifest = raster_clip(item, geom, bounds, boundary_hash, out)
                newly_done += 1
                print(f"[{i}/{len(scenes)}] CLIPPED {member['startDate']} {item['code']} "
                      f"{manifest['output_size_bytes']} bytes sha256={manifest['output_sha256']}", flush=True)
            else:
                print(f"[{i}/{len(scenes)}] VERIFIED_EXISTING {member['startDate']} {item['code']}", flush=True)
            reg = register_scene(item, manifest, out)
            print(f"  DB {reg['status']} {reg['run_code']}", flush=True)
        except Exception as exc:
            print(f"FAILED {member['startDate']} {item['code']}: {type(exc).__name__}: {exc}", flush=True)
            raise
        if args.stop_after and newly_done >= args.stop_after:
            print(f"CLEAN_CHECKPOINT after {newly_done} newly clipped scenes; rerun with --resume semantics (default).", flush=True)
            break
        if args.sleep:
            time.sleep(args.sleep)
    print(json.dumps({"status": "complete_for_invocation", "newly_clipped": newly_done,
                      "processed_candidates": len(scenes), "output_dir": str(OUTDIR)}, ensure_ascii=False), flush=True)
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print("BATCH_ERROR:", str(exc), file=sys.stderr)
        raise SystemExit(2)
