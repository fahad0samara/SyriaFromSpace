from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colors
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "outputs" / "reports" / "chirps_v3_rnl_daily_events"
OUT = ROOT / "outputs" / "social_linkedin"
OUT.mkdir(parents=True, exist_ok=True)
CSV = REPORT / "modis_lst_cell_season.csv"
MANIFEST = REPORT / "modis_lst_cell_season_manifest.json"
BOUND = ROOT / "data" / "external" / "hdx_cod_ab_syr"

df = pd.read_csv(CSV)
manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
seasons = sorted(s for s, v in manifest["seasons"].items()
                 if v["composite_dates_processed"] == v["composite_dates_expected"] == 27)
if len(seasons) != 23:
    raise RuntimeError(f"Expected 23 complete winters, found {len(seasons)}")

boundary = gpd.read_file(BOUND / "syr_admin1.geojson").to_crs("EPSG:4326")
country = gpd.read_file(BOUND / "syr_admin0.geojson").to_crs("EPSG:4326")
xmin, ymin, xmax, ymax = country.total_bounds
padx, pady = (xmax-xmin)*0.035, (ymax-ymin)*0.035
extent = (xmin-padx, xmax+padx, ymin-pady, ymax+pady)

specs = [
    ("day_lst_strict_mean_c", "inferno", "DAY"),
    ("night_lst_strict_mean_c", "viridis", "NIGHT"),
]
limits = {}
for col, cmap, label in specs:
    vals = df.loc[df.season.isin(seasons), col].dropna().to_numpy(float)
    limits[col] = tuple(float(x) for x in np.quantile(vals, [0.02, 0.98]))

# Side-by-side comparison: warm palette for daytime, cool palette for nighttime.
W, H = 1760, 1090
PAD, GAP, HEADER = 22, 20, 76
PANEL_W = (W - 2*PAD - GAP) // 2
MAP_H = H - 2*PAD - HEADER
FONT_PATH = r"C:\Windows\Fonts\arialbd.ttf"
font = ImageFont.truetype(FONT_PATH, 42, layout_engine=ImageFont.Layout.RAQM)
frames = []

for idx, season in enumerate(seasons):
    panels = []
    for col, palette, label in specs:
        z = df[df.season.eq(season)].dropna(subset=[col, "longitude", "latitude"])
        vmin, vmax = limits[col]
        fig, ax = plt.subplots(figsize=(7.5, 8.5), dpi=120, facecolor="#111b24")
        ax.set_facecolor("#111b24")
        ax.scatter(z.longitude, z.latitude, c=z[col], cmap=plt.get_cmap(palette),
                   norm=colors.Normalize(vmin=vmin, vmax=vmax, clip=True),
                   s=10.5, marker="s", linewidths=0, rasterized=True)
        boundary.boundary.plot(ax=ax, color="#f4f4ef", linewidth=0.45, zorder=3)
        country.boundary.plot(ax=ax, color="#263b36", linewidth=1.35, zorder=4)
        ax.set_xlim(extent[0], extent[1])
        ax.set_ylim(extent[2], extent[3])
        ax.set_aspect("equal", adjustable="box")
        ax.set_axis_off()
        fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        im = Image.fromarray(rgba[:, :, :3].copy(), "RGB")
        im = im.resize((PANEL_W, MAP_H), Image.Resampling.LANCZOS)
        plt.close(fig)
        panels.append(im)

    canvas = Image.new("RGB", (W, H), "#0b141c")
    draw = ImageDraw.Draw(canvas)
    for j, (im, label) in enumerate(zip(panels, ["نهار", "ليل"])):
        x = PAD + j*(PANEL_W+GAP)
        y = PAD
        draw.rounded_rectangle((x, y, x+PANEL_W, y+HEADER+MAP_H),
                               radius=24, fill="#15232d",
                               outline="#344650", width=2)
        draw.text((x+PANEL_W//2, y+HEADER//2), label, font=font,
                  fill="#f3f6f7", anchor="mm", direction="rtl", language="ar")
        canvas.paste(im, (x, y+HEADER))
    frames.append(canvas)
    print(f"{idx+1:02d}/23 {season}", flush=True)

# Quantize the finished frames consistently to avoid palette flicker.
pal_frames = []
palette_ref = frames[0].convert("P", palette=Image.Palette.ADAPTIVE, colors=256)
for frame in frames:
    pal_frames.append(frame.quantize(palette=palette_ref, dither=Image.Dither.NONE))

path = OUT / "linkedin_modis_day_night_side_by_side_23winters.gif"
pal_frames[0].save(path, save_all=True, append_images=pal_frames[1:],
                   duration=900, loop=0, optimize=True, disposal=2)
print("SAVED", path, "frames", len(pal_frames), "size", (W,H),
      "bytes", path.stat().st_size, "day_range", limits[specs[0][0]],
      "night_range", limits[specs[1][0]], flush=True)
