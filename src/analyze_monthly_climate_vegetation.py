"""Descriptive monthly rainfall-NDVI associations within Oct-Apr seasons."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "outputs/reports/monthly_governorate_metrics.csv"
OUT = ROOT / "outputs/reports"


def corr(x, y):
    x = np.asarray(x, dtype=float); y = np.asarray(y, dtype=float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 4 or np.std(x[ok]) == 0 or np.std(y[ok]) == 0:
        return np.nan, int(ok.sum())
    return float(np.corrcoef(x[ok], y[ok])[0, 1]), int(ok.sum())


def winter_key(month):
    dt = pd.Period(month, freq="M")
    return dt.year if dt.month >= 10 else dt.year - 1


def main():
    d = pd.read_csv(INPUT)
    required = {"month", "adm1_name", "adm1_pcode", "ndvi_mean", "chirps_mean_mm", "modis_valid_pixel_share_pct", "chirps_valid_cell_share_pct"}
    missing = required - set(d.columns)
    if missing: raise ValueError(f"Missing columns: {sorted(missing)}")
    d["month"] = pd.PeriodIndex(d["month"], freq="M")
    d["winter"] = d["month"].map(lambda x: x.year if x.month >= 10 else x.year - 1)
    # retain October-April only; never bridge May-September.
    d = d[d.month.map(lambda x: x.month in (10,11,12,1,2,3,4))].copy()
    d = d[(d.modis_valid_pixel_share_pct >= 90) & (d.chirps_valid_cell_share_pct >= 99)].copy()
    rows=[]
    for (code, name), g in d.groupby(["adm1_pcode", "adm1_name"]):
        g = g.sort_values("month")
        for lag in (0,1,2):
            xs=[]; ys=[]
            for _, season in g.groupby("winter"):
                season=season.sort_values("month").set_index("month")
                for m, rec in season.iterrows():
                    rain_month = m - lag
                    if rain_month in season.index:
                        xs.append(float(season.loc[rain_month, "chirps_mean_mm"]))
                        ys.append(float(rec.ndvi_mean))
            r,n=corr(xs,ys)
            rows.append({"adm1_pcode":code,"adm1_name":name,"rainfall_lag_months":lag,"pearson_r":r,"paired_months":n,"coverage_filter":"MODIS >=90%; CHIRPS >=99%","interpretation":"descriptive association; not causal; no significance testing"})
    result=pd.DataFrame(rows)
    result.to_csv(OUT/"monthly_governorate_lag_correlations.csv",index=False)
    # Full governorate-month series for charts and independent review.
    d.sort_values(["adm1_name","month"]).assign(month=lambda x:x.month.astype(str)).to_csv(OUT/"monthly_governorate_analysis_series.csv",index=False)
    summary=(result.pivot(index=["adm1_pcode","adm1_name"],columns="rainfall_lag_months",values="pearson_r").reset_index().rename(columns={0:"r_same_month",1:"r_lag1",2:"r_lag2"}))
    summary.to_csv(OUT/"monthly_governorate_lag_summary.csv",index=False)
    print(f"INPUT_ROWS={len(pd.read_csv(INPUT))} FILTERED_ROWS={len(d)} GOVERNORATES={d.adm1_pcode.nunique()}")
    print("OUTPUTS=monthly_governorate_lag_correlations.csv,monthly_governorate_analysis_series.csv,monthly_governorate_lag_summary.csv")
    print(summary.to_string(index=False))

if __name__ == "__main__": main()
