from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colors
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "social_linkedin"
OUT.mkdir(parents=True, exist_ok=True)
REPORT = ROOT / "outputs" / "reports" / "chirps_v3_rnl_daily_events"
CSV = REPORT / "modis_lst_cell_season.csv"
MANIFEST = REPORT / "modis_lst_cell_season_manifest.json"
BOUND = ROOT / "data" / "external" / "hdx_cod_ab_syr"

df = pd.read_csv(CSV)
manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
seasons = sorted(
    s for s, v in manifest["seasons"].items()
    if v["composite_dates_processed"] == v["composite_dates_expected"] == 27
)
if len(seasons) != 23:
    raise RuntimeError(f"Expected 23 complete winters, found {len(seasons)}")
boundary = gpd.read_file(BOUND / "syr_admin1.geojson").to_crs("EPSG:4326")
country = gpd.read_file(BOUND / "syr_admin0.geojson").to_crs("EPSG:4326")
xmin, ymin, xmax, ymax = country.total_bounds
padx, pady = (xmax - xmin) * 0.035, (ymax - ymin) * 0.035
extent = (xmin - padx, xmax + padx, ymin - pady, ymax + pady)

# The same colour limits are used for every frame of a given variable.
specs = [
    ("night_lst_strict_mean_c", "night_lst", "inferno"),
    ("day_lst_strict_mean_c", "day_lst", "inferno"),
    ("day_night_strict_difference_c", "day_night_difference", "magma"),
]
for column, stem, palette in specs:
    values = df.loc[df.season.isin(seasons), column].dropna().to_numpy(float)
    vmin, vmax = np.quantile(values, [0.02, 0.98])
    norm = colors.Normalize(vmin=float(vmin), vmax=float(vmax), clip=True)
    cmap = plt.get_cmap(palette)
    frames = []
    for season in seasons:
        z = df[df.season.eq(season)].dropna(subset=[column, "longitude", "latitude"])
        fig, ax = plt.subplots(figsize=(7.5, 8.5), dpi=120, facecolor="#e8ecea")
        ax.set_facecolor("#e8ecea")
        ax.scatter(
            z.longitude, z.latitude, c=z[column], cmap=cmap, norm=norm,
            s=10.5, marker="s", linewidths=0, rasterized=True
        )
        boundary.boundary.plot(ax=ax, color="#f4f4ef", linewidth=0.45, zorder=3)
        country.boundary.plot(ax=ax, color="#263b36", linewidth=1.35, zorder=4)
        ax.set_xlim(extent[0], extent[1])
        ax.set_ylim(extent[2], extent[3])
        ax.set_aspect("equal", adjustable="box")
        ax.set_axis_off()
        fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        frame = Image.fromarray(rgba[:, :, :3].copy(), "RGB")
        frame = frame.resize((900, 1020), Image.Resampling.LANCZOS).convert("P", palette=Image.Palette.ADAPTIVE, colors=256)
        plt.close(fig)
        frames.append(frame)
        print(stem, season, "cells", len(z), flush=True)
    path = OUT / f"linkedin_modis_{stem}_23winters_map_only.gif"
    frames[0].save(
        path, save_all=True, append_images=frames[1:], duration=900,
        loop=0, optimize=True, disposal=2
    )
    print("SAVED", path, "frames", len(frames), "bytes", path.stat().st_size,
          "fixed_colour_range", float(vmin), float(vmax), flush=True)
