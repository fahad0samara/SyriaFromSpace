"""Rebuild all winter MODIS tile composites against the HDX/OCHA COD-AB ADM0 boundary.

This is a parallel data track; it does not overwrite the original Natural Earth-clipped
MODIS rasters used in the national release.
"""
from __future__ import annotations

import collections
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime
import json
import pathlib
import time
import warnings

import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.warp import transform_geom
from pystac_client import Client
import planetary_computer
import geopandas as gpd
from shapely.geometry import mapping

ROOT = pathlib.Path(__file__).resolve().parents[1]
BOUNDARY_PATH = ROOT / "data/external/hdx_cod_ab_syr/syr_admin0.geojson"
OUT = ROOT / "data/processed/modis_codab_winter"
REPORT = ROOT / "outputs/reports/modis_codab_winter_processing.json"
TILES = {(20, 5), (21, 5)}
SEASONS = [f"{year}-{year + 1}" for year in range(2001, 2025)]
NODATA_RAW = -3000




def process_scene(item, boundary_geometry):
    try:
        signed = planetary_computer.sign(item)
    except Exception as error:
        return {"item_id": item.id, "error": repr(error)}
    for attempt in range(4):
        try:
            with rasterio.Env(
                GDAL_HTTP_USERAGENT="SyriaFromSpace/1.0",
                GDAL_HTTP_MAX_RETRY="5",
                GDAL_HTTP_RETRY_DELAY="3",
                GDAL_HTTP_TIMEOUT="90",
            ):
                with rasterio.open(signed.assets["250m_16_days_NDVI"].href) as nd_ds:
                    geom_proj = transform_geom("EPSG:4326", nd_ds.crs, mapping(boundary_geometry), precision=4)
                    nd, transform = mask(
                        nd_ds, [geom_proj], crop=True, nodata=NODATA_RAW,
                        filled=True, all_touched=False
                    )
                    profile = nd_ds.profile.copy()
                    crs = nd_ds.crs
                with rasterio.open(signed.assets["250m_16_days_VI_Quality"].href) as qa_ds:
                    qa, _ = mask(
                        qa_ds, [geom_proj], crop=True, nodata=65535,
                        filled=True, all_touched=False
                    )
            raw = nd[0].astype("float32")
            quality = qa[0].astype("uint16")
            land_water = (quality >> 11) & 7
            good = (
                ((quality & 3) == 0)
                & np.isin(land_water, [1, 2])
                & (((quality >> 14) & 1) == 0)
                & (((quality >> 15) & 1) == 0)
                & (raw > -2000) & (raw <= 10000) & (raw != NODATA_RAW)
            )
            return {
                "array": np.where(good, raw * 0.0001, np.nan).astype("float32"),
                "transform": transform, "profile": profile, "crs": crs,
                "item_id": item.id, "error": None,
            }
        except rasterio.errors.RasterioIOError as error:
            if attempt == 3:
                return {"item_id": item.id, "error": repr(error)}
            delay = 5 * (attempt + 1)
            time.sleep(delay)
        except Exception as error:
            return {"item_id": item.id, "error": repr(error)}
    return {"item_id": item.id, "error": "retry loop exhausted"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    boundary = gpd.read_file(BOUNDARY_PATH).to_crs("EPSG:4326")
    if len(boundary) != 1 or not boundary.geometry.iloc[0].is_valid:
        raise RuntimeError("COD-AB ADM0 boundary is missing or invalid")
    boundary_geometry = boundary.geometry.iloc[0]
    cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
    print("Searching MOD13Q1.061 Terra for 24 winters...", flush=True)
    search = cat.search(
        collections=["modis-13Q1-061"],
        bbox=[35.0, 32.0, 43.0, 38.0],
        datetime="2001-10-01/2025-04-30",
        limit=500,
    )
    items = list(search.items())
    print("STAC_ITEMS_RETRIEVED", len(items), flush=True)

    selected = {}
    for item in items:
        if not item.id.startswith("MOD13Q1."):
            continue
        tile = (
            item.properties.get("modis:horizontal-tile"),
            item.properties.get("modis:vertical-tile"),
        )
        if tile not in TILES:
            continue
        start = item.properties.get("start_datetime")
        if not start:
            continue
        dt = datetime.datetime.fromisoformat(start.replace("Z", "+00:00"))
        if dt.month not in (10, 11, 12, 1, 2, 3, 4):
            continue
        season = f"{dt.year}-{dt.year + 1}" if dt.month >= 10 else f"{dt.year - 1}-{dt.year}"
        if season not in SEASONS:
            continue
        key = (season, tile, dt.strftime("%Y-%m-%d"))
        old = selected.get(key)
        if old is None or item.properties.get("created", "") > old.properties.get("created", ""):
            selected[key] = item

    groups = collections.defaultdict(list)
    for (season, tile, _day), item in selected.items():
        groups[(season, tile)].append(item)
    expected_groups = len(SEASONS) * len(TILES)
    print(
        "SELECTED_ACQUISITIONS", len(selected),
        "TILE_SEASON_GROUPS", len(groups),
        "EXPECTED_GROUPS", expected_groups,
        flush=True,
    )
    if len(groups) != expected_groups:
        raise RuntimeError(f"Expected {expected_groups} tile-season groups; found {len(groups)}")

    existing_records = []
    if REPORT.exists():
        try:
            existing_records = json.loads(REPORT.read_text(encoding="utf-8"))
        except Exception:
            existing_records = []
    report = []
    completed = set()
    for record in existing_records:
        key = (record.get("season"), record.get("tile"))
        if (record.get("processed_acquisitions") == record.get("selected_acquisitions")
                and not record.get("scene_errors")
                and (ROOT / record.get("ndvi_file", "missing")).exists()
                and (ROOT / record.get("count_file", "missing")).exists()):
            completed.add(key)
            report.append(record)

    for group_index, ((season, tile), group) in enumerate(sorted(groups.items()), start=1):
        group.sort(key=lambda item: item.properties.get("start_datetime", ""))
        tile_name = f"h{tile[0]}v{tile[1]}"
        if (season, tile_name) in completed:
            print(f"GROUP_SKIPPED {group_index}/{expected_groups} {season} {tile_name}", flush=True)
            continue
        print("GROUP_START", season, tile_name, "acquisitions", len(group), flush=True)
        arrays = []
        profile = None
        out_transform = None
        out_crs = None
        scene_errors = []
        with ThreadPoolExecutor(max_workers=12) as executor:
            futures = [executor.submit(process_scene, item, boundary_geometry) for item in group]
            for done_count, future in enumerate(as_completed(futures), start=1):
                result = future.result()
                if result.get("error"):
                    scene_errors.append({"item_id": result.get("item_id"), "error": result["error"]})
                    print("SCENE_ERROR", result.get("item_id"), result["error"], flush=True)
                    continue
                if profile is None:
                    profile = result["profile"]
                    out_transform = result["transform"]
                    out_crs = result["crs"]
                elif result["array"].shape != arrays[0].shape or result["transform"] != out_transform:
                    raise RuntimeError(f"MODIS grid mismatch in {season} {tile_name}")
                arrays.append(result["array"])

        if not arrays:
            raise RuntimeError(f"No successful MODIS scenes for {season}, {tile}")
        stack = np.stack(arrays, axis=0)
        valid = np.isfinite(stack)
        count = valid.sum(axis=0).astype("uint16")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            median = np.nanmedian(stack, axis=0).astype("float32")
        median[count == 0] = np.nan

        profile.update(
            driver="GTiff", height=median.shape[0], width=median.shape[1],
            count=1, dtype="float32", nodata=-9999,
            transform=out_transform, crs=out_crs,
            compress="deflate", predictor=3, tiled=True,
        )
        nd_path = OUT / f"NDVI_{season}_{tile_name}.tif"
        with rasterio.open(nd_path, "w", **profile) as dst:
            dst.write(np.where(np.isfinite(median), median, -9999).astype("float32"), 1)
            dst.update_tags(
                product="MOD13Q1.061", season=season, tile=tile_name,
                qa_rule="DetailedQA: MODLAND QA=0; land/water=land or coast; no snow/shadow",
                scale_factor="0.0001",
                boundary="HDX/OCHA COD-AB Syria ADM0 v02",
            )
        count_profile = profile.copy()
        count_profile.update(dtype="uint16", nodata=0, predictor=2)
        count_path = OUT / f"VALID_COUNT_{season}_{tile_name}.tif"
        with rasterio.open(count_path, "w", **count_profile) as dst:
            dst.write(count, 1)

        record = {
            "season": season,
            "tile": tile_name,
            "selected_acquisitions": len(group),
            "processed_acquisitions": len(arrays),
            "scene_errors": scene_errors,
            "median_valid_observations": float(np.median(count[count > 0])) if np.any(count > 0) else 0,
            "valid_pixel_count": int(np.count_nonzero(count)),
            "ndvi_file": str(nd_path.relative_to(ROOT)),
            "count_file": str(count_path.relative_to(ROOT)),
        }
        report.append(record)
        REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(
            f"GROUP_COMPLETE {group_index}/{expected_groups} {season} {tile_name} "
            f"processed={len(arrays)}/{len(group)}",
            flush=True,
        )

    print(
        "CODAB_MODIS_COMPLETE",
        json.dumps({
            "seasons": len(SEASONS),
            "groups": len(report),
            "selected_acquisitions": len(selected),
            "processed_acquisitions": sum(item["processed_acquisitions"] for item in report),
            "scene_errors": sum(len(item["scene_errors"]) for item in report),
            "output_directory": str(OUT.relative_to(ROOT)),
        }),
        flush=True,
    )


if __name__ == "__main__":
    main()
