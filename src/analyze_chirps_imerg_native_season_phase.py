from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import rankdata, spearmanr
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs/reports"; DOC=ROOT/"docs"; WEB=ROOT/"web"
d=pd.read_csv(OUT/"chirps_imerg_native_0p1deg_matched_panel.csv")
d["month_num"]=pd.to_datetime(d.month+"-01").dt.month
d["season_phase"]=np.select([d.month_num.isin([10,11]),d.month_num.isin([12,1,2]),d.month_num.isin([3,4])],["Early wet season (Oct-Nov)","Core winter (Dec-Feb)","Late wet season (Mar-Apr)"],default="Other")
d["absolute_difference_mm"]=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d["mean_intensity_mm"]=(d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2
d["relative_absolute_difference"]=d.absolute_difference_mm/(d.mean_intensity_mm+1)
phases=["Early wet season (Oct-Nov)","Core winter (Dec-Feb)","Late wet season (Mar-Apr)"]
metrics=["absolute_difference_mm","relative_absolute_difference"]
def partial(g,metric):
 x=rankdata(g.imerg_random_error_mm_hr.to_numpy()); y=rankdata(g[metric].to_numpy())
 z=rankdata(np.log1p(g.imerg_native_0p1_mm.to_numpy()))
 m=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy()
 X=np.column_stack([np.ones(len(g)),z,m])
 rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]; ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
 return float(np.corrcoef(rx,ry)[0,1])
rows=[]
for phase in phases:
 g=d[d.season_phase==phase]
 for metric in metrics:
  rows.append({"season_phase":phase,"months":",".join(sorted(g.month.unique())),"n_months":g.month.nunique(),"n_cell_months":len(g),"n_cells":g[["lon","lat"]].drop_duplicates().shape[0],"metric":metric,"raw_spearman":spearmanr(g.imerg_random_error_mm_hr,g[metric]).statistic,"partial_rank_correlation":partial(g,metric)})
summary=pd.DataFrame(rows); summary.to_csv(OUT/"chirps_imerg_native_season_phase_summary.csv",index=False)
monthly=[]
for phase in phases:
 for month,g in d[d.season_phase==phase].groupby("month",sort=True):
  for metric in metrics:
   monthly.append({"season_phase":phase,"month":month,"n_cells":len(g),"metric":metric,"spearman_rho":spearmanr(g.imerg_random_error_mm_hr,g[metric]).statistic})
monthly=pd.DataFrame(monthly); monthly.to_csv(OUT/"chirps_imerg_native_season_phase_monthly.csv",index=False)
cells=d[["lon","lat"]].drop_duplicates(); boot=[]
for width in [.5,1.0]:
 c=cells.copy(); c["block"]=np.floor(c.lon/width).astype(str)+"_"+np.floor(c.lat/width).astype(str)
 mp=c.set_index(["lon","lat"]).block
 dd=d.copy(); dd["block"]=[mp.loc[(x,y)] for x,y in zip(dd.lon,dd.lat)]
 for phase in phases:
  base=dd[dd.season_phase==phase]; blocks=np.array(sorted(base.block.unique()))
  rng=np.random.default_rng(20261203+int(width*10)+phases.index(phase)*100)
  for metric in metrics:
   vals=[]
   for _ in range(200):
    chosen=rng.choice(blocks,size=len(blocks),replace=True)
    sample=pd.concat([base.loc[base.block==b] for b in chosen],ignore_index=True)
    if len(sample)>100 and sample.imerg_random_error_mm_hr.nunique()>1:
     v=partial(sample,metric)
     if np.isfinite(v): vals.append(v)
   point=partial(base,metric)
   boot.append({"block_width_deg":width,"season_phase":phase,"metric":metric,"n_blocks":len(blocks),"n_bootstrap":len(vals),"partial_rank_correlation":point,"interval_95_low":float(np.quantile(vals,.025)),"interval_95_high":float(np.quantile(vals,.975))})
boot=pd.DataFrame(boot); boot.to_csv(OUT/"chirps_imerg_native_season_phase_spatial_bootstrap.csv",index=False)
fig,axs=plt.subplots(1,2,figsize=(12,4.8))
for ax,width in zip(axs,[.5,1.0]):
 sub=boot[(boot.block_width_deg==width)&(boot.metric=="absolute_difference_mm")].set_index("season_phase").loc[phases]
 x=np.arange(len(phases)); y=sub.partial_rank_correlation.to_numpy()
 ax.errorbar(x,y,yerr=[y-sub.interval_95_low.to_numpy(),sub.interval_95_high.to_numpy()-y],fmt="o",capsize=5)
 ax.axhline(0,linewidth=.8); ax.set_xticks(x,["Early wet\nOct-Nov","Core winter\nDec-Feb","Late wet\nMar-Apr"])
 ax.set_ylabel("Partial rank correlation"); ax.set_title(f"{width:.1f}° spatial blocks")
fig.suptitle("IMERG randomError vs absolute CHIRPS–IMERG disagreement\nAdjusted for IMERG intensity and month")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-native-season-phase-sensitivity.png",dpi=190,bbox_inches="tight"); plt.close(fig)
fig,ax=plt.subplots(figsize=(11,4.6))
for phase in phases:
 g=monthly[(monthly.season_phase==phase)&(monthly.metric=="absolute_difference_mm")]
 ax.plot(g.month,g.spearman_rho,marker="o",label=phase)
ax.axhline(0,linewidth=.8); ax.set_xlabel("Selected calendar month"); ax.set_ylabel("Spearman rho")
ax.set_title("Month-specific association: randomError vs absolute disagreement")
ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(WEB/"chirps-imerg-native-season-monthly-stability.png",dpi=190,bbox_inches="tight"); plt.close(fig)
lines=["# Seasonal-phase sensitivity of IMERG randomError and product disagreement","","## Purpose and sample","",
"This analysis asks whether the association between IMERG randomError and absolute CHIRPS–IMERG disagreement differs across broad phases of the wet season. It uses the same native 0.1° complete-support panel: 1,788 cells in each of 15 previously selected months (26,820 cell-month records). The phases are early wet season (October–November), core winter (December–February), and late wet season (March–April). These are analytical calendar groupings, not independently validated climatological seasons. December 2012 remains a single selected month.","",
"## Seasonal-phase estimates","","Within each phase, ranks of randomError and the disagreement metric are residualized against ranked log(1 + IMERG monthly precipitation) and month fixed effects. The residual correlation is reported as a partial rank association. Each phase contains only 3–4 selected calendar months, so results are exploratory and should not be generalized to all winters or years.","",
"| Phase | Months represented | Months | Cell-months | Cells | Metric | Raw rho | Partial rho |","|---|---|---:|---:|---:|---|---:|---:|"]
for r in summary.itertuples(index=False):
 lines.append(f"| {r.season_phase} | {r.months} | {r.n_months} | {r.n_cell_months:,} | {r.n_cells:,} | {r.metric} | {r.raw_spearman:.3f} | {r.partial_rank_correlation:.3f} |")
lines += ["","## Spatial-block sensitivity","","Spatial blocks were resampled within each phase, retaining monthly records for each selected cell. Each setting uses 200 bootstrap draws when valid. Intervals describe resampling sensitivity, not formal inferential confidence intervals; effective spatial block counts are limited.","","| Block width | Phase | Metric | Blocks | Valid draws | Partial rho | 95% resampling interval |","|---:|---|---|---:|---:|---:|---:|"]
for r in boot.itertuples(index=False):
 lines.append(f"| {r.block_width_deg:.1f}° | {r.season_phase} | {r.metric} | {r.n_blocks} | {r.n_bootstrap} | {r.partial_rank_correlation:.3f} | {r.interval_95_low:.3f} to {r.interval_95_high:.3f} |")
lines += ["","## Month-level stability","","Month-specific Spearman coefficients are supplied in outputs/reports/chirps_imerg_native_season_phase_monthly.csv. Each month contains one spatial cross-section of the same selected cells; months are not independent replications. Coefficient variation is descriptive, not a test of seasonal differences.","",
"## Interpretation and limitations","","Season-phase stratification does not establish that season causes diagnostic disagreement. Month fixed effects remove calendar-month offsets within each phase, while intensity adjustment controls only a monotonic association with IMERG monthly amount. This analysis cannot isolate storm type, retrieval regime, or other confounding. The same 15 months were selected for earlier event/extreme analyses; they are not a random or representative sample of the climatological wet season. Cell-month records are spatially and temporally dependent.","",
"IMERG randomError is an internal product estimate, not observed error. CHIRPS is not ground truth either. These results do not validate either product and do not support calibration, causal or accuracy claims. Phase comparisons have different numbers of months and selected episode composition; December 2012 is only one core-winter month.","",
"## Reproducibility","","- src/analyze_chirps_imerg_native_season_phase.py","- outputs/reports/chirps_imerg_native_season_phase_summary.csv","- outputs/reports/chirps_imerg_native_season_phase_monthly.csv","- outputs/reports/chirps_imerg_native_season_phase_spatial_bootstrap.csv","- web/chirps-imerg-native-season-phase-sensitivity.png","- web/chirps-imerg-native-season-monthly-stability.png",""]
(DOC/"CHIRPS_IMERG_SEASON_PHASE_SENSITIVITY.md").write_text("\n".join(lines),encoding="utf-8")
print("SUMMARY\n",summary.to_string(index=False))
print("\nBOOTSTRAP\n",boot.to_string(index=False))
print("\nMONTHLY\n",monthly[monthly.metric=="absolute_difference_mm"].to_string(index=False))
