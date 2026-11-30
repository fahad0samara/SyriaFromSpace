from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs/reports"; DOC=ROOT/"docs"; WEB=ROOT/"web"
panel=pd.read_csv(OUT/"chirps_imerg_native_0p1deg_matched_panel.csv")
assign=pd.read_csv(OUT/"chirps_imerg_full_syria_grid_region_assignments.csv")
# Transfer existing 0.05-degree cell labels to the nearest native 0.1-degree centre.
unique=panel[["lon","lat"]].drop_duplicates().reset_index(drop=True)
tree=cKDTree(assign[["lon","lat"]].to_numpy()); dist,idx=tree.query(unique[["lon","lat"]].to_numpy())
unique["adm1_name"]=assign.iloc[idx].adm1_name.to_numpy(); unique["macro_region"]=assign.iloc[idx].macro_region.to_numpy(); unique["label_distance_deg"]=dist
north=unique[unique.macro_region=="Northern and northeastern interior"].copy()
d=panel.merge(north,on=["lon","lat"],how="inner",validate="many_to_one")
d["absolute_difference_mm"]=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d["mean_intensity_mm"]=(d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2
d["relative_absolute_difference"]=d.absolute_difference_mm/(d.mean_intensity_mm+1)
EPISODES={"2002-03":["2002-10","2002-11","2002-12","2003-01","2003-02","2003-03","2003-04"],"2018-19":["2018-10","2018-11","2018-12","2019-01","2019-02","2019-03","2019-04"]}
GOVS=sorted(north.adm1_name.unique())
def partial(g,metric):
 x=rankdata(g.imerg_random_error_mm_hr.to_numpy()); y=rankdata(g[metric].to_numpy()); z=rankdata(np.log1p(g.imerg_native_0p1_mm.to_numpy()))
 md=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy(); X=np.column_stack([np.ones(len(g)),z,md])
 rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]; ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
 return float(np.corrcoef(rx,ry)[0,1])
rows=[]; loo=[]; counts=[]
for ep,months in EPISODES.items():
 base=d[d.month.isin(months)].copy()
 for gov in GOVS:
  g=base[base.adm1_name==gov]
  counts.append({"episode":ep,"governorate":gov,"n_cells":g[["lon","lat"]].drop_duplicates().shape[0],"n_cell_months":len(g),"n_months":g.month.nunique()})
  for metric in ["absolute_difference_mm","relative_absolute_difference"]:
   rows.append({"episode":ep,"governorate":gov,"metric":metric,"n_cells":g[["lon","lat"]].drop_duplicates().shape[0],"n_cell_months":len(g),"raw_spearman":spearmanr(g.imerg_random_error_mm_hr,g[metric]).statistic,"partial_rank_correlation":partial(g,metric)})
 for metric in ["absolute_difference_mm","relative_absolute_difference"]:
  full=partial(base,metric)
  for omitted in ["NONE"]+GOVS:
   sub=base if omitted=="NONE" else base[base.adm1_name!=omitted]
   val=partial(sub,metric)
   loo.append({"episode":ep,"metric":metric,"omitted_governorate":omitted,"n_governorates":sub.adm1_name.nunique(),"n_cells":sub[["lon","lat"]].drop_duplicates().shape[0],"n_cell_months":len(sub),"partial_rank_correlation":val,"full_north_correlation":full,"change_from_full":val-full})
# Month-by-month raw correlations within each governorate (descriptive).
monthly=[]
for ep,months in EPISODES.items():
 for gov in GOVS:
  for month in months:
   g=d[(d.adm1_name==gov)&(d.month==month)]
   monthly.append({"episode":ep,"governorate":gov,"month":month,"n_cells":len(g),"raw_spearman":spearmanr(g.imerg_random_error_mm_hr,g.absolute_difference_mm).statistic})
summary=pd.DataFrame(rows); loo=pd.DataFrame(loo); counts=pd.DataFrame(counts); monthly=pd.DataFrame(monthly)
summary.to_csv(OUT/"chirps_imerg_north_governorate_summary.csv",index=False)
loo.to_csv(OUT/"chirps_imerg_north_leave_one_governorate_out.csv",index=False)
counts.to_csv(OUT/"chirps_imerg_north_governorate_counts.csv",index=False)
monthly.to_csv(OUT/"chirps_imerg_north_governorate_monthly.csv",index=False)
# Plot absolute-disagreement partial coefficients by governorate and episode.
fig,axs=plt.subplots(1,2,figsize=(13,6),sharey=True)
for ax,(ep,_) in zip(axs,EPISODES.items()):
 s=summary[(summary.episode==ep)&(summary.metric=="absolute_difference_mm")].sort_values("partial_rank_correlation")
 ax.axvline(0,color="black",linewidth=.8); ax.barh(s.governorate,s.partial_rank_correlation); ax.set_title(ep); ax.set_xlabel("Partial rank correlation")
 ax.grid(axis="x",alpha=.2)
fig.suptitle("Governorate-level association within northern Syria\nAdjusted for IMERG intensity and month")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-north-governorate.png",dpi=190,bbox_inches="tight"); plt.close(fig)
# LOO sensitivity plot, absolute disagreement only.
fig,axs=plt.subplots(1,2,figsize=(13,5.5),sharey=True)
for ax,(ep,_) in zip(axs,EPISODES.items()):
 s=loo[(loo.episode==ep)&(loo.metric=="absolute_difference_mm")].sort_values("partial_rank_correlation")
 labels=["All governorates" if x=="NONE" else "Exclude "+x for x in s.omitted_governorate]
 ax.barh(labels,s.partial_rank_correlation); ax.axvline(float(s.full_north_correlation.iloc[0]),color="black",linestyle="--",linewidth=1,label="Full north estimate")
 ax.set_title(ep); ax.set_xlabel("Partial rank correlation"); ax.grid(axis="x",alpha=.2); ax.legend(fontsize=8)
fig.suptitle("Leave-one-governorate-out sensitivity")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-north-leave-one-out.png",dpi=190,bbox_inches="tight"); plt.close(fig)
# Text report (ASCII source for robust Windows shell handling).
lines=["# Northern Syria governorate-level robustness of IMERG randomError association","","## Aim and data","","This analysis tests whether the northern/northeastern macroregion association is distributed across its four governorates or dominated by one governorate. It uses the native 0.1-degree matched panel for two previously selected seven-month episodes: October 2002-April 2003 and October 2018-April 2019. December 2012 is not included.","","The four governorates are Al-Hasakeh, Aleppo, Ar-Raqqa and Deir-ez-Zor. Existing governorate labels from the 0.05-degree CHIRPS grid were transferred to native IMERG cell centres by nearest-centre matching; this is not a fresh polygon overlay. Cells near governorate boundaries may be assigned differently under exact polygon intersection.","","## Method","","For each governorate and episode, the ranks of IMERG randomError and the disagreement metric were residualized against ranked log(1 + IMERG monthly precipitation) and month fixed effects. The correlation between residuals is the partial rank association. The analysis reports absolute and relative absolute disagreement. It also repeats the pooled northern estimate after excluding each governorate in turn. These are sensitivity analyses, not formal tests that governorates differ.","","## Governorate sample sizes","","| Episode | Governorate | Native cells | Cell-months | Months |","|---|---|---:|---:|---:|"]
for r in counts.itertuples(index=False): lines.append(f"| {r.episode} | {r.governorate} | {r.n_cells:,} | {r.n_cell_months:,} | {r.n_months} |")
lines += ["","## Governorate-specific estimates","","| Episode | Governorate | Metric | Raw rho | Partial rho |","|---|---|---|---:|---:|"]
for r in summary.itertuples(index=False): lines.append(f"| {r.episode} | {r.governorate} | {r.metric} | {r.raw_spearman:.3f} | {r.partial_rank_correlation:.3f} |")
lines += ["","## Leave-one-governorate-out results","","The full northern estimate is shown alongside estimates after excluding each governorate. A stable sign and similar magnitude across omissions would indicate the pooled signal is not solely driven by one governorate. Changes in magnitude or sign indicate sensitivity to regional composition.","","| Episode | Metric | Excluded governorate | Cells retained | Partial rho | Change from full |","|---|---|---|---:|---:|---:|"]
for r in loo.itertuples(index=False): lines.append(f"| {r.episode} | {r.metric} | {r.omitted_governorate} | {r.n_cells:,} | {r.partial_rank_correlation:.3f} | {r.change_from_full:+.3f} |")
lines += ["","## Interpretation and limitations","","The selected episodes were chosen for prior event comparisons, not sampled randomly from the climatology. Cell-month observations are spatially and temporally dependent; no naive p-values are used. Governorate-specific estimates are descriptive and should not be interpreted as differences in product accuracy. IMERG randomError is an internal product estimate, not observed error, and CHIRPS is not ground truth. IMERG precipitation is also used as the intensity control, so residual mathematical dependence may remain. Nearest-centre label transfer can misclassify boundary cells. No causal, validation, calibration or accuracy claim follows.","","## Reproducibility","","- `src/analyze_chirps_imerg_north_governorate_robustness.py`","- `outputs/reports/chirps_imerg_north_governorate_summary.csv`","- `outputs/reports/chirps_imerg_north_leave_one_governorate_out.csv`","- `outputs/reports/chirps_imerg_north_governorate_counts.csv`","- `outputs/reports/chirps_imerg_north_governorate_monthly.csv`","- `web/chirps-imerg-north-governorate.png`","- `web/chirps-imerg-north-leave-one-out.png","" ]
(DOC/"CHIRPS_IMERG_NORTH_GOVERNORATE_ROBUSTNESS.md").write_text("\n".join(lines),encoding="utf-8")
print("GOVERNORATE ESTIMATES\n",summary[summary.metric=="absolute_difference_mm"].to_string(index=False))
print("\nLEAVE ONE OUT\n",loo[loo.metric=="absolute_difference_mm"].to_string(index=False))
print("\nCOUNTS\n",counts.to_string(index=False))
