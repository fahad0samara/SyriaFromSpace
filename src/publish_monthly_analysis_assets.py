"""Publish refreshed monthly-analysis CSVs and figures to the static site."""
from __future__ import annotations

import csv
import html
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "outputs/reports"
FIGURES = ROOT / "outputs/figures/monthly_climate_vegetation"
ASSETS = ROOT / "web/assets/monthly_analysis"
PAGE = ROOT / "web/monthly-analysis.html"

CSV_FILES = [
    "monthly_governorate_metrics.csv",
    "monthly_governorate_winter_seasons.csv",
    "monthly_governorate_winter_summary.csv",
    "monthly_governorate_lag_summary.csv",
    "monthly_governorate_lag_correlations.csv",
]
PNG_FILES = [
    "map_mean_winter_ndvi.png",
    "map_mean_winter_precipitation.png",
    "governorate_winter_ndvi_timeseries.png",
    "rainfall_ndvi_lag_heatmap.png",
]


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name in CSV_FILES:
        shutil.copy2(REPORTS / name, ASSETS / name)
    for name in PNG_FILES:
        shutil.copy2(FIGURES / name, ASSETS / name)

    with (REPORTS / "monthly_governorate_lag_summary.csv").open(
        newline="", encoding="utf-8-sig"
    ) as handle:
        rows = list(csv.DictReader(handle))
    rows.sort(key=lambda row: row["adm1_pcode"])
    table_rows = []
    for row in rows:
        name = html.escape(row["adm1_name"])
        values = [float(row[key]) for key in ("r_same_month", "r_lag1", "r_lag2")]
        cells = "".join(f"<td>{value:.3f}</td>" for value in values)
        table_rows.append(f"<tr><td>{name}</td>{cells}</tr>")
    page = PAGE.read_text(encoding="utf-8-sig")
    start_token = "<tbody>\n"
    start = page.index(start_token) + len(start_token)
    end = page.index("</tbody>", start)
    page = page[:start] + "\n".join(table_rows) + page[end:]
    PAGE.write_text(page, encoding="utf-8")

    print("CSV_ASSETS", len(CSV_FILES))
    print("FIGURE_ASSETS", len(PNG_FILES))
    print("LAG_TABLE_ROWS", len(rows))
    print("PAGE_UPDATED", PAGE.relative_to(ROOT))


if __name__ == "__main__":
    main()
