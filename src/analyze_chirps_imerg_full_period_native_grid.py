"""Full-period CHIRPS vs IMERG V07B comparison on native 0.1-degree support."""
from __future__ import annotations
from pathlib import Path
import calendar, json
import numpy as np
import pandas as pd
import h5py, rasterio, geopandas as gpd
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from scipy.stats import pearsonr, spearmanr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
CH=ROOT/"data/processed/chirps_codab_monthly"
IM=ROOT/"data/external/gpm_imerg_final_v07b"
OUT=ROOT/"outputs/reports"
FIG=ROOT/"web/chirps-imerg-full-period-native-grid.png"
START=(2001,10); END=(2025,4)
def month_list(start=START,end=END):
    available=sorted(x.stem.split("_")[1] for x in CH.glob("CHIRPS_*.tif"))
    return [month for month in available if start<=tuple(map(int,month.split("-")))<=end]
MONTHS=month_list()
first=CH/f"CHIRPS_{MONTHS[0]}.tif"
if not first.exists(): raise FileNotFoundError(first)
with rasterio.open(first) as src:
    src_bounds=src.bounds
with h5py.File(IM/f"IMERG_{MONTHS[0]}_V07B.HDF5","r") as h:
    all_lon=h["Grid/lon"][:].astype("float64"); all_lat=h["Grid/lat"][:].astype("float64")
ix=np.flatnonzero((all_lon+0.05>src_bounds.left)&(all_lon-0.05<src_bounds.right))
iy=np.flatnonzero((all_lat+0.05>src_bounds.bottom)&(all_lat-0.05<src_bounds.top))
lon=all_lon[ix]; lat=all_lat[iy]
dst_transform=from_origin(float(lon[0]-0.05),float(lat[-1]+0.05),0.1,0.1)
dst_shape=(len(lat),len(lon))
print("target native grid",dst_shape,"centres",len(lon)*len(lat),"months",len(MONTHS),flush=True)
missing=[]
for month in MONTHS:
    y,m=map(int,month.split("-"))
    for path in (CH/f"CHIRPS_{month}.tif",IM/f"IMERG_{month}_V07B.HDF5"):
        if not path.exists(): missing.append(str(path))
if missing: raise FileNotFoundError("Missing source files: " + "; ".join(missing[:30]) + f"; total missing: {len(missing)}")
rows=[]; metadata=[]
for i,month in enumerate(MONTHS,1):
    cp=CH/f"CHIRPS_{month}.tif"; hp=IM/f"IMERG_{month}_V07B.HDF5"
    with rasterio.open(cp) as src:
        a=src.read(1).astype("float32")
        valid=(np.isfinite(a)&(a!=src.nodata)&(a>=0)).astype("float32")
        ch=np.full(dst_shape,-9999,dtype="float32"); coverage=np.zeros(dst_shape,dtype="float32")
        reproject(a,ch,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=dst_transform,dst_crs="EPSG:4326",dst_nodata=-9999,resampling=Resampling.average,init_dest_nodata=True)
        reproject(valid,coverage,src_transform=src.transform,src_crs=src.crs,dst_transform=dst_transform,dst_crs="EPSG:4326",dst_nodata=0,resampling=Resampling.average,init_dest_nodata=True)
    y,m=map(int,month.split("-")); hours=calendar.monthrange(y,m)[1]*24
    with h5py.File(hp,"r") as h:
        g=h["Grid"]
        rate=np.asarray(g["precipitation"][0,:,:],dtype="float32")[np.ix_(ix,iy)].T[::-1,:]
        weight=np.asarray(g["gaugeRelativeWeighting"][0,:,:],dtype="float32")[np.ix_(ix,iy)].T[::-1,:]
        err=np.asarray(g["randomError"][0,:,:],dtype="float32")[np.ix_(ix,iy)].T[::-1,:]
        qpi=np.asarray(g["precipitationQualityIndex"][0,:,:],dtype="float32")[np.ix_(ix,iy)].T[::-1,:]
        fill=float(g["precipitation"].attrs.get("_FillValue",-9999.9))
        units=str(g["precipitation"].attrs.get("units",b"unknown"))
        t0=int(g["time_bnds"][0,0]); t1=int(g["time_bnds"][0,1])
    im=rate*hours
    ok=(coverage>=0.999)&(ch>=0)&np.isfinite(ch)&np.isfinite(im)&(im>=0)&(rate!=fill)&(weight>=0)&(err>=0)
    rr,cc=np.where(ok)
    for r,c in zip(rr,cc):
        rows.append((month,float(lon[c]),float(lat[::-1][r]),float(ch[r,c]),float(im[r,c]),float(coverage[r,c]),float(weight[r,c]),float(err[r,c]),float(qpi[r,c])))
    metadata.append({"month":month,"grid_cells":int(ok.sum()),"partial_cells":int(((coverage>0)&(coverage<.999)).sum()),"candidate_cells":int(coverage.size),"time_start_seconds":t0,"time_end_seconds":t1,"native_precipitation_units":units,"rate_to_monthly_conversion_hours":hours})
    print(f"[{i}/{len(MONTHS)}] {month} complete-support cells={int(ok.sum())} partial={int(((coverage>0)&(coverage<.999)).sum())}",flush=True)
d=pd.DataFrame(rows,columns=["month","lon","lat","chirps_mm","imerg_mm","chirps_coverage_fraction","imerg_gauge_relative_weight_pct","imerg_random_error_mm_hr","imerg_quality_index"])
d.to_csv(OUT/"chirps_imerg_full_period_native_0p1deg_panel.csv.gz",index=False,compression="gzip")
monthly=[]
for month,g in d.groupby("month",sort=True):
    x=g.chirps_mm.to_numpy(); y=g.imerg_mm.to_numpy(); positive=y>0
    monthly.append({"month":month,"n_cells":len(g),"chirps_mean_mm":float(x.mean()),"imerg_mean_mm":float(y.mean()),"chirps_median_mm":float(np.median(x)),"imerg_median_mm":float(np.median(y)),"median_difference_mm":float(np.median(x-y)),"median_ratio":float(np.median(x[positive]/y[positive])) if positive.any() else np.nan,"pearson_r":float(pearsonr(x,y).statistic) if len(g)>2 else np.nan,"spearman_rho":float(spearmanr(x,y).statistic) if len(g)>2 else np.nan,"imerg_random_error_median_mm_hr":float(g.imerg_random_error_mm_hr.median()),"imerg_gauge_weight_median_pct":float(g.imerg_gauge_relative_weight_pct.median())})
pm=pd.DataFrame(monthly); pm.to_csv(OUT/"chirps_imerg_full_period_native_0p1deg_monthly_metrics.csv",index=False)
pd.DataFrame(metadata).to_csv(OUT/"chirps_imerg_full_period_native_0p1deg_source_metadata.csv",index=False)
# Cell summaries across the entire common period.
cell=d.groupby(["lon","lat"]).agg(months=("month","nunique"),chirps_median_mm=("chirps_mm","median"),imerg_median_mm=("imerg_mm","median"),difference_median_mm=("chirps_mm",lambda x:float(np.median(x-d.loc[x.index,"imerg_mm"]))),mean_difference_mm=("chirps_mm",lambda x:float(np.mean(x-d.loc[x.index,"imerg_mm"])))).reset_index()
cell.to_csv(OUT/"chirps_imerg_full_period_native_0p1deg_cell_summary.csv",index=False)
# Water-year seasons October-April; require all seven months per cell and season.
seasonal=[]
for start_year in range(2001,2025):
    months=[f"{start_year:04d}-{m:02d}" for m in range(10,13)]+[f"{start_year+1:04d}-{m:02d}" for m in range(1,5)]
    s=d[d.month.isin(months)].groupby(["lon","lat"]).agg(n_months=("month","nunique"),chirps_season_mm=("chirps_mm","sum"),imerg_season_mm=("imerg_mm","sum")).reset_index()
    s=s[s.n_months==7].copy(); s["season"]=f"{start_year}-{str(start_year+1)[-2:]}"; seasonal.append(s)
se=pd.concat(seasonal,ignore_index=True); se.to_csv(OUT/"chirps_imerg_full_period_native_0p1deg_wet_season_cell_totals.csv.gz",index=False,compression="gzip")
season_metrics=[]
for season,g in se.groupby("season",sort=True):
    x=g.chirps_season_mm.to_numpy(); y=g.imerg_season_mm.to_numpy(); pos=y>0
    season_metrics.append({"season":season,"n_cells":len(g),"chirps_mean_mm":float(x.mean()),"imerg_mean_mm":float(y.mean()),"median_difference_mm":float(np.median(x-y)),"median_ratio":float(np.median(x[pos]/y[pos])) if pos.any() else np.nan,"pearson_r":float(pearsonr(x,y).statistic),"spearman_rho":float(spearmanr(x,y).statistic)})
sm=pd.DataFrame(season_metrics); sm.to_csv(OUT/"chirps_imerg_full_period_native_0p1deg_wet_season_metrics.csv",index=False)
season_cell=se.groupby(["lon","lat"]).agg(n_seasons=("season","nunique"),median_wet_season_difference_mm=("chirps_season_mm",lambda x:float(np.median(x-se.loc[x.index,"imerg_season_mm"]))),median_wet_season_chirps_mm=("chirps_season_mm","median"),median_wet_season_imerg_mm=("imerg_season_mm","median")).reset_index()
season_cell.to_csv(OUT/"chirps_imerg_full_period_native_0p1deg_wet_season_cell_summary.csv",index=False)
# Summary JSON.
summary={"period_start":MONTHS[0],"period_end":MONTHS[-1],"expected_months":len(MONTHS),"season_months_only":True,"seasonal_month_coverage":"October-April; May-September absent from local CHIRPS monthly inventory","months_with_data":int(pm.month.nunique()),"matched_cell_months":len(d),"unique_native_cells":int(d[["lon","lat"]].drop_duplicates().shape[0]),"minimum_monthly_cells":int(pm.n_cells.min()),"maximum_monthly_cells":int(pm.n_cells.max()),"median_monthly_pearson_r":float(pm.pearson_r.median()),"median_monthly_spearman_rho":float(pm.spearman_rho.median()),"median_monthly_cell_difference_mm":float(pm.median_difference_mm.median()),"median_monthly_cell_ratio":float(pm.median_ratio.median()),"median_monthly_imerg_random_error_mm_hr":float(pm.imerg_random_error_median_mm_hr.median()),"median_monthly_gauge_relative_weight_pct":float(pm.imerg_gauge_weight_median_pct.median()),"complete_wet_seasons":int(sm.season.nunique()),"wet_season_cell_records":len(se),"cells_with_complete_wet_season_records":int(season_cell.shape[0]),"median_wet_season_pearson_r":float(sm.pearson_r.median()),"median_wet_season_spearman_rho":float(sm.spearman_rho.median()),"median_wet_season_cell_difference_mm":float(sm.median_difference_mm.median()),"median_wet_season_cell_ratio":float(sm.median_ratio.median()),"spatial_support":"native IMERG 0.1 degree; CHIRPS aggregated by rasterio average; retain only >=99.9% CHIRPS source coverage","IMERG_conversion":"monthly mean precipitation rate multiplied by exact Gregorian calendar month hours","interpretation":"descriptive product comparison; no ground truth, calibration or causal inference"}
(OUT/"chirps_imerg_full_period_native_0p1deg_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
# Figure: monthly agreement, monthly difference, and spatial pattern of wet-season differences.
fig=plt.figure(figsize=(16,10)); gs=fig.add_gridspec(2,2,height_ratios=[1,1.35],hspace=.32,wspace=.22)
ax1=fig.add_subplot(gs[0,0]); ax2=fig.add_subplot(gs[0,1]); ax3=fig.add_subplot(gs[1,:])
ax1.plot(pm.month,pm.pearson_r,label="Pearson r",linewidth=1.2); ax1.plot(pm.month,pm.spearman_rho,label="Spearman rho",linewidth=1.2)
ax1.set_ylim(0,1); ax1.set_ylabel("Spatial correlation"); ax1.set_title("Monthly spatial agreement"); ax1.grid(alpha=.25); ax1.legend()
ax2.plot(pm.month,pm.median_difference_mm,label="Median CHIRPS - IMERG",linewidth=1.1); ax2.axhline(0,linewidth=.8)
ax2.set_ylabel("Median cell difference (mm/month)"); ax2.set_title("Monthly median cell-level difference"); ax2.grid(alpha=.25)
tick_positions=np.arange(0,len(pm),14); tick_labels=pm.month.iloc[tick_positions]
for ax in (ax1,ax2):
    ax.set_xticks(tick_positions); ax.set_xticklabels(tick_labels,rotation=40,ha="right")
lim=float(np.nanquantile(np.abs(season_cell.median_wet_season_difference_mm),.98))
sc=ax3.scatter(season_cell.lon,season_cell.lat,c=season_cell.median_wet_season_difference_mm,s=22,marker="s",cmap="coolwarm",vmin=-lim,vmax=lim,linewidths=0)
adm=gpd.read_file(ROOT/"data/external/hdx_cod_ab_syr/syr_admin1.geojson").to_crs("EPSG:4326")
adm.boundary.plot(ax=ax3,color="black",linewidth=.45,alpha=.65)
ax3.set_title("Median cell-level CHIRPS - IMERG wet-season total difference (24 seasons, mm/season)")
ax3.set_xlabel("Longitude"); ax3.set_ylabel("Latitude"); ax3.set_aspect("equal",adjustable="datalim"); ax3.grid(alpha=.15)
fig.colorbar(sc,ax=ax3,label="Median wet-season difference (mm)",shrink=.82,pad=.015)
fig.suptitle("CHIRPS-IMERG comparison across 168 matched wet-season months (Oct 2001-Apr 2025)",fontsize=15)
fig.tight_layout(); fig.savefig(FIG,dpi=210,bbox_inches="tight"); plt.close(fig)
unique_cells=d[["lon","lat"]].drop_duplicates().shape[0]
report=[
    "# Full-period CHIRPS-IMERG comparison on native IMERG support", "",
    "## Scope and harmonisation", "",
    f"This analysis compares {MONTHS[0]} through {MONTHS[-1]} ({len(MONTHS)} months available across 24 October-April wet seasons) using CHIRPS monthly accumulations and GPM IMERG Final V07B monthly fields. IMERG is evaluated on its native 0.1-degree grid; CHIRPS 0.05-degree monthly rasters are aggregated to those cells using area-average resampling. Only cells with at least 99.9% CHIRPS source coverage are retained. The local CHIRPS monthly archive contains October-April only (168 months across 24 wet seasons); May-September files are absent and no missing months are imputed. The grid is clipped to the CHIRPS Syria raster extent; each month's valid native-cell count is reported rather than assumed constant.", "",
    "IMERG monthly mean precipitation rates are converted to monthly accumulations by multiplying by the exact Gregorian calendar hours in each month, consistent with the established project convention. The IMERG randomError and gaugeRelativeWeighting fields are retained as product-internal diagnostics, not used as independent validation.", "",
    "## Full-period monthly summary", "",
    f"- Months expected / available: {len(MONTHS)} / {pm.month.nunique()}.",
    f"- Matched cell-month records: {len(d):,}.",
    f"- Unique native cells: {unique_cells:,}.",
    f"- Valid native cells per month: {pm.n_cells.min()} to {pm.n_cells.max()}.",
    f"- Median monthly spatial Pearson r: {pm.pearson_r.median():.3f}; Spearman rho: {pm.spearman_rho.median():.3f}.",
    f"- Median across months of median cell-level CHIRPS-IMERG difference: {pm.median_difference_mm.median():.2f} mm/month.",
    f"- Median across months of median cell-level CHIRPS/IMERG ratio: {pm.median_ratio.median():.3f}.", "",
    "| Year | Months | Median Pearson r | Median difference (mm) | Median ratio |",
    "|---|---:|---:|---:|---:|"
]
for year,g in pm.assign(year=pm.month.str[:4]).groupby("year"):
    report.append(f"| {year} | {len(g)} | {g.pearson_r.median():.3f} | {g.median_difference_mm.median():.2f} | {g.median_ratio.median():.3f} |")
report += ["", "## October-April wet-season comparison", "",
    f"- Complete wet seasons: {sm.season.nunique()}.", f"- Season-cell records: {len(se):,}.",
    f"- Median seasonal spatial Pearson r: {sm.pearson_r.median():.3f}; Spearman rho: {sm.spearman_rho.median():.3f}.",
    f"- Median seasonal cell-level CHIRPS-IMERG difference: {sm.median_difference_mm.median():.2f} mm/season.",
    f"- Median seasonal cell-level CHIRPS/IMERG ratio: {sm.median_ratio.median():.3f}.", "",
    "| Wet season | Cells | Pearson r | Median difference (mm) | Median ratio |",
    "|---|---:|---:|---:|---:|"]
for r in sm.itertuples(index=False):
    report.append(f"| {r.season} | {r.n_cells} | {r.pearson_r:.3f} | {r.median_difference_mm:.2f} | {r.median_ratio:.3f} |")
report += ["", "## Interpretation limits", "",
    "This is a full available wet-season extension of the earlier 15-month selected-event comparison; it is not a full-calendar-year monthly series. It is not a gauge validation: IMERG Final monthly estimates incorporate gauge information and CHIRPS is not ground truth. The two products have different retrieval and adjustment systems. Spatial cell dependence and temporal autocorrelation mean pooled cell-month pairs are not independent; this report therefore emphasises month- and season-level summaries and does not report naive pooled significance tests. The CHIRPS full-coverage rule can exclude edge cells, and the number of valid cells is audited monthly. No correction factor, calibration, causal or accuracy claim is inferred.", "",
    "## Data provenance", "",
    "- NASA GPM IMERG Final monthly V07B product DOI: https://doi.org/10.5067/GPM/IMERG/3B-MONTH/07.",
    "- NCAR Geoscience Data Exchange dataset d736000, DOI: https://doi.org/10.5065/KRNV-Y644.",
    "- Monthly source HDF5 files were retrieved from the public OSDF HTTPS replica. The accompanying manifest records each file URL, byte size and SHA-256 digest.",
    "- The IMERG precipitation variable identifies the merged microwave-infrared-gauge estimate; its gauge-relative-weighting and randomError fields are internal product diagnostics, not independent validation.", "",
    "## Reproducibility", "",
    "- `src/download_imerg_monthly_series.py` - resumable integrity-checked source downloader.",
    "- `src/analyze_chirps_imerg_full_period_native_grid.py` - full-period native-grid analysis.",
    "- `outputs/reports/imerg_v07b_download_manifest_full_period.json` - source URLs, sizes and SHA-256 hashes.",
    "- `outputs/reports/chirps_imerg_full_period_native_0p1deg_monthly_metrics.csv` - monthly comparisons.",
    "- `outputs/reports/chirps_imerg_full_period_native_0p1deg_wet_season_metrics.csv` - wet-season comparisons.",
    "- `outputs/reports/chirps_imerg_full_period_native_0p1deg_wet_season_cell_summary.csv` - per-cell seasonal difference summary.",
    "- The 300,384-row cell-month panel and 42,912-row cell-season panel are generated locally as compressed CSV intermediates and intentionally excluded from Git by the repository's outputs/reports ignore rule; rerun this script to regenerate them from the 168 source HDF5 files in the download manifest.",
    "- `outputs/reports/chirps_imerg_full_period_native_0p1deg_summary.json` - machine-readable summary.",
    "- `web/chirps-imerg-full-period-native-grid.png` - full-period diagnostic figure.", ""]
(ROOT/"docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md").write_text(chr(10).join(report),encoding="utf-8")
print("FULL PERIOD SUMMARY",json.dumps(summary,indent=2),flush=True)
print("SEASON SUMMARY",sm.round(3).to_string(index=False),flush=True)
print("MONTHLY EXTREMES",pm.sort_values("median_difference_mm").head(5).to_string(index=False),pm.sort_values("median_difference_mm").tail(5).to_string(index=False),flush=True)
