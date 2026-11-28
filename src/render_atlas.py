"""Render the Syria Green Watch spatial atlas and seasonal NDVI animation."""
import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from PIL import Image
from rasterio.warp import transform_geom
from shapely.geometry import shape

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG = ROOT / "outputs/figures"
FIG.mkdir(parents=True, exist_ok=True)
BOUNDARY = json.loads((ROOT / "data/external/syria_boundary.geojson").read_text(encoding="utf-8"))["features"][0]["geometry"]


def load(path):
    with rasterio.open(path) as ds:
        a = ds.read(1).astype("float32")
        if ds.nodata is not None:
            a[a == ds.nodata] = np.nan
        return a, ds.transform, ds.crs


def extent(a, tr):
    return (tr.c, tr.c + tr.a * a.shape[1], tr.f + tr.e * a.shape[0], tr.f)


def outline(ax, crs):
    geom = shape(transform_geom("EPSG:4326", crs, BOUNDARY, precision=2))
    polygons = list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]
    for poly in polygons:
        x, y = poly.exterior.xy
        ax.plot(x, y, color="black", linewidth=0.5)


metrics = pd.read_csv(ROOT / "outputs/reports/national_winter_metrics.csv")
last = "2024-2025"
nat = ROOT / "data/processed/modis_national"
fig, axs = plt.subplots(2, 3, figsize=(19, 12))

a, tr, crs = load(nat / f"NDVI_{last}.tif")
im = axs[0, 0].imshow(a, extent=extent(a, tr), origin="upper", cmap="YlGn", vmin=0, vmax=0.8)
outline(axs[0, 0], crs)
axs[0, 0].set_title("Winter vegetation - NDVI")
axs[0, 0].set_axis_off()
fig.colorbar(im, ax=axs[0, 0], shrink=0.72, label="NDVI")

a, tr, crs = load(nat / f"NDVI_anomaly_{last}.tif")
im = axs[0, 1].imshow(a, extent=extent(a, tr), origin="upper", cmap="RdYlGn", vmin=-0.2, vmax=0.2)
outline(axs[0, 1], crs)
axs[0, 1].set_title("2024-25 anomaly vs. long-term median")
axs[0, 1].set_axis_off()
fig.colorbar(im, ax=axs[0, 1], shrink=0.72, label="NDVI difference")

a, tr, crs = load(nat / "NDVI_trend_per_decade.tif")
im = axs[0, 2].imshow(a, extent=extent(a, tr), origin="upper", cmap="RdYlGn", vmin=-0.1, vmax=0.1)
outline(axs[0, 2], crs)
axs[0, 2].set_title("Linear NDVI trend - per decade")
axs[0, 2].set_axis_off()
fig.colorbar(im, ax=axs[0, 2], shrink=0.72, label="NDVI / decade")

a, tr, crs = load(ROOT / "data/processed/chirps_winter" / f"CHIRPSv3_PPT_OctApr_{last}.tif")
im = axs[1, 0].imshow(a, extent=extent(a, tr), origin="upper", cmap="Blues")
outline(axs[1, 0], crs)
axs[1, 0].set_title("CHIRPS v3 - October-April rainfall")
axs[1, 0].set_axis_off()
fig.colorbar(im, ax=axs[1, 0], shrink=0.72, label="mm / season")

a, tr, crs = load(nat / f"VALID_COUNT_{last}.tif")
im = axs[1, 1].imshow(a, extent=extent(a, tr), origin="upper", cmap="viridis", vmin=0, vmax=13)
outline(axs[1, 1], crs)
axs[1, 1].set_title("Valid MODIS observations")
axs[1, 1].set_axis_off()
fig.colorbar(im, ax=axs[1, 1], shrink=0.72, label="Valid 16-day observations")

axs[1, 2].plot(metrics.season, metrics.ndvi_mean, marker="o", linewidth=2, color="#286344")
axs[1, 2].set_title("National winter vegetation trajectory")
axs[1, 2].set_ylabel("Mean NDVI")
axs[1, 2].tick_params(axis="x", rotation=60, labelsize=7)
axs[1, 2].grid(alpha=0.25)

fig.suptitle("SYRIA GREEN WATCH - Winter 2001-2025", fontsize=19, fontweight="bold")
fig.text(0.5, 0.015, "MODIS Terra MOD13Q1.061 | CHIRPS v3 | Generalized Natural Earth boundary", ha="center", fontsize=9, color="#536359")
fig.tight_layout(rect=[0, 0.035, 1, 0.96])
fig.savefig(FIG / "syria_green_watch_atlas.png", dpi=220, bbox_inches="tight")
plt.close(fig)

if "--static-only" not in sys.argv:
    frames = []
    for _, row in metrics.iterrows():
        season = row["season"]
        path = nat / f"NDVI_{season}.tif"
        if not path.exists():
            continue
        a, tr, crs = load(path)
        frame, ax = plt.subplots(figsize=(8, 8))
        im = ax.imshow(a, extent=extent(a, tr), origin="upper", cmap="YlGn", vmin=0, vmax=0.8)
        outline(ax, crs)
        ax.set_title(f"SYRIA - WINTER {season}", fontsize=17, fontweight="bold", pad=14)
        ax.set_axis_off()
        frame.colorbar(im, ax=ax, shrink=0.72, label="NDVI")
        frame.tight_layout()
        temp = FIG / f"_frame_{season}.png"
        frame.savefig(temp, dpi=120, bbox_inches="tight")
        plt.close(frame)
        frames.append(Image.open(temp).convert("RGB"))
        temp.unlink(missing_ok=True)
    if frames:
        frames[0].save(FIG / "syria_green_pulse_2001_2025.gif", save_all=True, append_images=frames[1:], duration=900, loop=0, optimize=True)
    print("ATLAS_DONE", len(frames), "frames", flush=True)
else:
    print("ATLAS_STATIC_DONE", flush=True)
