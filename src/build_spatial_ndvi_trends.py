"""Pixel-wise winter NDVI trend and early/late change on the COD-AB MODIS grid.

Uses 24 COD-AB-clipped seasonal medians. Processes row windows to bound memory.
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import array_bounds
from rasterio.warp import calculate_default_transform, reproject, Resampling, transform_geom
from rasterio.windows import Window
from shapely.geometry import mapping

ROOT = Path(__file__).resolve().parents[1]
MODIS = ROOT / "data/processed/modis_codab_winter"
BOUNDARIES = ROOT / "data/external/hdx_cod_ab_syr/syr_admin1.geojson"
OUT = ROOT / "data/processed/spatial_ndvi_trends"
REPORTS = ROOT / "outputs/reports"
FIGURES = ROOT / "outputs/figures"
SEASONS = [f"{y}-{y+1}" for y in range(2001, 2025)]
NODATA = -9999.0
MIN_VALID = 18
CHUNK_ROWS = 192


def validate_sources():
    paths = [[MODIS / f"NDVI_{s}_{tile}.tif" for tile in ("h20v5", "h21v5")] for s in SEASONS]
    missing = [str(p) for pair in paths for p in pair if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing seasonal tiles: {missing[:5]}")
    with rasterio.open(paths[0][0]) as left, rasterio.open(paths[0][1]) as right:
        if left.height != right.height or left.transform.e != right.transform.e or left.transform.a != right.transform.a:
            raise RuntimeError("MODIS tile grids are not aligned")
        if abs((left.transform.c + left.width * left.transform.a) - right.transform.c) > 0.01:
            raise RuntimeError("MODIS tiles are not horizontally contiguous")
        base = left.profile.copy()
        left_width, right_width = left.width, right.width
        width = left_width + right_width
        transform = left.transform
        right_transform = right.transform
        height = left.height
        crs = left.crs
    for pair in paths:
        with rasterio.open(pair[0]) as left, rasterio.open(pair[1]) as right:
            if (left.width, left.height, left.transform, left.crs) != (base["width"], height, transform, crs):
                raise RuntimeError(f"Left tile grid changed: {pair[0]}")
            if right.height != height or right.transform != right_transform or right.crs != crs:
                raise RuntimeError(f"Right tile grid changed: {pair[1]}")
    base.update(driver="GTiff", width=width, height=height, count=1, dtype="float32", nodata=NODATA,
                transform=transform, crs=crs, compress="deflate", predictor=3, tiled=True,
                blockxsize=256, blockysize=256)
    return paths, base, height, width, left_width, right_width


def read_season_window(pair, row, rows, left_width, right_width):
    window_left = Window(0, row, left_width, rows)
    window_right = Window(0, row, right_width, rows)
    with rasterio.open(pair[0]) as left, rasterio.open(pair[1]) as right:
        a = left.read(1, window=window_left).astype("float32")
        b = right.read(1, window=window_right).astype("float32")
    out = np.concatenate((a, b), axis=1)
    out[(~np.isfinite(out)) | (out == NODATA) | (out < -0.2) | (out > 1.0)] = np.nan
    return out


def calculate_pixel_metrics(stack: np.ndarray, min_valid: int = MIN_VALID):
    """Return per-pixel OLS slope/decade, late-minus-early five-season mean, and n."""
    if stack.ndim != 3 or stack.shape[0] != len(SEASONS):
        raise ValueError("Expected a 24 x rows x columns seasonal NDVI stack")
    x = np.arange(stack.shape[0], dtype="float64")
    valid = np.isfinite(stack)
    n = valid.sum(axis=0).astype("uint8")
    safe = np.where(valid, stack, 0.0).astype("float64")
    sx = (valid * x[:, None, None]).sum(axis=0)
    sy = safe.sum(axis=0)
    sxx = (valid * (x*x)[:, None, None]).sum(axis=0)
    sxy = (safe * x[:, None, None]).sum(axis=0)
    denom = n * sxx - sx*sx
    numerator = n * sxy - sx*sy
    slope = np.full(stack.shape[1:], NODATA, dtype="float32")
    good = (n >= min_valid) & (denom > 0)
    slope[good] = (numerator[good] / denom[good] * 10.0).astype("float32")
    early_valid = valid[:5].sum(axis=0)
    late_valid = valid[-5:].sum(axis=0)
    early_sum = safe[:5].sum(axis=0)
    late_sum = safe[-5:].sum(axis=0)
    change = np.full(stack.shape[1:], NODATA, dtype="float32")
    enough = good & (early_valid >= 4) & (late_valid >= 4)
    change[enough] = (late_sum[enough]/late_valid[enough] - early_sum[enough]/early_valid[enough]).astype("float32")
    return slope, change, n


def build_pixel_products(paths, profile, height, width, left_width, right_width):
    OUT.mkdir(parents=True, exist_ok=True)
    slope_path = OUT / "NDVI_OLS_SLOPE_PER_DECADE.tif"
    change_path = OUT / "NDVI_LATE5_MINUS_EARLY5.tif"
    count_path = OUT / "NDVI_VALID_SEASONS_COUNT.tif"
    if left_width <= 0 or right_width <= 0 or left_width + right_width != width:
        raise RuntimeError("Unexpected MODIS mosaic dimensions")
    x = np.arange(len(SEASONS), dtype="float64")
    outputs = []
    for path, dtype, nodata in ((slope_path, "float32", NODATA), (change_path, "float32", NODATA), (count_path, "uint8", 0)):
        p = profile.copy(); p.update(dtype=dtype, nodata=nodata, predictor=3 if dtype == "float32" else 2)
        outputs.append(rasterio.open(path, "w", **p))
    try:
        for row in range(0, height, CHUNK_ROWS):
            rows = min(CHUNK_ROWS, height-row)
            stack = np.stack([read_season_window(pair, row, rows, left_width, right_width) for pair in paths])
            slope, change, n = calculate_pixel_metrics(stack)
            win = Window(0, row, width, rows)
            outputs[0].write(slope, 1, window=win)
            outputs[1].write(change, 1, window=win)
            outputs[2].write(n, 1, window=win)
            print(f"SPATIAL_TREND_ROWS {min(row+rows,height)}/{height}", flush=True)
    finally:
        for ds in outputs: ds.close()
    return slope_path, change_path, count_path


def aggregate_governorates(slope_path, change_path, count_path):
    adm1 = gpd.read_file(BOUNDARIES).to_crs("EPSG:4326")
    rows = []
    with rasterio.open(slope_path) as slope_ds, rasterio.open(change_path) as change_ds, rasterio.open(count_path) as count_ds:
        for _, gov in adm1.iterrows():
            geom = transform_geom("EPSG:4326", slope_ds.crs, mapping(gov.geometry), precision=6)
            slope_values=[]; change_values=[]; n_total=0; n_valid=0
            for row in range(0, slope_ds.height, CHUNK_ROWS):
                h=min(CHUNK_ROWS,slope_ds.height-row); win=Window(0,row,slope_ds.width,h)
                inside=geometry_mask([geom],out_shape=(h,slope_ds.width),transform=rasterio.windows.transform(win,slope_ds.transform),invert=True,all_touched=False)
                s=slope_ds.read(1,window=win); c=change_ds.read(1,window=win); n=count_ds.read(1,window=win)
                valid=inside & (s != NODATA) & (c != NODATA) & (n >= MIN_VALID)
                n_total += int(inside.sum()); n_valid += int(valid.sum())
                if valid.any():
                    slope_values.append(s[valid]); change_values.append(c[valid])
            sv=np.concatenate(slope_values) if slope_values else np.array([])
            cv=np.concatenate(change_values) if change_values else np.array([])
            rows.append({"adm1_name":gov["adm1_name"],"adm1_pcode":gov["adm1_pcode"],
                         "pixel_count":n_total,"trend_valid_pixel_count":n_valid,
                         "trend_valid_share_pct":100*n_valid/n_total if n_total else np.nan,
                         "mean_pixel_ols_slope_per_decade":float(np.mean(sv)) if len(sv) else np.nan,
                         "median_pixel_ols_slope_per_decade":float(np.median(sv)) if len(sv) else np.nan,
                         "positive_slope_pixel_pct":100*float(np.mean(sv>0)) if len(sv) else np.nan,
                         "negative_slope_pixel_pct":100*float(np.mean(sv<0)) if len(sv) else np.nan,
                         "mean_late5_minus_early5_ndvi":float(np.mean(cv)) if len(cv) else np.nan,
                         "positive_change_pixel_pct":100*float(np.mean(cv>0)) if len(cv) else np.nan,
                         "negative_change_pixel_pct":100*float(np.mean(cv<0)) if len(cv) else np.nan})
            print("GOVERNORATE_SPATIAL_SUMMARY",gov["adm1_name"],"valid",n_valid,"of",n_total,flush=True)
    table=pd.DataFrame(rows)
    REPORTS.mkdir(parents=True,exist_ok=True)
    table.to_csv(REPORTS/"governorate_spatial_trend_summary.csv",index=False,float_format="%.8f")
    (REPORTS/"governorate_spatial_trend_summary.json").write_text(table.to_json(orient="records",force_ascii=False,indent=2),encoding="utf-8")
    return table


def make_map(source_path, output_path, title, cmap, vmin, vmax, label):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    with rasterio.open(source_path) as src:
        dst_crs="EPSG:4326"
        transform,width,height=calculate_default_transform(src.crs,dst_crs,src.width,src.height,*src.bounds,resolution=0.01)
        arr=np.full((height,width),NODATA,dtype="float32")
        reproject(source=rasterio.band(src,1),destination=arr,src_transform=src.transform,src_crs=src.crs,src_nodata=NODATA,
                  dst_transform=transform,dst_crs=dst_crs,dst_nodata=NODATA,resampling=Resampling.average)
        extent=(transform.c,transform.c+width*transform.a,transform.f+height*transform.e,transform.f)
    adm1=gpd.read_file(BOUNDARIES).to_crs(dst_crs)
    fig,ax=plt.subplots(figsize=(10,8),dpi=180)
    masked=np.ma.masked_equal(arr,NODATA)
    im=ax.imshow(masked,extent=extent,origin="upper",cmap=cmap,vmin=vmin,vmax=vmax,interpolation="nearest")
    adm1.boundary.plot(ax=ax,color="#263238",linewidth=0.45)
    ax.set_xlim(35.5,43.0); ax.set_ylim(32.0,37.5); ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
    ax.set_title(title,fontsize=13,weight="bold",pad=12)
    cb=fig.colorbar(im,ax=ax,shrink=0.78,pad=0.025); cb.set_label(label)
    ax.grid(alpha=0.18,linewidth=0.35); fig.tight_layout()
    FIGURES.mkdir(parents=True,exist_ok=True); fig.savefig(output_path,bbox_inches="tight"); plt.close(fig)


def main():
    paths,profile,height,width,left_width,right_width=validate_sources()
    print("SPATIAL_GRID",width,height,"valid_seasons_min",MIN_VALID,flush=True)
    slope,change,count=build_pixel_products(paths,profile,height,width,left_width,right_width)
    table=aggregate_governorates(slope,change,count)
    make_map(slope,FIGURES/"syria_pixelwise_ndvi_trend_per_decade.png","Syria: Pixel-wise winter NDVI trend (2001-02 to 2024-25)","RdYlGn",-0.07,0.07,"NDVI change per decade (OLS; colour scale clipped at +/-0.07)")
    make_map(change,FIGURES/"syria_pixelwise_ndvi_late5_vs_early5.png","Syria: Recent vs early winter NDVI (five-season means)","RdYlGn",-0.12,0.12,"NDVI difference (colour scale clipped at +/-0.12)")
    print("SPATIAL_NDVI_COMPLETE",len(table),"governorates",flush=True)

if __name__ == "__main__": main()
