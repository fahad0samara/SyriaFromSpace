"""Build an independent monthly CHIRPS-v3 / MOD13Q1.061 track for Syria.

The monthly NDVI statistic is overlap-day-weighted across 16-day MODIS composites.
This is a monthly summary of composite observations, not daily NDVI reconstruction.
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import pathlib
import time
import warnings

import geopandas as gpd
import numpy as np
import pandas as pd
import planetary_computer
import rasterio
from pystac_client import Client
from rasterio.mask import mask
from rasterio.features import geometry_mask
from rasterio.merge import merge
from rasterio.warp import transform_geom
from shapely.geometry import mapping

ROOT = pathlib.Path(__file__).resolve().parents[1]
BOUNDARY = ROOT / "data/external/hdx_cod_ab_syr"
MODIS_OUT = ROOT / "data/processed/modis_codab_monthly"
CHIRPS_OUT = ROOT / "data/processed/chirps_codab_monthly"
REPORT = ROOT / "outputs/reports/monthly_governorate_metrics.csv"
MANIFEST = ROOT / "outputs/reports/monthly_climate_vegetation_manifest.json"
CHIRPS_BASE = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/cogs/"
TILES = {(20, 5), (21, 5)}
NODATA_RAW = -3000
NODATA = -9999.0
MONTHS = [(y, m) for y in range(2001, 2026) for m in range(1, 13)
          if (y, m) >= (2001, 10) and (y, m) <= (2025, 4)
          and m in (10, 11, 12, 1, 2, 3, 4)]
# Keep only the 24 October-April winters; this yields 168 calendar months.
MONTHS = [(y, m) for y, m in MONTHS
          if (y >= 2001 and m >= 10) or (y <= 2025 and m <= 4)]
MONTHS = sorted(set(MONTHS))


def month_bounds(year, month):
    start = dt.datetime(year, month, 1, tzinfo=dt.timezone.utc)
    end = (dt.datetime(year + (month == 12), 1 if month == 12 else month + 1, 1,
                       tzinfo=dt.timezone.utc))
    return start, end


def item_interval(item):
    props = item.properties
    start = props.get("start_datetime") or props.get("datetime")
    if not start:
        raise ValueError(f"MODIS item has no start_datetime: {item.id}")
    start = dt.datetime.fromisoformat(start.replace("Z", "+00:00"))
    end = props.get("end_datetime")
    if end:
        # STAC end_datetime is inclusive through 23:59:59; advance one second,
        # not one day, to form a half-open interval and avoid a spurious extra day.
        end = dt.datetime.fromisoformat(end.replace("Z", "+00:00")) + dt.timedelta(seconds=1)
    else:
        end = start + dt.timedelta(days=16)
    return start, end


def overlap_days(item, start, end):
    a, b = item_interval(item)
    left, right = max(a, start), min(b, end)
    return max(0.0, (right - left).total_seconds() / 86400.0)


def effective_item_intervals(items):
    """Split overlapping composite intervals at their shared midpoint.

    MOD13Q1 intervals are usually contiguous, but year-boundary acquisitions can
    overlap (for example, the 2001 day-353 and 2002 day-001 composites). Assigning
    the overlap to both scenes double-counts calendar days. Midpoint partitioning
    gives each covered instant to one scene while preserving non-overlapping gaps.
    """
    intervals = [[item, *item_interval(item)] for item in items]
    intervals.sort(key=lambda row: row[1])
    for index in range(len(intervals) - 1):
        current_end = intervals[index][2]
        next_start = intervals[index + 1][1]
        if current_end > next_start:
            boundary = next_start + (current_end - next_start) / 2
            intervals[index][2] = boundary
            intervals[index + 1][1] = boundary
    return intervals


def deduplicate_items(items):
    """Keep the latest-created Terra item for each tile/acquisition start."""
    latest_by_acquisition = {}
    for item in items:
        tile = (item.properties.get("modis:horizontal-tile"),
                item.properties.get("modis:vertical-tile"))
        start = item.properties.get("start_datetime") or item.properties.get("datetime")
        key = (tile, start)
        previous = latest_by_acquisition.get(key)
        item_version = (item.properties.get("created") or "", item.id)
        previous_version = ((previous.properties.get("created") or "", previous.id)
                            if previous is not None else ("", ""))
        if previous is None or item_version > previous_version:
            latest_by_acquisition[key] = item
    return list(latest_by_acquisition.values())


def read_modis_scene(item, geom):
    last_error = None
    for attempt in range(4):
        try:
            signed = planetary_computer.sign(item)
            with rasterio.Env(GDAL_HTTP_USERAGENT="SyriaFromSpace/1.0",
                              GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3",
                              GDAL_HTTP_TIMEOUT="90"):
                with rasterio.open(signed.assets["250m_16_days_NDVI"].href) as ds:
                    projected = transform_geom("EPSG:4326", ds.crs, mapping(geom), precision=4)
                    clipped, transform = mask(ds, [projected], crop=True, nodata=NODATA_RAW,
                                              filled=True, all_touched=False)
                    profile, crs = ds.profile.copy(), ds.crs
                with rasterio.open(signed.assets["250m_16_days_VI_Quality"].href) as ds:
                    qa, _ = mask(ds, [projected], crop=True, nodata=65535,
                                 filled=True, all_touched=False)
            raw, quality = clipped[0].astype("float32"), qa[0].astype("uint16")
            land_water = (quality >> 11) & 7
            good = (((quality & 3) == 0) & np.isin(land_water, [1, 2])
                    & (((quality >> 14) & 1) == 0) & (((quality >> 15) & 1) == 0)
                    & (raw > -2000) & (raw <= 10000) & (raw != NODATA_RAW))
            return np.where(good, raw * 0.0001, np.nan).astype("float32"), transform, profile, crs
        except Exception as exc:
            last_error = exc
            if attempt < 3:
                time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"MODIS scene read failed after 4 attempts: {item.id}: {last_error}")


def write_raster(path, array, profile, transform, tags, dtype="float32", nodata=NODATA):
    p = profile.copy()
    p.update(driver="GTiff", height=array.shape[0], width=array.shape[1], count=1,
             dtype=dtype, nodata=nodata, transform=transform, compress="deflate",
             tiled=True, predictor=3 if dtype == "float32" else 2)
    with rasterio.open(path, "w", **p) as dst:
        dst.write(np.where(np.isfinite(array), array, nodata).astype(dtype), 1)
        dst.update_tags(**{k: str(v) for k, v in tags.items()})


def build_modis_month(year, month, items, geom):
    start, end = month_bounds(year, month)
    label = f"{year}-{month:02d}"
    selected = []
    for tile in sorted(TILES):
        tile_items = [
            item for item in items
            if (item.properties.get("modis:horizontal-tile"),
                item.properties.get("modis:vertical-tile")) == tile
        ]
        for item, effective_start, effective_end in effective_item_intervals(tile_items):
            left, right = max(effective_start, start), min(effective_end, end)
            days = max(0.0, (right - left).total_seconds() / 86400.0)
            if days > 0:
                selected.append((item, tile, days))
    outputs = []
    for tile in sorted(TILES):
        group = [(i, days) for i, t, days in selected if t == tile]
        if not group:
            raise RuntimeError(f"No MODIS acquisitions for {label}, tile={tile}")
        weighted_sum = weight_sum = None
        count = None
        profile = transform = crs = None
        for item, days in sorted(group, key=lambda x: item_interval(x[0])[0]):
            arr, tr, prof, this_crs = read_modis_scene(item, geom)
            if weighted_sum is None:
                weighted_sum = np.zeros(arr.shape, dtype="float64")
                weight_sum = np.zeros(arr.shape, dtype="float32")
                count = np.zeros(arr.shape, dtype="uint16")
                profile, transform, crs = prof, tr, this_crs
            elif arr.shape != weighted_sum.shape or tr != transform or this_crs != crs:
                raise RuntimeError(f"MODIS grid mismatch for {label}, tile={tile}")
            valid = np.isfinite(arr)
            weighted_sum[valid] += arr[valid] * days
            weight_sum[valid] += days
            count[valid] += 1
        monthly = np.full(weighted_sum.shape, np.nan, dtype="float32")
        valid = weight_sum > 0
        monthly[valid] = (weighted_sum[valid] / weight_sum[valid]).astype("float32")
        tile_name = f"h{tile[0]}v{tile[1]}"
        common = {"product": "MOD13Q1.061", "month": label, "tile": tile_name,
                  "temporal_rule": "16-day composite weighted by calendar-day overlap; overlapping intervals split at midpoint",
                  "qa_rule": "DetailedQA MODLAND=0; land/coast; no snow/shadow; NDVI [-0.2,1.0]",
                  "boundary": "HDX/OCHA COD-AB Syria ADM0 v02"}
        nd_path = MODIS_OUT / f"NDVI_{label}_{tile_name}.tif"
        count_path = MODIS_OUT / f"COUNT_{label}_{tile_name}.tif"
        days_path = MODIS_OUT / f"VALID_DAYS_{label}_{tile_name}.tif"
        write_raster(nd_path, monthly, profile, transform, common)
        write_raster(count_path, count, profile, transform, common,
                     dtype="uint16", nodata=0)
        write_raster(days_path, weight_sum, profile, transform, common,
                     dtype="float32", nodata=0)
        outputs.append({"tile": tile_name, "acquisitions": len(group),
                        "valid_pixels": int(valid.sum()),
                        "ndvi_file": str(nd_path.relative_to(ROOT)),
                        "count_file": str(count_path.relative_to(ROOT)),
                        "valid_days_file": str(days_path.relative_to(ROOT))})
    return outputs


def build_chirps_month(year, month, geom):
    label = f"{year}-{month:02d}"
    path = CHIRPS_OUT / f"CHIRPS_{label}.tif"
    if path.exists():
        return path
    url = f"{CHIRPS_BASE}chirps-v3.0.{year}.{month:02d}.cog"
    last_error = None
    for attempt in range(4):
        try:
            with rasterio.Env(GDAL_HTTP_USERAGENT="SyriaFromSpace/1.0",
                              GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3",
                              GDAL_HTTP_TIMEOUT="60"):
                with rasterio.open(url) as src:
                    clipped, transform = mask(src, [mapping(geom)], crop=True,
                                               filled=False, all_touched=False)
                    values = clipped[0].data.astype("float32")
                    valid = (~np.ma.getmaskarray(clipped[0]) & np.isfinite(values)
                             & (values >= 0))
                    out = np.where(valid, values, np.nan).astype("float32")
                    profile = src.profile.copy()
                    crs = src.crs
            write_raster(path, out, profile, transform,
                         {"product": "CHIRPS v3 monthly", "month": label,
                          "units": "mm/month", "boundary": "HDX/OCHA COD-AB Syria ADM0 v02"})
            return path
        except Exception as exc:
            last_error = exc
            if attempt < 3:
                time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"CHIRPS download/read failed for {label}: {last_error}")


def zonal_month(label, adm1):
    modis_paths = [MODIS_OUT / f"NDVI_{label}_h{h}v5.tif" for h in (20, 21)]
    with rasterio.open(modis_paths[0]) as left, rasterio.open(modis_paths[1]) as right:
        mosaics, transform = merge([left, right], nodata=NODATA)
        ndvi = mosaics[0]
        crs = left.crs
    rain_path = CHIRPS_OUT / f"CHIRPS_{label}.tif"
    with rasterio.open(rain_path) as rain_ds:
        rain = rain_ds.read(1).astype("float32")
        rain_transform, rain_crs, rain_nodata = rain_ds.transform, rain_ds.crs, rain_ds.nodata
        # CHIRPS cells are geographic; cosine(latitude) approximates cell-area weighting.
        if rain_crs and rain_crs.to_epsg() == 4326:
            latitudes = rain_transform.f + (np.arange(rain.shape[0]) + 0.5) * rain_transform.e
            rain_area_weights = np.cos(np.deg2rad(latitudes)).astype("float64")[:, None]
        else:
            raise ValueError(f"Expected geographic CHIRPS grid for area weighting, got {rain_crs}")
    records = []
    for _, row in adm1.iterrows():
        nd_geom = transform_geom("EPSG:4326", crs, mapping(row.geometry), precision=6)
        with rasterio.io.MemoryFile() as mem:
            prof = {"driver":"GTiff","height":ndvi.shape[0],"width":ndvi.shape[1],
                    "count":1,"dtype":"float32","crs":crs,"transform":transform,
                    "nodata":NODATA}
            with mem.open(**prof) as ds:
                ds.write(ndvi, 1)
                clipped, _ = mask(ds, [nd_geom], crop=False, filled=False, all_touched=False)
        ndata = clipped[0].data
        ninside = geometry_mask([nd_geom], out_shape=ndvi.shape, transform=transform, invert=True, all_touched=False)
        nvalid = ninside & np.isfinite(ndata) & (ndata >= -0.2) & (ndata <= 1.0)
        rain_inside = geometry_mask(
            [mapping(row.geometry)], out_shape=rain.shape, transform=rain_transform,
            invert=True, all_touched=False)
        rvalid = rain_inside & np.isfinite(rain) & (rain != rain_nodata) & (rain >= 0)
        records.append({
            "month": label, "year": int(label[:4]), "month_number": int(label[5:7]),
            "adm1_name": row["adm1_name"], "adm1_pcode": row["adm1_pcode"],
            "ndvi_mean": float(ndata[nvalid].mean()) if nvalid.any() else np.nan,
            "ndvi_median": float(np.median(ndata[nvalid])) if nvalid.any() else np.nan,
            "modis_valid_pixel_count": int(nvalid.sum()),
            "modis_inside_pixel_count": int(ninside.sum()),
            "modis_valid_pixel_share_pct": float(100*nvalid.sum()/ninside.sum()) if ninside.any() else np.nan,
            "chirps_mean_mm": float(np.average(rain[rvalid], weights=np.broadcast_to(rain_area_weights, rain.shape)[rvalid])) if rvalid.any() else np.nan,
            "chirps_valid_cell_count": int(rvalid.sum()),
            "chirps_inside_cell_count": int(rain_inside.sum()),
            "chirps_valid_cell_share_pct": float(100*rvalid.sum()/rain_inside.sum()) if rain_inside.any() else np.nan,
        })
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--month", help="Process one YYYY-MM pilot month only")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild cached monthly rasters")
    parser.add_argument("--rebuild-modis-only", action="store_true", help="Rebuild only MODIS monthly rasters and recompute monthly metrics")
    parser.add_argument("--rebuild-month", action="store_true", help="Rebuild one selected month while preserving all other monthly outputs")
    parser.add_argument("--metrics-only", action="store_true", help="Recompute zonal metrics from existing rasters without downloading")
    args = parser.parse_args()
    if args.rebuild_month and not args.month:
        parser.error("--rebuild-month requires --month YYYY-MM")
    months = MONTHS
    if args.month:
        y, m = map(int, args.month.split("-"))
        if (y, m) not in MONTHS:
            raise ValueError("--month must be within Oct 2001-Apr 2025 winter months")
        months = [(y, m)]
    MODIS_OUT.mkdir(parents=True, exist_ok=True)
    CHIRPS_OUT.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    adm0 = gpd.read_file(BOUNDARY / "syr_admin0.geojson").to_crs("EPSG:4326")
    adm1 = gpd.read_file(BOUNDARY / "syr_admin1.geojson").to_crs("EPSG:4326")
    if len(adm0) != 1 or len(adm1) != 14 or not adm0.geometry.iloc[0].is_valid:
        raise RuntimeError("COD-AB ADM0/ADM1 boundaries failed validation")
    if args.metrics_only:
        records = []
        for idx, (year, month) in enumerate(MONTHS, 1):
            label = f"{year}-{month:02d}"
            required = [MODIS_OUT / f"NDVI_{label}_h{h}v5.tif" for h in (20, 21)] + [CHIRPS_OUT / f"CHIRPS_{label}.tif"]
            if not all(p.exists() for p in required):
                raise FileNotFoundError(f"Missing cached raster(s) for {label}")
            records.extend(zonal_month(label, adm1))
            if idx % 12 == 0: print("METRICS_ONLY_PROGRESS", idx, "/", len(MONTHS), flush=True)
        result = pd.DataFrame(records)
        if len(result) != len(MONTHS) * 14: raise RuntimeError(f"Expected {len(MONTHS)*14} rows, found {len(result)}")
        result.to_csv(REPORT, index=False, float_format="%.8f")
        print("METRICS_ONLY_COMPLETE", len(result), "rows", flush=True)
        return
    if args.rebuild:
        for p in list(MODIS_OUT.glob("*.tif")) + list(CHIRPS_OUT.glob("*.tif")):
            p.unlink()
    elif args.rebuild_modis_only:
        for p in MODIS_OUT.glob("*.tif"):
            p.unlink()
    cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
    first, last = month_bounds(months[0][0], months[0][1])[0] - dt.timedelta(days=16), month_bounds(months[-1][0], months[-1][1])[1]
    search = cat.search(collections=["modis-13Q1-061"],
                        bbox=[35.0, 32.0, 43.0, 38.0],
                        datetime=f"{first.date().isoformat()}/{(last-dt.timedelta(days=1)).date().isoformat()}",
                        limit=1000)
    raw_items = [i for i in search.items() if i.id.startswith("MOD13Q1.")]
    # Remove alternate processing versions before any temporal weighting.
    items = deduplicate_items(raw_items)
    print("STAC_ITEMS", len(items), "RAW_ITEMS", len(raw_items),
          "DUPLICATE_VERSIONS_REMOVED", len(raw_items) - len(items),
          "MONTHS", len(months), flush=True)
    all_records, manifest = [], []
    if not args.rebuild and not args.rebuild_modis_only and REPORT.exists():
        try:
            prior = pd.read_csv(REPORT)
            for label, group in prior.groupby("month"):
                if len(group) == 14 and group.adm1_pcode.nunique() == 14:
                    all_records.extend(group.to_dict("records"))
        except Exception:
            all_records = []
    if args.rebuild_month:
        target_month = args.month
        all_records = [r for r in all_records if str(r["month"]) != target_month]
        if MANIFEST.exists():
            try:
                manifest = [entry for entry in json.loads(MANIFEST.read_text(encoding="utf-8"))
                            if entry.get("month") != target_month]
            except Exception:
                manifest = []
    completed = {str(r["month"]) for r in all_records}
    for idx, (year, month) in enumerate(months, 1):
        label = f"{year}-{month:02d}"
        if label in completed and all((MODIS_OUT / f"NDVI_{label}_h{h}v5.tif").exists() for h in (20,21)) and (CHIRPS_OUT / f"CHIRPS_{label}.tif").exists():
            print("MONTH_SKIP_CACHED", idx, "/", len(months), label, flush=True)
            continue
        print("MONTH_START", idx, "/", len(months), label, flush=True)
        modis = build_modis_month(year, month, items, adm0.geometry.iloc[0])
        chirps = build_chirps_month(year, month, adm0.geometry.iloc[0])
        rows = zonal_month(label, adm1)
        all_records.extend(rows)
        manifest.append({"month": label, "modis": modis, "chirps_file": str(chirps.relative_to(ROOT)),
                         "governorate_rows": len(rows)})
        pd.DataFrame(all_records).to_csv(REPORT, index=False, float_format="%.8f")
        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print("MONTH_COMPLETE", label, "rows", len(rows), flush=True)
    result = pd.DataFrame(all_records)
    expected_rows = len(MONTHS) * 14 if args.rebuild_month else len(months) * 14
    if len(result) != expected_rows:
        raise RuntimeError(f"Expected {expected_rows} rows, found {len(result)}")
    print("MONTHLY_TRACK_COMPLETE", json.dumps({"months": len(months), "rows": len(result),
          "governorates": int(result.adm1_pcode.nunique()), "report": str(REPORT.relative_to(ROOT))}),
          flush=True)


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    main()
