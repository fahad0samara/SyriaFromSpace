"""Full wet-season-period assessment of IMERG randomError and CHIRPS-IMERG disagreement."""
from __future__ import annotations
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import rankdata
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/reports"; DOC=ROOT/"docs"; WEB=ROOT/"web"
PANEL=OUT/"chirps_imerg_full_period_native_0p1deg_panel.csv.gz"
BOOT_REPS=200; WIDTHS=(0.5,1.0); SEED=20261130

# Load the complete 168-month, native-grid matched panel.
d=pd.read_csv(PANEL)
d["absolute_difference_mm"]=(d.chirps_mm-d.imerg_mm).abs()
d["relative_absolute_difference"] = d.absolute_difference_mm/(0.5*(d.chirps_mm+d.imerg_mm)+1.0)
d["signed_difference_mm"]=d.chirps_mm-d.imerg_mm
d["intensity_imerg"]=np.log1p(d.imerg_mm)
d["intensity_chirps"]=np.log1p(d.chirps_mm)
d["intensity_mean"]=np.log1p(0.5*(d.imerg_mm+d.chirps_mm))
MONTHS=sorted(d.month.unique())
CELLS=d[["lon","lat"]].drop_duplicates().sort_values(["lat","lon"]).reset_index(drop=True)
N_MONTHS=len(MONTHS); N_CELLS=len(CELLS)
if N_MONTHS!=168 or N_CELLS!=1788: raise ValueError(f"Unexpected support: {N_MONTHS} months, {N_CELLS} cells")

# Matrix rows are months, columns are identical native IMERG cell centres.
columns={"random_error":[],"absolute_difference":[],"relative_absolute_difference":[],"signed_difference":[],"intensity_imerg":[],"intensity_chirps":[],"intensity_mean":[]}
for month in MONTHS:
    g=d[d.month==month].sort_values(["lat","lon"])
    if len(g)!=N_CELLS or not np.allclose(g[["lon","lat"]].to_numpy(),CELLS[["lon","lat"]].to_numpy()):
        raise ValueError(f"Cell support mismatch in {month}")
    for key,col in [("random_error","imerg_random_error_mm_hr"),("absolute_difference","absolute_difference_mm"),("relative_absolute_difference","relative_absolute_difference"),("signed_difference","signed_difference_mm"),("intensity_imerg","intensity_imerg"),("intensity_chirps","intensity_chirps"),("intensity_mean","intensity_mean")]:
        columns[key].append(g[col].to_numpy(dtype=float))
A={k:np.vstack(v) for k,v in columns.items()}
# Percentile ranks are computed within each month; this removes month-level fixed effects.
R={k:rankdata(v,axis=1,method="average")/N_CELLS for k,v in A.items()}

def weighted_center(a,w):
    return a-np.average(a,axis=1,weights=w)[:,None]

def weighted_corr(x,y,w):
    xc=weighted_center(x,w); yc=weighted_center(y,w); ww=w[None,:]
    return float(np.sum(ww*xc*yc)/np.sqrt(np.sum(ww*xc*xc)*np.sum(ww*yc*yc)))

def partial_rank_corr(x,y,z,w=None):
    if w is None: w=np.ones(N_CELLS,dtype=float)
    xc=weighted_center(x,w); yc=weighted_center(y,w); zc=weighted_center(z,w); ww=w[None,:]
    den=float(np.sum(ww*zc*zc))
    if den<=0: return float("nan")
    bx=float(np.sum(ww*zc*xc)/den); by=float(np.sum(ww*zc*yc)/den)
    rx=xc-bx*zc; ry=yc-by*zc
    return float(np.sum(ww*rx*ry)/np.sqrt(np.sum(ww*rx*rx)*np.sum(ww*ry*ry)))

controls={"IMERG intensity":"intensity_imerg","CHIRPS intensity":"intensity_chirps","symmetric mean intensity":"intensity_mean"}
metrics={"absolute difference":"absolute_difference","relative absolute difference":"relative_absolute_difference","signed difference":"signed_difference"}
point=[]
for cname,zkey in controls.items():
    for mname,ykey in metrics.items():
        point.append({"intensity_control":cname,"disagreement_metric":mname,"raw_month_adjusted_rank_rho":weighted_corr(R["random_error"],R[ykey],np.ones(N_CELLS)),"partial_month_adjusted_rank_rho":partial_rank_corr(R["random_error"],R[ykey],R[zkey]),"n_months":N_MONTHS,"n_cells_per_month":N_CELLS,"n_cell_months":len(d)})
point=pd.DataFrame(point)
point.to_csv(OUT/"chirps_imerg_full_period_random_error_partial_rank.csv",index=False)

# Spatial block bootstrap: resample geographic blocks, preserving each block's full time series.
bootstrap=[]; block_counts=[]
for width in WIDTHS:
    block_labels=np.floor(CELLS.lon.to_numpy()/width).astype(int).astype(str)+"_"+np.floor(CELLS.lat.to_numpy()/width).astype(int).astype(str)
    unique_blocks,cell_block_index=np.unique(block_labels,return_inverse=True)
    n_blocks=len(unique_blocks)
    block_counts.append({"block_width_deg":width,"n_blocks":n_blocks,"bootstrap_replicates":BOOT_REPS})
    rng=np.random.default_rng(SEED+int(width*1000))
    for rep in range(BOOT_REPS):
        draw=rng.integers(0,n_blocks,size=n_blocks)
        multiplicity=np.bincount(draw,minlength=n_blocks)
        w=multiplicity[cell_block_index].astype(float)
        if w.sum()==0: continue
        for cname,zkey in controls.items():
            for mname in ("absolute difference","relative absolute difference"):
                ykey=metrics[mname]
                value=partial_rank_corr(R["random_error"],R[ykey],R[zkey],w)
                bootstrap.append({"block_width_deg":width,"replicate":rep,"intensity_control":cname,"disagreement_metric":mname,"partial_month_adjusted_rank_rho":value})
boot=pd.DataFrame(bootstrap); boot.to_csv(OUT/"chirps_imerg_full_period_random_error_spatial_bootstrap_draws.csv",index=False)
block_counts=pd.DataFrame(block_counts); block_counts.to_csv(OUT/"chirps_imerg_full_period_random_error_block_counts.csv",index=False)
interval=[]
for key,g in boot.groupby(["block_width_deg","intensity_control","disagreement_metric"]):
    vals=g.partial_month_adjusted_rank_rho.dropna().to_numpy()
    p=point[(point.intensity_control==key[1])&(point.disagreement_metric==key[2])].partial_month_adjusted_rank_rho.iloc[0]
    interval.append({"block_width_deg":key[0],"intensity_control":key[1],"disagreement_metric":key[2],"point_estimate":p,"n_bootstrap":len(vals),"resampling_95_low":np.quantile(vals,.025),"resampling_95_high":np.quantile(vals,.975)})
interval=pd.DataFrame(interval); interval.to_csv(OUT/"chirps_imerg_full_period_random_error_spatial_bootstrap.csv",index=False)

# Seasonal phase sensitivity; phase groups contain only months actually present in CHIRPS.
phase_map={10:"early wet season",11:"early wet season",12:"core winter",1:"core winter",2:"core winter",3:"late wet season",4:"late wet season"}
phase_rows=[]
for phase in ("early wet season","core winter","late wet season"):
    idx=np.array([i for i,m in enumerate(MONTHS) if phase_map[int(m.split("-")[1])]==phase],dtype=int)
    for cname,zkey in controls.items():
        for mname in ("absolute difference","relative absolute difference"):
            ykey=metrics[mname]
            phase_rows.append({"phase":phase,"n_months":len(idx),"intensity_control":cname,"disagreement_metric":mname,"partial_month_adjusted_rank_rho":partial_rank_corr(R["random_error"][idx],R[ykey][idx],R[zkey][idx])})
phase=pd.DataFrame(phase_rows); phase.to_csv(OUT/"chirps_imerg_full_period_random_error_phase_sensitivity.csv",index=False)

# Leave-one-wet-season-out sensitivity. Monthly rank transforms remain within their original month.
def season_of(month):
    y,m=map(int,month.split("-")); start=y if m>=10 else y-1
    return f"{start}-{str(start+1)[-2:]}"
seasons=sorted({season_of(m) for m in MONTHS})
loo=[]
for season in seasons:
    idx=np.array([i for i,m in enumerate(MONTHS) if season_of(m)!=season],dtype=int)
    for cname,zkey in controls.items():
        for mname,ykey in metrics.items():
            loo.append({"omitted_season":season,"intensity_control":cname,"disagreement_metric":mname,"partial_month_adjusted_rank_rho":partial_rank_corr(R["random_error"][idx],R[ykey][idx],R[zkey][idx]),"months_retained":len(idx)})
loo=pd.DataFrame(loo); loo.to_csv(OUT/"chirps_imerg_full_period_random_error_leave_one_season_out.csv",index=False)
loo_summary=loo.groupby(["intensity_control","disagreement_metric"]).partial_month_adjusted_rank_rho.agg(["min","median","max"]).reset_index()
loo_summary.to_csv(OUT/"chirps_imerg_full_period_random_error_leave_one_season_out_summary.csv",index=False)

# Figure: point estimates, geographic resampling ranges and seasonal phase variation.
fig,axs=plt.subplots(2,2,figsize=(14,10))
for ax,mname,title in [(axs[0,0],"absolute difference","Absolute CHIRPS-IMERG difference"),(axs[0,1],"relative absolute difference","Relative absolute disagreement")]:
    g=point[point.disagreement_metric==mname].set_index("intensity_control").loc[list(controls.keys())]
    x=np.arange(len(g)); width=.36
    ax.bar(x-width/2,g.raw_month_adjusted_rank_rho,width=width,label="Raw month-adjusted rho")
    ax.bar(x+width/2,g.partial_month_adjusted_rank_rho,width=width,label="Intensity-adjusted partial rho")
    ax.set_xticks(x,["IMERG","CHIRPS","Mean"]); ax.axhline(0,color="black",linewidth=.7); ax.set_title(title); ax.legend(fontsize=8); ax.grid(axis="y",alpha=.2)
ax=axs[1,0]
for cname in controls:
    g=interval[(interval.intensity_control==cname)&(interval.disagreement_metric=="absolute difference")].sort_values("block_width_deg")
    x=np.array([0.5,1.0])+(list(controls).index(cname)-1)*.06
    y=g.point_estimate.to_numpy(); lo=y-g.resampling_95_low.to_numpy(); hi=g.resampling_95_high.to_numpy()-y
    ax.errorbar(x,y,yerr=np.vstack([lo,hi]),marker="o",capsize=4,label=cname)
ax.set_xticks([.5,1.0],["0.5 deg","1.0 deg"]); ax.axhline(0,color="black",linewidth=.7); ax.set_title("Spatial-block resampling: absolute difference"); ax.set_ylabel("Partial rank association"); ax.legend(fontsize=7); ax.grid(alpha=.2)
ax=axs[1,1]
for cname in controls:
    g=phase[(phase.intensity_control==cname)&(phase.disagreement_metric=="absolute difference")].set_index("phase").loc[["early wet season","core winter","late wet season"]]
    ax.plot(["Early","Core winter","Late"],g.partial_month_adjusted_rank_rho,marker="o",label=cname)
ax.axhline(0,color="black",linewidth=.7); ax.set_title("Seasonal-phase sensitivity"); ax.set_ylabel("Partial rank association"); ax.legend(fontsize=7); ax.grid(alpha=.2)
fig.suptitle("IMERG randomError vs CHIRPS-IMERG disagreement: all 168 wet-season months")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-full-period-random-error.png",dpi=190,bbox_inches="tight"); plt.close(fig)

# Report tables and interpretation.
report=["# Full-period IMERG randomError diagnostic association","","## Scope and estimand","",f"This analysis uses all {N_MONTHS} CHIRPS-available October-April months from {MONTHS[0]} to {MONTHS[-1]}, {N_CELLS} matched native 0.1-degree IMERG cells per month and {len(d):,} cell-month records. IMERG randomError is an internal product estimate (mm/hr), not observed error. CHIRPS is not ground truth.","","For each month separately, randomError, disagreement and precipitation-intensity variables are converted to percentile ranks across the 1,788 spatial cells. Within-month centering removes month fixed effects. The reported partial rank association residualizes the ranked randomError and disagreement variables against ranked log(1 + precipitation intensity). Three alternative intensity controls are used: IMERG, CHIRPS and the symmetric mean of both products. This is a partial Spearman-like descriptive association, not a causal or accuracy statistic.","","## Full-period point estimates","","| Intensity control | Disagreement metric | Raw month-adjusted rho | Partial rank rho |","|---|---|---:|---:|"]
for r in point.itertuples(index=False): report.append(f"| {r.intensity_control} | {r.disagreement_metric} | {r.raw_month_adjusted_rank_rho:.3f} | {r.partial_month_adjusted_rank_rho:.3f} |")
report += ["","## Spatial-block resampling sensitivity","","Two hundred geographic-block resamples per block width; entire cell time series are retained within sampled blocks. Rank transforms are held at their full-sample within-month values and block multiplicities are used as weights. These are exploratory resampling ranges conditional on those ranks, not formal confidence intervals.","","| Block width | Intensity control | Metric | Point rho | Resampling range | Draws |","|---|---|---|---:|---:|---:|"]
for r in interval.itertuples(index=False): report.append(f"| {r.block_width_deg:.1f} deg | {r.intensity_control} | {r.disagreement_metric} | {r.point_estimate:.3f} | {r.resampling_95_low:.3f} to {r.resampling_95_high:.3f} | {r.n_bootstrap} |")
report += ["","## Wet-season phase sensitivity","","| Phase | Months | Intensity control | Metric | Partial rank rho |","|---|---:|---|---|---:|"]
for r in phase.itertuples(index=False): report.append(f"| {r.phase} | {r.n_months} | {r.intensity_control} | {r.disagreement_metric} | {r.partial_month_adjusted_rank_rho:.3f} |")
report += ["","## Leave-one-season-out sensitivity","","| Intensity control | Metric | Minimum rho | Median rho | Maximum rho |","|---|---|---:|---:|---:|"]
for r in loo_summary.itertuples(index=False): report.append(f"| {r.intensity_control} | {r.disagreement_metric} | {r.min:.3f} | {r.median:.3f} | {r.max:.3f} |")
report += ["","## Interpretation limits","","A positive association means the IMERG internal randomError diagnostic covaries spatially with product disagreement under the specified controls. It does not show that IMERG is wrong, that CHIRPS is correct, or that the diagnostic measures observed error. The intensity controls are themselves precipitation products; CHIRPS and symmetric-mean controls reduce dependence on IMERG-only intensity but do not eliminate shared retrieval, climatological or spatial confounding. The analysis is limited to the CHIRPS-available October-April months, and temporal autocorrelation remains. The spatial bootstrap conditions on full-sample ranks, while leave-one-season-out results are descriptive stability checks. No p-values, calibration factors or product-accuracy claims are made.","","## Reproducibility","","- `src/analyze_chirps_imerg_full_period_diagnostics.py`","- `outputs/reports/chirps_imerg_full_period_random_error_partial_rank.csv`","- `outputs/reports/chirps_imerg_full_period_random_error_spatial_bootstrap.csv`","- `outputs/reports/chirps_imerg_full_period_random_error_phase_sensitivity.csv`","- `outputs/reports/chirps_imerg_full_period_random_error_leave_one_season_out_summary.csv`","- `web/chirps-imerg-full-period-random-error.png`","- Input: `outputs/reports/chirps_imerg_full_period_native_0p1deg_panel.csv.gz` (local generated intermediate; excluded from Git).",""]
(DOC/"CHIRPS_IMERG_FULL_PERIOD_RANDOM_ERROR_DIAGNOSTICS.md").write_text(chr(10).join(report),encoding="utf-8")
print("POINT ESTIMATES\\n",point.round(4).to_string(index=False),flush=True)
print("SPATIAL BOOTSTRAP\\n",interval.round(4).to_string(index=False),flush=True)
print("PHASES\\n",phase.round(4).to_string(index=False),flush=True)
print("LOO SUMMARY\\n",loo_summary.round(4).to_string(index=False),flush=True)
