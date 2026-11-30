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
terrain=pd.read_csv(OUT/"chirps_syria_grid_copernicus_terrain.csv")
# Same nearest-centre transfer used by the preceding governorate work.
cells=panel[["lon","lat"]].drop_duplicates().reset_index(drop=True)
dist,ix=cKDTree(assign[["lon","lat"]].to_numpy()).query(cells[["lon","lat"]].to_numpy())
cells["governorate"]=assign.iloc[ix].adm1_name.to_numpy(); cells["macro_region"]=assign.iloc[ix].macro_region.to_numpy()
north=cells[cells.macro_region=="Northern and northeastern interior"].copy()
d=panel.merge(north,on=["lon","lat"],how="inner",validate="many_to_one")
# Attach terrain from nearest 0.05-degree CHIRPS-grid centre to each native IMERG centre.
tdist,tix=cKDTree(terrain[["lon","lat"]].to_numpy()).query(d[["lon","lat"]].drop_duplicates().to_numpy())
tcells=d[["lon","lat"]].drop_duplicates().reset_index(drop=True)
tcells["terrain_match_distance_deg"]=tdist
for c in ["elevation_m","slope_horn_3x3_deg","tri_riley_3x3_m","local_roughness_sd_3x3_m","tpi_3x3_m"]: tcells[c]=terrain.iloc[tix][c].to_numpy()
d=d.merge(tcells,on=["lon","lat"],validate="many_to_one")
d["absolute_difference_mm"]=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d["mean_intensity_mm"]=(d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2
d["relative_absolute_difference"]=d.absolute_difference_mm/(d.mean_intensity_mm+1)
EPISODES={"2002-03":["2002-10","2002-11","2002-12","2003-01","2003-02","2003-03","2003-04"],"2018-19":["2018-10","2018-11","2018-12","2019-01","2019-02","2019-03","2019-04"]}
GOVS=["Al-Hasakeh","Aleppo","Ar-Raqqa","Deir-ez-Zor"]
rows=[]; summaries=[]
for ep,months in EPISODES.items():
 for gov in GOVS:
  g=d[(d.month.isin(months))&(d.governorate==gov)].copy()
  # Reproduce the partial-rank calculation and attribute the residual cross-product to cells.
  x=rankdata(g.imerg_random_error_mm_hr.to_numpy()); y=rankdata(g.absolute_difference_mm.to_numpy()); z=rankdata(np.log1p(g.imerg_native_0p1_mm.to_numpy()))
  md=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy(); X=np.column_stack([np.ones(len(g)),z,md])
  rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]; ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
  g["resid_random_error_rank"]=rx; g["resid_disagreement_rank"]=ry; g["residual_cross_product"]=rx*ry
  den=np.sqrt(np.sum(rx**2)*np.sum(ry**2))
  g["cell_contribution"]=g.residual_cross_product/den
  cell=g.groupby(["lon","lat","governorate"],as_index=False).agg(
   contribution=("cell_contribution","sum"), positive_month_contributions=("residual_cross_product",lambda s:int((s>0).sum())),
   mean_abs_difference_mm=("absolute_difference_mm","mean"),median_abs_difference_mm=("absolute_difference_mm","median"),
   mean_random_error_mm_hr=("imerg_random_error_mm_hr","mean"),mean_imerg_precip_mm=("imerg_native_0p1_mm","mean"),
   mean_chirps_precip_mm=("chirps_native_0p1_mm","mean"),elevation_m=("elevation_m","first"),slope_deg=("slope_horn_3x3_deg","first"),tri_m=("tri_riley_3x3_m","first"),roughness_m=("local_roughness_sd_3x3_m","first"),tpi_m=("tpi_3x3_m","first"),terrain_match_distance_deg=("terrain_match_distance_deg","first"))
  cell["episode"]=ep; cell["partial_rho_recomputed"]=np.corrcoef(rx,ry)[0,1]
  # top and bottom influence quantiles, defined separately within each governorate/episode.
  cell["influence_rank_pct"]=cell.contribution.rank(pct=True)
  cell["top_positive_decile"]=cell.influence_rank_pct>=.90
  cell["bottom_decile"]=cell.influence_rank_pct<=.10
  rows.append(cell)
  top=cell[cell.top_positive_decile]; bottom=cell[cell.bottom_decile]; middle=cell[~(cell.top_positive_decile|cell.bottom_decile)]
  for group_name,sub in [("top_positive_decile",top),("middle_80pct",middle),("bottom_decile",bottom)]:
   summaries.append({"episode":ep,"governorate":gov,"group":group_name,"n_cells":len(sub),"sum_cell_contribution":sub.contribution.sum(),"median_contribution":sub.contribution.median(),"median_abs_difference_mm":sub.median_abs_difference_mm.median(),"median_random_error_mm_hr":sub.mean_random_error_mm_hr.median(),"median_imerg_precip_mm":sub.mean_imerg_precip_mm.median(),"median_elevation_m":sub.elevation_m.median(),"median_slope_deg":sub.slope_deg.median(),"median_tri_m":sub.tri_m.median(),"median_roughness_m":sub.roughness_m.median(),"median_tpi_m":sub.tpi_m.median()})
  # Within-governorate descriptive rank associations between cell influence and terrain.
  for metric in ["elevation_m","slope_deg","tri_m","roughness_m","tpi_m","median_abs_difference_mm","mean_random_error_mm_hr"]:
   r=spearmanr(cell.contribution,cell[metric]).statistic
   summaries.append({"episode":ep,"governorate":gov,"group":"association_"+metric,"n_cells":len(cell),"sum_cell_contribution":np.nan,"median_contribution":r,"median_abs_difference_mm":np.nan,"median_random_error_mm_hr":np.nan,"median_imerg_precip_mm":np.nan,"median_elevation_m":np.nan,"median_slope_deg":np.nan,"median_tri_m":np.nan,"median_roughness_m":np.nan,"median_tpi_m":np.nan})
allcells=pd.concat(rows,ignore_index=True); summ=pd.DataFrame(summaries)
allcells.to_csv(OUT/"chirps_imerg_north_governorate_cell_contributions.csv",index=False)
summ.to_csv(OUT/"chirps_imerg_north_governorate_cell_contribution_summary.csv",index=False)
topcells=allcells.sort_values("contribution",ascending=False).groupby(["episode","governorate"],group_keys=False).head(5).copy()
topcells.to_csv(OUT/"chirps_imerg_north_governorate_top_contributing_cells.csv",index=False)
# Map the signed per-cell contribution in a 2x4 small-multiple grid.
fig,axs=plt.subplots(2,4,figsize=(17,9),sharex=True,sharey=True)
lim=np.nanquantile(np.abs(allcells.contribution),.99)
for i,ep in enumerate(EPISODES):
 for j,gov in enumerate(GOVS):
  ax=axs[i,j]; s=allcells[(allcells.episode==ep)&(allcells.governorate==gov)]
  sc=ax.scatter(s.lon,s.lat,c=s.contribution,cmap="coolwarm",vmin=-lim,vmax=lim,s=15,linewidths=0)
  top=s[s.top_positive_decile]; ax.scatter(top.lon,top.lat,facecolors="none",edgecolors="black",s=34,linewidths=.5)
  ax.set_title(f"{ep} | {gov}"); ax.grid(alpha=.15); ax.set_xlabel("Longitude")
  if j==0: ax.set_ylabel("Latitude")
fig.colorbar(sc,ax=axs.ravel().tolist(),label="Cell contribution to partial rank association",shrink=.8)
fig.suptitle("Spatial distribution of cell contributions to IMERG randomError?disagreement association\nBlack outlines: highest positive contribution decile within each governorate")
fig.savefig(WEB/"chirps-imerg-north-governorate-cell-contributions.png",dpi=190,bbox_inches="tight"); plt.close(fig)
# Terrain diagnostic plot: contribution versus slope, colour by elevation.
fig,axs=plt.subplots(2,4,figsize=(17,8),sharex=True,sharey=True)
for i,ep in enumerate(EPISODES):
 for j,gov in enumerate(GOVS):
  ax=axs[i,j]; s=allcells[(allcells.episode==ep)&(allcells.governorate==gov)]
  sc=ax.scatter(s.slope_deg,s.contribution,c=s.elevation_m,cmap="viridis",s=16,alpha=.8)
  ax.axhline(0,color="black",linewidth=.7); ax.set_title(f"{ep} | {gov}"); ax.grid(alpha=.15); ax.set_xlabel("DEM slope (degrees)")
  if j==0: ax.set_ylabel("Cell contribution")
fig.colorbar(sc,ax=axs.ravel().tolist(),label="Copernicus GLO-30 DSM elevation (m)",shrink=.8)
fig.suptitle("Cell influence versus local terrain: descriptive, not causal")
fig.savefig(WEB/"chirps-imerg-north-governorate-terrain-influence.png",dpi=190,bbox_inches="tight"); plt.close(fig)
lines=["# Where do northern governorate IMERG diagnostic associations come from?","","## Scope and question","","This analysis localizes the cell-level contributions to the partial rank association between IMERG randomError and absolute CHIRPS-IMERG disagreement in four northern/northeastern governorates during two previously selected seven-month episodes (October 2002-April 2003 and October 2018-April 2019). It asks whether the positive association is spatially concentrated and whether the cells with the largest positive contributions occupy systematically different terrain settings.","","The matched panel is on the native 0.1-degree IMERG grid (1,788 cells across Syria, 15 selected months). Governorate labels are transferred from the 0.05-degree CHIRPS grid by nearest-centre matching, as in prior work. Copernicus GLO-30 terrain attributes are attached from the nearest 0.05-degree CHIRPS grid centre; this is a nearest-cell terrain lookup, not aggregation or exact native-pixel sampling. GLO-30 is a DSM (vegetation/buildings may affect elevations), not bare-earth terrain.","","## Cell contribution method","","Within each governorate and episode, ranks of randomError and absolute disagreement are residualized against ranked log(1 + IMERG monthly precipitation) and month fixed effects. The partial rank correlation is the correlation of these residuals. Each cell's contribution is the sum across its seven months of the residual cross-product, divided by the full residual norm product. Contributions therefore sum to the recomputed partial correlation (up to numerical precision). Positive values increase the pooled residual association; negative values offset it. This is an algebraic decomposition of this particular partial correlation, not a causal influence measure.","","Cells are ranked by contribution within each governorate/episode. The top positive decile is defined as the upper 10% of the contribution ranking, not as a threshold of observed rainfall or product error. Terrain and rainfall contrasts are descriptive medians; no independent validation, causal inference or naive p-values are used.","","## Governorate and episode results","","| Episode | Governorate | Cells | Partial rho | Top-decile cells | Top-decile sum contribution | Middle 80% sum | Bottom-decile sum |","|---|---|---:|---:|---:|---:|---:|---:|"]
for ep in EPISODES:
 for gov in GOVS:
  s=allcells[(allcells.episode==ep)&(allcells.governorate==gov)]; top=s[s.top_positive_decile]; mid=s[~(s.top_positive_decile|s.bottom_decile)]; bot=s[s.bottom_decile]
  lines.append(f"| {ep} | {gov} | {len(s)} | {s.contribution.sum():.3f} | {len(top)} | {top.contribution.sum():.3f} | {mid.contribution.sum():.3f} | {bot.contribution.sum():.3f} |")
lines += ["","## Highest-contribution cells","","These are the five largest positive cell contributions in each governorate/episode. Coordinates identify native 0.1-degree IMERG cell centres. They are diagnostic decomposition terms, not validated error hotspots.","","| Episode | Governorate | Longitude | Latitude | Contribution | Mean abs difference (mm) | Mean randomError (mm/hr) | Elevation (m) | Slope (deg) | TRI (m) |","|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for r in topcells.itertuples(index=False):
 lines.append(f"| {r.episode} | {r.governorate} | {r.lon:.3f} | {r.lat:.3f} | {r.contribution:.5f} | {r.mean_abs_difference_mm:.2f} | {r.mean_random_error_mm_hr:.4f} | {r.elevation_m:.1f} | {r.slope_deg:.2f} | {r.tri_m:.2f} |")
lines += ["","## Terrain and rainfall profile of top positive contributors","","| Episode | Governorate | Group | Cells | Median abs difference (mm) | Median randomError (mm/hr) | Median elevation (m) | Median slope (deg) | Median TRI (m) |","|---|---|---|---:|---:|---:|---:|---:|---:|"]
for r in summ[summ.group.isin(["top_positive_decile","middle_80pct","bottom_decile"])].itertuples(index=False):
 lines.append(f"| {r.episode} | {r.governorate} | {r.group} | {r.n_cells} | {r.median_abs_difference_mm:.2f} | {r.median_random_error_mm_hr:.4f} | {r.median_elevation_m:.1f} | {r.median_slope_deg:.2f} | {r.median_tri_m:.2f} |")
lines += ["","## Rank association between cell contribution and terrain","","Spearman rho; these are exploratory descriptive associations across cells within each governorate/episode, not independent observations and not significance tests.","","| Episode | Governorate | Elevation | Slope | TRI | Roughness | TPI | Median absolute disagreement | Mean randomError |","|---|---|---:|---:|---:|---:|---:|---:|---:|"]
for ep in EPISODES:
 for gov in GOVS:
  s=summ[(summ.episode==ep)&(summ.governorate==gov)&(summ.group.str.startswith("association_"))].set_index("group").median_contribution
  lines.append(f"| {ep} | {gov} | {s.loc['association_elevation_m']:.3f} | {s.loc['association_slope_deg']:.3f} | {s.loc['association_tri_m']:.3f} | {s.loc['association_roughness_m']:.3f} | {s.loc['association_tpi_m']:.3f} | {s.loc['association_median_abs_difference_mm']:.3f} | {s.loc['association_mean_random_error_mm_hr']:.3f} |")
lines += ["","## Interpretation limits","","The contribution decomposition identifies which cells mathematically contribute to the selected partial correlation, but it does not establish why those cells behave that way. A high contribution can arise from residualized covariance rather than simply high rainfall, high randomError or high absolute difference. Terrain joins are nearest-grid lookups and Copernicus GLO-30 is a DSM. Governorate boundaries are nearest-centre assignments. The selected episodes are not climatologically representative, and the 0.1-degree cells are spatially dependent. IMERG randomError is an internal product estimate, not observed error; CHIRPS is not ground truth. No causal or accuracy claim follows.","","## Reproducibility","","- `src/analyze_chirps_imerg_north_governorate_cell_contributions.py`","- `outputs/reports/chirps_imerg_north_governorate_cell_contributions.csv`","- `outputs/reports/chirps_imerg_north_governorate_cell_contribution_summary.csv`","- `outputs/reports/chirps_imerg_north_governorate_top_contributing_cells.csv`","- `web/chirps-imerg-north-governorate-cell-contributions.png`","- `web/chirps-imerg-north-governorate-terrain-influence.png`","" ]
(DOC/"CHIRPS_IMERG_NORTH_GOVERNORATE_CELL_CONTRIBUTIONS.md").write_text("\n".join(lines),encoding="utf-8")
print("CELL CONTRIBUTION SUMMARY\n",allcells.groupby(["episode","governorate"]).agg(n_cells=("lon","size"),partial_rho=("contribution","sum"),top_decile_contribution=("contribution",lambda x:x.nlargest(max(1,int(np.ceil(len(x)*.1)))).sum())).to_string())
print("\nGROUP PROFILES\n",summ[summ.group.isin(["top_positive_decile","middle_80pct","bottom_decile"])].to_string(index=False))
print("\nTERRAIN ASSOCIATIONS\n",summ[summ.group.str.startswith("association_")][["episode","governorate","group","median_contribution"]].to_string(index=False))
