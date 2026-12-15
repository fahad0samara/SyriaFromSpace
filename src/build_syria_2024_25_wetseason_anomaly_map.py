from pathlib import Path
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "external" / "hdx_cod_ab_syr" / "syr_admin1.geojson"
TABLE = ROOT / "outputs" / "reports" / "chirps_v3_rnl_governorate_wetseason_anomaly_2024_25_vs_23season_median.csv"
OUT = ROOT / "outputs" / "figures" / "syria_2024_25_wetseason_rainfall_anomaly.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

stats = pd.read_csv(TABLE)
gdf = gpd.read_file(DATA)
gdf = gdf.merge(stats, left_on="adm1_pcode", right_on="pcode", how="left", validate="one_to_one")
if gdf["anomaly_pct"].isna().any() or len(gdf) != 14:
    raise ValueError("Governorate join incomplete or unexpected boundary count")
gdf["deficit_pct"] = -gdf["anomaly_pct"]

# Equal-area projection keeps governorate shapes and relative areas visually balanced.
map_gdf = gdf.to_crs("EPSG:6933")
fig = plt.figure(figsize=(16, 9), facecolor="white")
gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.15], left=0.055, right=0.96, top=0.77, bottom=0.18, wspace=0.12)
ax_map = fig.add_subplot(gs[0, 0])
ax_bar = fig.add_subplot(gs[0, 1])

cmap = plt.get_cmap("Reds")
norm = Normalize(vmin=0, vmax=60)
map_gdf.plot(column="deficit_pct", cmap=cmap, norm=norm, linewidth=0.65, edgecolor="#f7f7f7", ax=ax_map)
map_gdf.boundary.plot(ax=ax_map, color="#6b6b6b", linewidth=0.35)
ax_map.set_aspect("equal")
ax_map.set_axis_off()
ax_map.set_title("GOVERNORATE PATTERN", loc="left", fontsize=11, fontweight="bold", color="#333333", pad=12)

ordered = stats.sort_values("anomaly_pct", ascending=True).copy()
ordered["deficit_pct"] = -ordered["anomaly_pct"]
bar_colors = [cmap(norm(v)) for v in ordered["deficit_pct"]]
y = range(len(ordered))
ax_bar.barh(list(y), ordered["deficit_pct"], color=bar_colors, height=0.72)
ax_bar.set_yticks(list(y), labels=ordered["governorate"], fontsize=9)
ax_bar.invert_yaxis()
ax_bar.set_xlim(0, 68)
ax_bar.set_xlabel("Below 23-season median (%)", fontsize=9, labelpad=8)
ax_bar.set_title("RAINFALL DEFICIT BY GOVERNORATE", loc="left", fontsize=11, fontweight="bold", color="#333333", pad=12)
ax_bar.grid(axis="x", color="#e7e7e7", linewidth=0.7)
ax_bar.set_axisbelow(True)
for spine in ["top", "right", "left"]:
    ax_bar.spines[spine].set_visible(False)
ax_bar.spines["bottom"].set_color("#cccccc")
for i, v in enumerate(ordered["deficit_pct"]):
    ax_bar.text(v + 0.8, i, f"{v:.1f}%", va="center", ha="left", fontsize=8.5, color="#333333")

sm = ScalarMappable(norm=norm, cmap=cmap)
sm.set_array([])
cbar = fig.colorbar(sm, ax=ax_map, orientation="horizontal", fraction=0.055, pad=0.035, shrink=0.78)
cbar.set_label("Rainfall below historical median (%)", fontsize=8, labelpad=5)
cbar.ax.tick_params(labelsize=8, length=2)

national_current = 140.40644296214234
national_median = 223.5548467715315
national_deficit = 37.19373791719449
fig.suptitle("SYRIA | 2024–25 WET-SEASON RAINFALL DEFICIT", x=0.06, y=0.955, ha="left", fontsize=19, fontweight="bold", color="#222222")
fig.text(0.06, 0.895, "1 October 2024 – 30 April 2025  |  Compared with the 23-season median (2001–02 to 2023–24)", fontsize=10.5, color="#555555")
fig.text(0.06, 0.84, f"NATIONAL MEAN  {national_current:.1f} mm   |   HISTORICAL MEDIAN  {national_median:.1f} mm   |   DEFICIT  −{national_deficit:.1f}%", fontsize=11, fontweight="bold", color="#8f1d1d")
fig.text(0.06, 0.095, "All 14 governorates were below their own historical medians. Damascus has only 5 grid cells in this boundary/grid overlay; interpret its estimate cautiously.", fontsize=8.5, color="#444444")
fig.text(0.06, 0.055, "Source: CHIRPS v3.0 daily RNL final (ERA5-based disaggregation of pentadal CHIRPS totals); OCHA/HDX Syria ADM1 boundaries. Daily timing is model-disaggregated, not independent gauge observation.", fontsize=7.6, color="#666666")
fig.savefig(OUT, dpi=180, bbox_inches="tight", facecolor="white")
print("MAP", OUT)
print("GOVERNORATES", len(gdf), "below median", int((gdf["anomaly_pct"] < 0).sum()))
print("JOINED", gdf[["adm1_name", "season_2024_25_mm", "median_2001_02_to_2023_24_mm", "anomaly_pct", "cells_2024_25"]].sort_values("anomaly_pct").to_string(index=False))
