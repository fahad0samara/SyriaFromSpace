from pathlib import Path
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.merge import merge
from rasterio.mask import mask
from rasterio.warp import calculate_default_transform, reproject, Resampling
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colors

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "social_linkedin"
OUT.mkdir(parents=True, exist_ok=True)
RAST = ROOT / "data" / "processed" / "modis_codab_winter"
BOUND = ROOT / "data" / "external" / "hdx_cod_ab_syr"

a0 = gpd.read_file(BOUND / "syr_admin0.geojson").to_crs("EPSG:6933")
a1 = gpd.read_file(BOUND / "syr_admin1.geojson").to_crs("EPSG:6933")
geom = [g.__geo_interface__ for g in a0.to_crs("ESRI:54008").geometry]
xmin, ymin, xmax, ymax = a0.total_bounds
padx, pady = (xmax-xmin)*.035, (ymax-ymin)*.035
extent = (xmin-padx, xmax+padx, ymin-pady, ymax+pady)

# Fixed colour scale across all winters: changes in colour therefore represent
# changes in the underlying NDVI values, not frame-by-frame rescaling.
cmap = colors.LinearSegmentedColormap.from_list(
    "ndvi_clean", ["#8c510a", "#d8b365", "#f6e8c3", "#a6dba0", "#35978f", "#01665e"], N=256
)
norm = colors.Normalize(vmin=0.05, vmax=0.65)
seasons = [f"{y}-{y+1}" for y in range(2001, 2025)]
frames = []

for season in seasons:
    files = [RAST / f"NDVI_{season}_h20v5.tif", RAST / f"NDVI_{season}_h21v5.tif"]
    if not all(p.exists() for p in files):
        raise FileNotFoundError(files)
    with rasterio.open(files[0]) as d0, rasterio.open(files[1]) as d1:
        mosaic, trans = merge([d0, d1], nodata=-9999)
        src_crs, prof = d0.crs, d0.profile.copy()
    with rasterio.io.MemoryFile() as mem:
        prof.update(driver="GTiff", height=mosaic.shape[1], width=mosaic.shape[2],
                    transform=trans, nodata=-9999, count=1)
        with mem.open(**prof) as ds:
            ds.write(mosaic[0], 1)
            clipped, ctrans = mask(ds, geom, crop=True, nodata=-9999, filled=True)
    bounds = rasterio.transform.array_bounds(clipped.shape[1], clipped.shape[2], ctrans)
    dst_transform, dw, dh = calculate_default_transform(
        src_crs, "EPSG:6933", clipped.shape[2], clipped.shape[1], *bounds, resolution=500
    )
    dest = np.full((dh, dw), -9999, dtype=np.float32)
    reproject(source=clipped[0].astype(np.float32), destination=dest,
              src_transform=ctrans, src_crs=src_crs, src_nodata=-9999,
              dst_transform=dst_transform, dst_crs="EPSG:6933",
              dst_nodata=-9999, resampling=Resampling.bilinear)
    dest[(dest < -0.2) | (dest > 1.0)] = -9999

    fig = plt.figure(figsize=(7.5, 8.5), dpi=120, facecolor="#eaf0ec")
    ax = fig.add_axes([0.035, 0.025, 0.93, 0.95])
    ax.set_facecolor("#eaf0ec")
    arr = np.ma.masked_equal(dest, -9999)
    xl, yt = dst_transform.c, dst_transform.f
    xr, yb = xl + dw*dst_transform.a, yt + dh*dst_transform.e
    ax.imshow(arr, extent=(xl, xr, yb, yt), origin="upper",
              cmap=cmap, norm=norm, interpolation="nearest")
    a1.boundary.plot(ax=ax, color="#f4f6f2", linewidth=0.75, zorder=4)
    a0.boundary.plot(ax=ax, color="#243b35", linewidth=1.6, zorder=5)
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[2], extent[3])
    ax.set_aspect("equal")
    ax.axis("off")
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba())
    frame = Image.fromarray(rgba[:, :, :3].copy(), "RGB").resize((900, 1020), Image.Resampling.LANCZOS)
    plt.close(fig)
    frames.append(frame)
    print("FRAME", season, flush=True)

path = OUT / "linkedin_syria_ndvi_map_only_2001_2025.gif"
frames[0].save(path, save_all=True, append_images=frames[1:],
               duration=850, loop=0, optimize=True, disposal=2)
print("GIF", path, "FRAMES", len(frames), "SIZE", frames[0].size, "BYTES", path.stat().st_size)

