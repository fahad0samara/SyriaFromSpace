from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "outputs" / "reports"
OUT = ROOT / "outputs" / "figures" / "modis_lst"
OUT.mkdir(parents=True, exist_ok=True)

# 1) Governorate trend comparison: Theil-Sen slopes, day and night
tr = pd.read_csv(REPORTS / "modis_lst_governorate_trends.csv")
day = tr[tr.metric == "day_lst_strict_mean_c"].set_index("adm1_name")
night = tr[tr.metric == "night_lst_strict_mean_c"].set_index("adm1_name")
names = sorted(set(day.index) & set(night.index))
names = sorted(names, key=lambda n: (day.loc[n, "theil_sen_slope_per_decade"] +
                                     night.loc[n, "theil_sen_slope_per_decade"]) / 2)
y = np.arange(len(names))
fig, ax = plt.subplots(figsize=(11, 8))
ax.scatter(day.loc[names, "theil_sen_slope_per_decade"], y - 0.13, label="Daytime")
ax.scatter(night.loc[names, "theil_sen_slope_per_decade"], y + 0.13, label="Nighttime")
ax.axvline(0, linewidth=0.8)
ax.set_yticks(y, names)
ax.set_xlabel("Theil–Sen slope (°C per decade)")
ax.set_title("MODIS LST seasonal trends by governorate\nStrict QA; 2001–02 to 2024–25")
ax.grid(axis="x", alpha=0.25)
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "lst_theil_sen_trends_governorates.png", dpi=220)
plt.close(fig)

# 2) Seasonal daytime anomaly heatmap, z scores
an = pd.read_csv(REPORTS / "modis_lst_governorate_winter_anomalies.csv")
piv = an.pivot(index="adm1_name", columns="winter_season", values="day_lst_strict_mean_z")
piv = piv.reindex(sorted(piv.index))
fig, ax = plt.subplots(figsize=(16, 7))
im = ax.imshow(piv.values, aspect="auto", interpolation="nearest")
ax.set_yticks(np.arange(len(piv.index)), piv.index)
ax.set_xticks(np.arange(len(piv.columns)), piv.columns, rotation=65, ha="right")
ax.set_title("Daytime land-surface temperature anomalies by governorate\nStandardized within each governorate across the study period")
ax.set_xlabel("Winter season")
fig.colorbar(im, ax=ax, label="Standardized anomaly (z)")
fig.tight_layout()
fig.savefig(OUT / "lst_day_anomaly_heatmap.png", dpi=220)
plt.close(fig)

# 3) Strict QA vs detailed-review acceptance, long-term average by governorate
s = pd.read_csv(REPORTS / "modis_lst_governorate_winter_summary.csv")
q = s.groupby("adm1_name", as_index=True)[[
    "day_strict_qa_pct_of_valid", "day_detailed_review_pct_of_valid",
    "night_strict_qa_pct_of_valid", "night_detailed_review_pct_of_valid"
]].mean()
q = q.sort_values("day_strict_qa_pct_of_valid")
fig, ax = plt.subplots(figsize=(11, 8))
yy = np.arange(len(q))
ax.scatter(q.day_strict_qa_pct_of_valid, yy - 0.16, label="Day — strict")
ax.scatter(q.day_detailed_review_pct_of_valid, yy - 0.05, label="Day — detailed review")
ax.scatter(q.night_strict_qa_pct_of_valid, yy + 0.05, label="Night — strict")
ax.scatter(q.night_detailed_review_pct_of_valid, yy + 0.16, label="Night — detailed review")
ax.set_yticks(yy, q.index)
ax.set_xlim(0, 105)
ax.set_xlabel("Accepted observations (% of valid LST observations)")
ax.set_title("MOD11A2 QA acceptance by governorate\nMean across 24 winters; strict and detailed-review paths kept separate")
ax.grid(axis="x", alpha=0.25)
ax.legend(loc="lower right")
fig.tight_layout()
fig.savefig(OUT / "lst_qa_acceptance_governorates.png", dpi=220)
plt.close(fig)

print("FIGURES_CREATED", sorted(p.name for p in OUT.glob("*.png")))
