"""Robust, descriptive sensitivity checks for 24-season governorate time series."""
from __future__ import annotations

from pathlib import Path
import itertools
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "outputs/reports/governorate_winter_metrics.csv"
OUTPUT = ROOT / "outputs/reports/governorate_trend_robustness.csv"
MARKDOWN = ROOT / "docs/GOVERNORATE_ROBUSTNESS.md"
VARIABLES = {
    "NDVI": "ndvi_mean",
    "CHIRPS rainfall": "chirps_area_weighted_mean_mm",
}


def ols_slope(x: np.ndarray, y: np.ndarray) -> float:
    """Ordinary least-squares slope per decade."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    return float(np.polyfit(x, y, 1)[0] * 10.0)


def theil_sen_slope(x: np.ndarray, y: np.ndarray) -> float:
    """Median of all pairwise slopes, expressed per decade."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    slopes = [(y[j] - y[i]) / (x[j] - x[i]) for i, j in itertools.combinations(range(len(x)), 2) if x[j] != x[i]]
    if not slopes:
        return float("nan")
    return float(np.median(slopes) * 10.0)


def kendall_tau(x: np.ndarray, y: np.ndarray) -> float:
    """Kendall tau-a; ties contribute zero. Descriptive only, no p-value."""
    y = np.asarray(y, dtype=float)
    signs = [np.sign(y[j] - y[i]) for i, j in itertools.combinations(range(len(y)), 2)]
    return float(np.mean(signs)) if signs else float("nan")


def lag1_autocorrelation(y: np.ndarray) -> float:
    """Pearson correlation between adjacent values; undefined for constants."""
    y = np.asarray(y, dtype=float)
    if len(y) < 3 or np.std(y[:-1]) == 0 or np.std(y[1:]) == 0:
        return float("nan")
    return float(np.corrcoef(y[:-1], y[1:])[0, 1])


def summarize_series(x: np.ndarray, y: np.ndarray) -> dict[str, float]:
    """Calculate robust slopes and sensitivity to omitting one season."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) != 24 or len(y) != 24 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Each governorate series must contain 24 finite paired seasons")
    full_ols = ols_slope(x, y)
    full_ts = theil_sen_slope(x, y)
    loo = [ols_slope(np.delete(x, i), np.delete(y, i)) for i in range(len(x))]
    sign = np.sign(full_ols)
    agreement = float(np.mean([np.sign(v) == sign for v in loo])) if sign else float(np.mean([np.sign(v) == 0 for v in loo]))
    split = len(x) // 2
    return {
        "ols_slope_per_decade": full_ols,
        "theil_sen_slope_per_decade": full_ts,
        "kendall_tau_a": kendall_tau(x, y),
        "loo_same_direction_fraction": agreement,
        "first_12_ols_slope_per_decade": ols_slope(x[:split], y[:split]),
        "last_12_ols_slope_per_decade": ols_slope(x[split:], y[split:]),
        "lag1_autocorrelation": lag1_autocorrelation(y),
        "ols_theil_sen_same_direction": float(np.sign(full_ols) == np.sign(full_ts)),
    }


def build_robustness_table(metrics: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, group in metrics.groupby("adm1_name", sort=True):
        group = group.copy()
        group["year"] = group["season"].str[:4].astype(int)
        group = group.sort_values("year")
        x = group["year"].to_numpy(dtype=float)
        for variable, column in VARIABLES.items():
            stats = summarize_series(x, group[column].to_numpy(dtype=float))
            rows.append({"adm1_name": name, "adm1_pcode": group["adm1_pcode"].iloc[0], "variable": variable, "seasons": len(group), **stats})
    return pd.DataFrame(rows)


def write_markdown(table: pd.DataFrame) -> None:
    lines = [
        "# Governorate trend robustness checks", "",
        "## Purpose", "",
        "This supplementary analysis checks whether the direction of each 24-winter linear trend is sensitive to the choice of slope estimator, omission of one season, and division into early and late halves. It does not replace the original descriptive OLS summaries.", "",
        "## Methods", "",
        "- Theil-Sen slope: median of all pairwise slopes, in units per decade.",
        "- Kendall tau-a: rank-based monotonic association with time; ties contribute zero. No p-values are calculated.",
        "- Leave-one-season-out agreement: fraction of 24 OLS fits, each omitting one winter, that retain the sign of the full-period OLS slope.",
        "- Split-period slopes: separate OLS slopes for the first and last 12 winters.",
        "- Lag-1 autocorrelation: correlation between adjacent seasonal values; shown as a diagnostic, not used to adjust inference.",
        "- No statistical significance, causal effect, or forecast is claimed. With 24 observations, serial dependence and structural changes can materially affect trend interpretation.", "",
        "## Results", "",
        "| Governorate | Variable | OLS/decade | Theil-Sen/decade | Kendall tau-a | LOO direction agreement | First 12 slope | Last 12 slope | Lag-1 r |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in table.itertuples(index=False):
        lines.append(f"| {r.adm1_name} | {r.variable} | {r.ols_slope_per_decade:.4f} | {r.theil_sen_slope_per_decade:.4f} | {r.kendall_tau_a:.3f} | {r.loo_same_direction_fraction:.0%} | {r.first_12_ols_slope_per_decade:.4f} | {r.last_12_ols_slope_per_decade:.4f} | {r.lag1_autocorrelation:.3f} |")
    lines += ["", "## Interpretation limits", "", "Agreement across estimators and leave-one-out fits supports directional robustness within this particular 24-season record; it does not establish a statistically significant long-term climate trend. Different signs between the two 12-season halves indicate temporal instability and should discourage a single-trend narrative. Autocorrelation values are diagnostics only; no effective-sample-size or modified Mann-Kendall correction is applied.", "", "Reproduce with `python src/analyze_governorate_robustness.py`. Data source and zonal methods are documented in [GOVERNORATE_ANALYSIS.md](GOVERNORATE_ANALYSIS.md).", ""]
    MARKDOWN.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main() -> None:
    metrics = pd.read_csv(INPUT)
    table = build_robustness_table(metrics)
    table.to_csv(OUTPUT, index=False, float_format="%.8f")
    write_markdown(table)
    print(f"ROBUSTNESS_PASS rows={len(table)} governorates={table.adm1_name.nunique()} variables={table.variable.nunique()}")
    for variable, group in table.groupby("variable"):
        print(variable, "OLS/TS direction agreement", int(group.ols_theil_sen_same_direction.sum()), "/", len(group), "mean LOO", round(group.loo_same_direction_fraction.mean(), 3))


if __name__ == "__main__":
    main()
