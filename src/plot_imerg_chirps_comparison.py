"""Plot targeted CHIRPS–IMERG extreme-pixel comparisons from the generated summary CSV."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "outputs/reports/imerg_chirps_extreme_pixel_comparison.csv"
target = ROOT / "outputs/figures/imerg_chirps_extreme_pixel_comparison.png"

df = pd.read_csv(source)
labels = ["December 2012", "Winter 2002–03", "Winter 2018–19"]
x = np.arange(len(df))
width = 0.34
chirps = df["chirps_pixel_mm"].to_numpy(dtype=float)
imerg = df["imerg_nearest_cell_total_mm"].to_numpy(dtype=float)
low = df["imerg_3x3_min_mm"].to_numpy(dtype=float)
high = df["imerg_3x3_max_mm"].to_numpy(dtype=float)
ratios = df["chirps_to_imerg_ratio"].to_numpy(dtype=float)

fig, ax = plt.subplots(figsize=(12, 6.75))
ax.bar(x - width / 2, chirps, width, label="CHIRPS v3 (0.05°)")
ax.bar(x + width / 2, imerg, width, label="GPM IMERG Final V07B (0.1°)")
ax.errorbar(
    x + width / 2,
    imerg,
    yerr=np.vstack([imerg - low, high - imerg]),
    fmt="none",
    capsize=5,
    linewidth=1.4,
    label="IMERG 3 × 3 neighborhood range",
)
for i, ratio in enumerate(ratios):
    ax.text(
        x[i],
        max(chirps[i], high[i]) * 1.045,
        f"CHIRPS / IMERG = {ratio:.2f}×",
        ha="center",
        va="bottom",
        fontsize=10,
        fontweight="bold",
    )

ax.set_title("Extreme-pixel precipitation comparison — western Syria", pad=18, weight="bold")
ax.set_ylabel("Precipitation accumulation (mm)")
ax.set_xticks(x, labels)
ax.set_ylim(0, float(chirps.max()) * 1.20)
ax.grid(axis="y", alpha=0.22)
ax.set_axisbelow(True)
ax.legend(frameon=False, ncol=3, loc="upper left")
fig.text(
    0.5,
    0.015,
    "Nearest IMERG 0.1° cell to each CHIRPS maximum; monthly mean rate converted using exact calendar-month hours. "
    "IMERG Final is a merged satellite–gauge estimate. The 3 × 3 range is spatial context, not an uncertainty interval; "
    "these three sites do not represent a Syria-wide validation.",
    ha="center",
    va="bottom",
    fontsize=8.5,
    wrap=True,
)
fig.tight_layout(rect=(0, 0.075, 1, 1))
target.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(target, dpi=300, bbox_inches="tight")
plt.close(fig)
print("FIGURE", target.relative_to(ROOT), "BYTES", target.stat().st_size)
