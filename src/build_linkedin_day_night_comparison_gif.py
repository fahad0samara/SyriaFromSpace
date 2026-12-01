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

specs = [
    ("day_lst_strict_mean_c", "YlOrRd", "نهار"),
    ("night_lst_strict_mean_c", "GnBu", "ليل"),
]
limits = {}
for col, cmap, label in specs:
    vals = df.loc[df.season.isin(seasons), col].dropna().to_numpy(float)
    limits[col] = tuple(float(x) for x in np.quantile(vals, [0.02, 0.98]))

# Equal-weight seasonal mean across valid CHIRPS-grid cell-season estimates.
seasonal = (
    df[df.season.isin(seasons)]
    .groupby("season")[["day_lst_strict_mean_c", "night_lst_strict_mean_c"]]
    .mean()
    .reindex(seasons)
)
if seasonal.isna().any().any():
    raise RuntimeError("Seasonal chart contains missing day/night values")

# White editorial/scientific-atlas layout; no branding or decorative effects.
W, H = 1760, 1320
PAD, GAP = 34, 26
TOP, PANEL_HEAD, CHART_H = 100, 54, 300
PANEL_W = (W - 2 * PAD - GAP) // 2
MAP_H = H - 2 * PAD - TOP - PANEL_HEAD - CHART_H - 24
FONT_PATH = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\arialbd.ttf"
font_label = ImageFont.truetype(FONT_BOLD_PATH, 38, layout_engine=ImageFont.Layout.RAQM)
font_season = ImageFont.truetype(FONT_BOLD_PATH, 40, layout_engine=ImageFont.Layout.RAQM)
frames = []

for idx, season in enumerate(seasons):
    panels = []
    for col, palette, label in specs:
        z = df[df.season.eq(season)].dropna(subset=[col, "longitude", "latitude"])
        vmin, vmax = limits[col]
        fig, ax = plt.subplots(figsize=(7.55, 7.05), dpi=120, facecolor="white")
        ax.set_facecolor("white")
        sc = ax.scatter(
            z.longitude, z.latitude, c=z[col], cmap=plt.get_cmap(palette),
            norm=colors.Normalize(vmin=vmin, vmax=vmax, clip=True),
            s=10.5, marker="s", linewidths=0, rasterized=True
        )
        boundary.boundary.plot(ax=ax, color="#777777", linewidth=0.48, zorder=3)
        country.boundary.plot(ax=ax, color="#303030", linewidth=1.15, zorder=4)
        ax.set_xlim(extent[0], extent[1])
        ax.set_ylim(extent[2], extent[3])
        ax.set_aspect("equal", adjustable="box")
        ax.set_axis_off()
        fig.subplots_adjust(left=0.025, right=0.975, bottom=0.095, top=0.995)
        cax = fig.add_axes([0.25, 0.035, 0.50, 0.018])
        cb = fig.colorbar(sc, cax=cax, orientation="horizontal")
        cb.set_label("°C", fontsize=10, color="#333333", labelpad=1)
        cb.ax.tick_params(labelsize=8, colors="#444444", length=2, pad=1)
        cb.outline.set_edgecolor("#bbbbbb")
        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        im = Image.fromarray(rgba[:, :, :3].copy(), "RGB")
        im = im.resize((PANEL_W, MAP_H), Image.Resampling.LANCZOS)
        plt.close(fig)
        panels.append(im)

    canvas = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(canvas)

    # Season label is synchronized with both maps and the moving chart marker.
    season_text = f"شتاء {season.replace('-', '–')}"
    draw.text((W // 2, PAD + 26), season_text, font=font_season,
              fill="#202020", anchor="mm", direction="rtl", language="ar")

    for j, (im, label) in enumerate(zip(panels, ["نهار", "ليل"])):
        x = PAD + j * (PANEL_W + GAP)
        head_y = PAD + TOP
        draw.text((x + PANEL_W // 2, head_y + PANEL_HEAD // 2), label,
                  font=font_label, fill="#252525", anchor="mm",
                  direction="rtl", language="ar")
        canvas.paste(im, (x, head_y + PANEL_HEAD))
        draw.line((x, head_y + PANEL_HEAD + MAP_H + 2,
                   x + PANEL_W, head_y + PANEL_HEAD + MAP_H + 2),
                  fill="#dddddd", width=1)

    # Compact observed seasonal trajectory with a synchronized current-season marker.
    chart = plt.figure(figsize=(15.4, 2.45), dpi=120, facecolor="white")
    ax = chart.add_axes([0.065, 0.22, 0.91, 0.70])
    xvals = np.arange(len(seasons))
    day = seasonal["day_lst_strict_mean_c"].to_numpy(float)
    night = seasonal["night_lst_strict_mean_c"].to_numpy(float)
    day_color, night_color = "#C56A16", "#267A86"
    ax.plot(xvals, day, color=day_color, linewidth=2.2, solid_capstyle="round")
    ax.plot(xvals, night, color=night_color, linewidth=2.2, solid_capstyle="round")
    ax.scatter([idx], [day[idx]], s=66, color=day_color, edgecolor="white",
               linewidth=1.5, zorder=5)
    ax.scatter([idx], [night[idx]], s=66, color=night_color, edgecolor="white",
               linewidth=1.5, zorder=5)
    ax.axvline(idx, color="#777777", linewidth=1.0, linestyle=(0, (3, 3)), zorder=1)
    ax.set_xlim(-0.25, len(seasons) - 0.75)
    all_values = np.concatenate([day, night])
    ymin_chart, ymax_chart = float(all_values.min()), float(all_values.max())
    margin = max(1.0, (ymax_chart - ymin_chart) * 0.12)
    ax.set_ylim(ymin_chart - margin, ymax_chart + margin)
    tick_idx = sorted(set([0, 5, 10, 15, 20, len(seasons) - 1]))
    ax.set_xticks(tick_idx)
    ax.set_xticklabels([seasons[i].replace("-", "–") for i in tick_idx],
                       fontsize=9, color="#555555")
    ax.set_ylabel("°C", fontsize=10, color="#444444", rotation=0, labelpad=12)
    ax.grid(axis="y", color="#e8e8e8", linewidth=0.8)
    ax.tick_params(axis="y", labelsize=8, colors="#555555", length=0)
    ax.tick_params(axis="x", length=0, pad=6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cccccc")
    ax.spines["bottom"].set_color("#cccccc")
    ax.legend(["نهار", "ليل"], loc="upper right", frameon=False,
              ncol=2, fontsize=9, handlelength=2.0)
    chart.canvas.draw()
    chart_rgba = np.asarray(chart.canvas.buffer_rgba())
    chart_im = Image.fromarray(chart_rgba[:, :, :3].copy(), "RGB")
    chart_im = chart_im.resize((W - 2 * PAD, CHART_H), Image.Resampling.LANCZOS)
    plt.close(chart)
    chart_y = H - PAD - CHART_H
    canvas.paste(chart_im, (PAD, chart_y))
    draw.line((PAD, chart_y - 10, W - PAD, chart_y - 10),
              fill="#dedede", width=1)

    frames.append(canvas)
    print(f"{idx + 1:02d}/23 {season}", flush=True)

# Quantize all frames against one palette to avoid temporal palette flicker.
pal_frames = []
palette_ref = frames[0].convert("P", palette=Image.Palette.ADAPTIVE, colors=256)
for frame in frames:
    pal_frames.append(frame.quantize(palette=palette_ref, dither=Image.Dither.NONE))

path = OUT / "linkedin_modis_day_night_side_by_side_23winters.gif"
pal_frames[0].save(
    path, save_all=True, append_images=pal_frames[1:],
    duration=1100, loop=0, optimize=True, disposal=2
)
print(
    "SAVED", path, "frames", len(pal_frames), "size", (W, H),
    "bytes", path.stat().st_size,
    "day_range", limits[specs[0][0]],
    "night_range", limits[specs[1][0]],
    "seasonal_day_mean_range", (float(day.min()), float(day.max())),
    "seasonal_night_mean_range", (float(night.min()), float(night.max())),
    flush=True
)
