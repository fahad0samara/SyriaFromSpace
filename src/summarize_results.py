"""Summarize the national winter metrics without changing source rasters."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
metrics_path = ROOT / "outputs/reports/national_winter_metrics.csv"
df = pd.read_csv(metrics_path).dropna(subset=["ndvi_mean"])
wet = df.loc[df.chirps_mean_oct_apr_mm.idxmax()] if df.chirps_mean_oct_apr_mm.notna().any() else None
dry = df.loc[df.chirps_mean_oct_apr_mm.idxmin()] if df.chirps_mean_oct_apr_mm.notna().any() else None
green = df.loc[df.ndvi_mean.idxmax()]
low = df.loc[df.ndvi_mean.idxmin()]
paired = df[["ndvi_mean", "chirps_mean_oct_apr_mm"]].dropna()
corr = {
    "n": len(paired),
    "pearson": float(paired.corr().iloc[0, 1]),
    "spearman": float(paired.corr(method="spearman").iloc[0, 1]),
} if len(paired) >= 3 else None
last = df.iloc[-1]

lines = [
    "# Syria Green Watch - Results snapshot",
    "",
    f"Processed winter seasons: **{len(df)}**.",
    "",
    f"Highest national mean NDVI: **{green.season}** ({green.ndvi_mean:.3f}).",
    f"Lowest national mean NDVI: **{low.season}** ({low.ndvi_mean:.3f}).",
]
if wet is not None:
    lines += [
        f"Highest CHIRPS October-April mean: **{wet.season}** ({wet.chirps_mean_oct_apr_mm:.1f} mm).",
        f"Lowest CHIRPS October-April mean: **{dry.season}** ({dry.chirps_mean_oct_apr_mm:.1f} mm).",
    ]
lines += [
    f"Latest winter: **{last.season}**, mean NDVI {last.ndvi_mean:.3f}, "
    f"valid-pixel share within the processing mask {last.valid_pixel_pct:.1f}%.",
    "",
    "## Rainfall-vegetation association",
    "",
]
if corr:
    lines.append(
        f"Across {corr['n']} paired winters, Pearson r = {corr['pearson']:.3f} "
        f"and Spearman rho = {corr['spearman']:.3f}. This is descriptive and does not establish causality."
    )
else:
    lines.append("Insufficient paired seasons for an association statistic.")
lines += [
    "",
    "## Interpretation",
    "NDVI reflects spectral vegetation greenness and can respond to crop calendars, soil background, "
    "irrigation, terrain and other factors. CHIRPS is a blended gridded rainfall product. A national "
    "time-series association cannot isolate the effect of rainfall or explain local changes.",
    "",
    "The valid-pixel share is the share of valid pixels within the processing mask, not the percentage "
    "of Syria's geographic area covered.",
    "",
    "See PROCESSING_QA.md, DATA_SOURCES.md, and seasonal raster valid-count layers for full methodological detail.",
]
(ROOT / "docs/RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
(ROOT / "outputs/reports/results_snapshot.json").write_text(
    json.dumps({
        "seasons": len(df),
        "greenest": {"season": green.season, "ndvi": float(green.ndvi_mean)},
        "lowest_ndvi": {"season": low.season, "ndvi": float(low.ndvi_mean)},
        "rainfall_vegetation_association": corr,
    }, indent=2),
    encoding="utf-8",
)
print("\n".join(lines))
