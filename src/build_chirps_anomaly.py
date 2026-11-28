"""Build the CHIRPS v3 winter rainfall total and anomaly figure."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from rasterio.warp import transform_geom
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[1]
folder = ROOT / "data/processed/chirps_winter"
seasons = [f"{year}-{year + 1}" for year in range(2001, 2025)]
stack = []
profile = None
transform = None
for season in seasons:
    path = folder / f"CHIRPSv3_PPT_OctApr_{season}.tif"
    with rasterio.open(path) as ds:
        array = ds.read(1).astype("float32")
        profile = ds.profile.copy()
        transform = ds.transform
        if ds.nodata is not None:
            array[array == ds.nodata] = np.nan
        stack.append(array)

arr = np.stack(stack)
baseline = np.nanmedian(arr, axis=0)
std = np.nanstd(arr, axis=0)
latest = arr[-1]
anomaly = latest - baseline
zscore = np.divide(anomaly, std, out=np.full_like(anomaly, np.nan), where=std > 0)

for name, array in [
    ("CHIRPSv3_baseline_median_2001_2025.tif", baseline),
    ("CHIRPSv3_anomaly_2024_2025.tif", anomaly),
    ("CHIRPSv3_zscore_2024_2025.tif", zscore),
]:
    with rasterio.open(folder / name, "w", **profile) as ds:
        ds.write(np.where(np.isfinite(array), array, -9999).astype("float32"), 1)

geom = json.loads((ROOT / "data/external/syria_boundary.geojson").read_text(encoding="utf-8"))["features"][0]["geometry"]
boundary = shape(transform_geom("EPSG:4326", "EPSG:4326", geom, precision=3))
fig, axes = plt.subplots(1, 2, figsize=(13, 7))
plots = [
    (axes[0], latest, "2024-25 rainfall total", "Blues", 0, None, "mm / October-April"),
    (axes[1], anomaly, "2024-25 anomaly vs. 2001-25 median", "RdBu_r", -250, 250, "mm difference"),
]
for ax, array, title, cmap, vmin, vmax, label in plots:
    image = ax.imshow(
        array,
        extent=(transform.c, transform.c + transform.a * array.shape[1],
                transform.f + transform.e * array.shape[0], transform.f),
        origin="upper", cmap=cmap, vmin=vmin, vmax=vmax,
    )
    x, y = boundary.exterior.xy
    ax.plot(x, y, color="black", linewidth=0.6)
    ax.set_title(title, fontweight="bold")
    ax.set_axis_off()
    fig.colorbar(image, ax=ax, shrink=0.75, label=label)

fig.suptitle("SYRIA - CHIRPS V3 WINTER RAINFALL CONTEXT", fontsize=16, fontweight="bold")
fig.text(0.5, 0.025, "October-April seasonal totals | Generalized Natural Earth boundary", ha="center", fontsize=9, color="#536359")
fig.tight_layout(rect=[0, 0.05, 1, 0.94])
fig.savefig(ROOT / "outputs/figures/syria_chirps_anomaly_2024_2025.png", dpi=220, bbox_inches="tight")
plt.close(fig)
print("CHIRPS_ANOMALY_DONE", float(np.nanmean(anomaly)), float(np.nanmean(zscore)), flush=True)
