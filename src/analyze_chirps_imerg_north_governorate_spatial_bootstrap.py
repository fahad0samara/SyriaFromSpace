from pathlib import Path
from itertools import combinations
import numpy as np, pandas as pd
from scipy.stats import rankdata
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs/reports"; DOC=ROOT/"docs"; WEB=ROOT/"web"
panel=pd.read_csv(OUT/"chirps_imerg_native_0p1deg_matched_panel.csv")
assign=pd.read_csv(OUT/"chirps_imerg_full_syria_grid_region_assignments.csv")
# Preserve the same nearest-0.05-degree label transfer as the prior governorate analysis.
cells=panel[["lon","lat"]].drop_duplicates().reset_index(drop=True)
dist,ix=cKDTree(assign[["lon","lat"]].to_numpy()).query(cells[["lon","lat"]].to_numpy())
cells["governorate"]=assign.iloc[ix].adm1_name.to_numpy(); cells["macro_region"]=assign.iloc[ix].macro_region.to_numpy(); cells["assignment_distance_deg"]=dist
north=cells[cells.macro_region=="Northern and northeastern interior"].copy()
d=panel.merge(north,on=["lon","lat"],how="inner",validate="many_to_one")
d["absolute_difference_mm"]=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d["relative_absolute_difference"]=d.absolute_difference_mm/((d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2+1)
EPISODES={"2002-03":["2002-10","2002-11","2002-12","2003-01","2003-02","2003-03","2003-04"],"2018-19":["2018-10","2018-11","2018-12","2019-01","2019-02","2019-03","2019-04"]}
GOVS=["Al-Hasakeh","Aleppo","Ar-Raqqa","Deir-ez-Zor"]
METRICS=["absolute_difference_mm","relative_absolute_difference"]
WIDTHS=[.25,.5,1.0]; N_BOOT=400

def partial(g,metric):
 x=rankdata(g.imerg_random_error_mm_hr.to_numpy()); y=rankdata(g[metric].to_numpy()); z=rankdata(np.log1p(g.imerg_native_0p1_mm.to_numpy()))
 m=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy(); X=np.column_stack([np.ones(len(g)),z,m])
 rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]; ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
 return float(np.corrcoef(rx,ry)[0,1])
point=[]; governorate_draws=[]; block_counts=[]
for ep,months in EPISODES.items():
 base=d[d.month.isin(months)].copy()
 for gov in GOVS:
  g=base[base.governorate==gov]
  for metric in METRICS:
   point.append({"episode":ep,"governorate":gov,"metric":metric,"n_cells":g[["lon","lat"]].drop_duplicates().shape[0],"n_cell_months":len(g),"partial_rank_correlation":partial(g,metric)})
  for width in WIDTHS:
   b=g.copy(); b["block"]=np.floor(b.lon/width).astype(str)+"_"+np.floor(b.lat/width).astype(str)
   blocks=np.array(sorted(b.block.unique())); block_counts.append({"episode":ep,"governorate":gov,"block_width_deg":width,"n_spatial_blocks":len(blocks)})
   for metric in METRICS:
    rng=np.random.default_rng(20261130+int(width*1000)+GOVS.index(gov)*10000+list(EPISODES).index(ep)*100000+METRICS.index(metric)*1000000)
    vals=[]
    for rep in range(N_BOOT):
     chosen=rng.choice(blocks,size=len(blocks),replace=True)
     sample=pd.concat([b[b.block==block] for block in chosen],ignore_index=True)
     v=partial(sample,metric)
     if np.isfinite(v): vals.append(v)
    for rep,v in enumerate(vals): governorate_draws.append({"episode":ep,"governorate":gov,"metric":metric,"block_width_deg":width,"replicate":rep,"partial_rank_correlation":v})
point=pd.DataFrame(point); draws=pd.DataFrame(governorate_draws); counts=pd.DataFrame(block_counts)
point.to_csv(OUT/"chirps_imerg_north_governorate_bootstrap_point_estimates.csv",index=False)
draws.to_csv(OUT/"chirps_imerg_north_governorate_spatial_bootstrap_draws.csv",index=False)
counts.to_csv(OUT/"chirps_imerg_north_governorate_spatial_block_counts.csv",index=False)
# Governorate-level resampling ranges and pairwise contrasts.
intervals=[]
for keys,g in draws.groupby(["episode","governorate","metric","block_width_deg"]):
 vals=g.partial_rank_correlation.to_numpy(); p=point[(point.episode==keys[0])&(point.governorate==keys[1])&(point.metric==keys[2])].partial_rank_correlation.iloc[0]
 intervals.append({"episode":keys[0],"governorate":keys[1],"metric":keys[2],"block_width_deg":keys[3],"n_bootstrap":len(vals),"point_estimate":p,"interval_95_low":np.quantile(vals,.025),"interval_95_high":np.quantile(vals,.975)})
intervals=pd.DataFrame(intervals); intervals.to_csv(OUT/"chirps_imerg_north_governorate_spatial_intervals.csv",index=False)
contrasts=[]
for ep in EPISODES:
 for metric in METRICS:
  for width in WIDTHS:
   for a,b in combinations(GOVS,2):
    ga=draws[(draws.episode==ep)&(draws.metric==metric)&(draws.block_width_deg==width)&(draws.governorate==a)].sort_values("replicate")
    gb=draws[(draws.episode==ep)&(draws.metric==metric)&(draws.block_width_deg==width)&(draws.governorate==b)].sort_values("replicate")
    n=min(len(ga),len(gb)); delta=ga.partial_rank_correlation.to_numpy()[:n]-gb.partial_rank_correlation.to_numpy()[:n]
    pa=point[(point.episode==ep)&(point.governorate==a)&(point.metric==metric)].partial_rank_correlation.iloc[0]
    pb=point[(point.episode==ep)&(point.governorate==b)&(point.metric==metric)].partial_rank_correlation.iloc[0]
    contrasts.append({"episode":ep,"metric":metric,"block_width_deg":width,"governorate_a":a,"governorate_b":b,"point_difference_a_minus_b":pa-pb,"n_bootstrap_pairs":n,"interval_95_low":np.quantile(delta,.025),"interval_95_high":np.quantile(delta,.975),"bootstrap_share_difference_positive":float(np.mean(delta>0))})
contrasts=pd.DataFrame(contrasts); contrasts.to_csv(OUT/"chirps_imerg_north_governorate_pairwise_contrasts.csv",index=False)
# Plot absolute-disagreement estimates with block-resampling intervals.
fig,axs=plt.subplots(2,3,figsize=(15,9),sharex=True,sharey=True)
for i,ep in enumerate(EPISODES):
 for j,width in enumerate(WIDTHS):
  ax=axs[i,j]; s=intervals[(intervals.episode==ep)&(intervals.metric=="absolute_difference_mm")&(intervals.block_width_deg==width)].set_index("governorate").loc[GOVS]
  y=np.arange(len(GOVS)); x=s.point_estimate.to_numpy()
  ax.errorbar(x,y,xerr=[x-s.interval_95_low.to_numpy(),s.interval_95_high.to_numpy()-x],fmt='o',capsize=4)
  ax.axvline(0,color='black',linewidth=.8); ax.set_title(f"{ep} | {width:.2f} degree blocks"); ax.set_yticks(y,GOVS); ax.grid(axis='x',alpha=.2)
  if i==1: ax.set_xlabel("Partial rank correlation")
fig.suptitle("Governorate-specific IMERG diagnostic association with spatial-block resampling\nIntervals are sensitivity ranges, not formal confidence intervals")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-north-governorate-spatial-bootstrap.png",dpi=190,bbox_inches="tight"); plt.close(fig)
# Plot pairwise contrast intervals at 0.5 and 1 degree for primary metric.
fig,axs=plt.subplots(2,2,figsize=(14,9),sharex=True)
for i,ep in enumerate(EPISODES):
 for j,width in enumerate([.5,1.0]):
  ax=axs[i,j]; s=contrasts[(contrasts.episode==ep)&(contrasts.metric=="absolute_difference_mm")&(contrasts.block_width_deg==width)].copy()
  labels=[f"{a} - {b}" for a,b in zip(s.governorate_a,s.governorate_b)]
  y=np.arange(len(s)); x=s.point_difference_a_minus_b.to_numpy()
  ax.errorbar(x,y,xerr=[x-s.interval_95_low.to_numpy(),s.interval_95_high.to_numpy()-x],fmt='o',capsize=3)
  ax.axvline(0,color='black',linewidth=.8); ax.set_yticks(y,labels); ax.set_title(f"{ep} | {width:.1f} degree blocks"); ax.grid(axis='x',alpha=.2)
  if i==1: ax.set_xlabel("Difference in partial correlations (A - B)")
fig.suptitle("Pairwise governorate contrasts under spatial-block resampling\nZero-crossing ranges do not resolve a stable difference")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-north-governorate-pairwise.png",dpi=190,bbox_inches="tight"); plt.close(fig)
# Full report.
lines=["# Spatial-block robustness of northern Syrian governorate comparisons","","## Question and data","","This analysis tests whether the governorate-specific IMERG randomError associations differ robustly after accounting for spatial clustering. It uses the native 0.1-degree CHIRPS-IMERG matched panel, four northern/northeastern governorates, and two previously selected seven-month episodes: October 2002-April 2003 and October 2018-April 2019. The 15 months were selected for earlier comparisons and are not a random climatological sample.","","Governorate labels were transferred from the 0.05-degree CHIRPS grid to native 0.1-degree IMERG centres by nearest-centre assignment, matching the prior governorate analysis. This is not exact polygon intersection; boundary-adjacent cells may be misassigned.","","## Method","","For each governorate and episode, partial rank correlations were computed by ranking IMERG randomError and the disagreement metric, then residualizing both against ranked log(1 + IMERG monthly precipitation) and month fixed effects. Spatial blocks were defined by floor(longitude / width) and floor(latitude / width), with widths 0.25, 0.5 and 1.0 degrees. Blocks were resampled with replacement within each governorate, retaining all seven months for each sampled block. There were 400 draws per governorate, episode, metric and block width. Pairwise contrasts subtract independently resampled governorate coefficients; the resulting ranges are exploratory sensitivity summaries, not formal tests of between-governorate differences.","","## Spatial block counts","","| Episode | Governorate | 0.25 deg | 0.5 deg | 1.0 deg |","|---|---|---:|---:|---:|"]
for ep in EPISODES:
 for gov in GOVS:
  v=counts[(counts.episode==ep)&(counts.governorate==gov)].set_index("block_width_deg").n_spatial_blocks
  lines.append(f"| {ep} | {gov} | {int(v.loc[.25])} | {int(v.loc[.5])} | {int(v.loc[1.0])} |")
lines += ["","## Governorate-specific partial correlations and spatial resampling ranges","","Primary metric: absolute CHIRPS-IMERG disagreement.","","| Episode | Governorate | Point rho | 0.25 deg range | 0.5 deg range | 1.0 deg range |","|---|---|---:|---:|---:|---:|"]
for ep in EPISODES:
 for gov in GOVS:
  pp=point[(point.episode==ep)&(point.governorate==gov)&(point.metric=="absolute_difference_mm")].partial_rank_correlation.iloc[0]
  vals=[]
  for width in WIDTHS:
   r=intervals[(intervals.episode==ep)&(intervals.governorate==gov)&(intervals.metric=="absolute_difference_mm")&(intervals.block_width_deg==width)].iloc[0]
   vals.append(f"{r.interval_95_low:.3f} to {r.interval_95_high:.3f}")
  lines.append(f"| {ep} | {gov} | {pp:.3f} | {vals[0]} | {vals[1]} | {vals[2]} |")
lines += ["","## Pairwise governorate contrasts","","A minus B. A range crossing zero does not resolve a stable directional difference under that block design. The bootstrap share is the fraction of resampled differences above zero; it is descriptive, not a p-value.","","| Episode | Block width | A | B | Point difference | 95% resampling range | Share > 0 |","|---|---:|---|---|---:|---:|---:|"]
for ep in EPISODES:
 for width in WIDTHS:
  for r in contrasts[(contrasts.episode==ep)&(contrasts.metric=="absolute_difference_mm")&(contrasts.block_width_deg==width)].itertuples(index=False):
   lines.append(f"| {ep} | {width:.2f} | {r.governorate_a} | {r.governorate_b} | {r.point_difference_a_minus_b:+.3f} | {r.interval_95_low:.3f} to {r.interval_95_high:.3f} | {r.bootstrap_share_difference_positive:.3f} |")
lines += ["","## Interpretation","","The governorate-specific point estimates and leave-one-governorate-out results indicate episode-dependent composition: Deir-ez-Zor contributes strongly to the pooled northern association in 2002-03, whereas Aleppo contributes strongly in 2018-19. The spatial-block exercise assesses how sensitive these coefficients and pairwise contrasts are to resampling geographically grouped cells. It does not create independent ground observations, eliminate spatial confounding, or establish that one governorate has systematically higher product error. At 1-degree width, some governorates contain only four to nine blocks, so coarse-block ranges are especially unstable. The two episodes are selected and limited to seven months each; results cannot be generalized to all wet seasons.","","IMERG randomError is an internal product estimate, not observed error; CHIRPS is not ground truth. IMERG precipitation is used as the intensity control, so mathematical dependence may remain. No causal, accuracy, validation or calibration claim is warranted.","","## Reproducibility","","- `src/analyze_chirps_imerg_north_governorate_spatial_bootstrap.py`","- `outputs/reports/chirps_imerg_north_governorate_spatial_intervals.csv`","- `outputs/reports/chirps_imerg_north_governorate_pairwise_contrasts.csv`","- `outputs/reports/chirps_imerg_north_governorate_spatial_block_counts.csv`","- `outputs/reports/chirps_imerg_north_governorate_spatial_bootstrap_draws.csv`","- `outputs/reports/chirps_imerg_north_governorate_bootstrap_point_estimates.csv`","- `web/chirps-imerg-north-governorate-spatial-bootstrap.png`","- `web/chirps-imerg-north-governorate-pairwise.png`","" ]
(DOC/"CHIRPS_IMERG_NORTH_GOVERNORATE_SPATIAL_BOOTSTRAP.md").write_text("\n".join(lines),encoding="utf-8")
print("POINT ESTIMATES\n",point[point.metric=="absolute_difference_mm"].to_string(index=False))
print("INTERVALS\n",intervals[intervals.metric=="absolute_difference_mm"].to_string(index=False))
print("PAIRWISE 0.5deg\n",contrasts[(contrasts.metric=="absolute_difference_mm")&(contrasts.block_width_deg==.5)].to_string(index=False))
print("PAIRWISE 1deg\n",contrasts[(contrasts.metric=="absolute_difference_mm")&(contrasts.block_width_deg==1.0)].to_string(index=False))
