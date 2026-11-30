from pathlib import Path
from itertools import combinations
import numpy as np, pandas as pd, geopandas as gpd
from scipy.stats import rankdata
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs/reports"; DOC=ROOT/"docs"; WEB=ROOT/"web"
panel=pd.read_csv(OUT/"chirps_imerg_native_0p1deg_matched_panel.csv")
nearest=pd.read_csv(OUT/"chirps_imerg_full_syria_grid_region_assignments.csv")
adm=gpd.read_file(ROOT/"data/external/hdx_cod_ab_syr/syr_admin1.geojson").to_crs("EPSG:4326")
cells=panel[["lon","lat"]].drop_duplicates().reset_index(drop=True)
# Exact point-in-polygon assignment of native 0.1-degree cell centres.
points=gpd.GeoDataFrame(cells.copy(),geometry=gpd.points_from_xy(cells.lon,cells.lat),crs="EPSG:4326")
joined=gpd.sjoin(points,adm[["adm1_name","geometry"]],how="left",predicate="within")
if joined.index.duplicated().any(): raise RuntimeError("Overlapping ADM1 polygons produced duplicate point matches")
exact=joined["adm1_name"].reindex(cells.index)
# Explicitly check whether any centre lies exactly on a polygon boundary.
missing=exact.isna()
if missing.any():
 boundary_join=gpd.sjoin(points.loc[missing],adm[["adm1_name","geometry"]],how="left",predicate="covered_by")
 for idx,row in boundary_join.iterrows():
  if pd.notna(row.adm1_name): exact.loc[idx]=row.adm1_name
cells["exact_governorate"]=exact.to_numpy()
# Keep unassigned points visible; do not silently nearest-fill them.
near_dist,near_ix=cKDTree(nearest[["lon","lat"]].to_numpy()).query(cells[["lon","lat"]].to_numpy())
cells["nearest_governorate"]=nearest.iloc[near_ix].adm1_name.to_numpy()
cells["nearest_macro_region"]=nearest.iloc[near_ix].macro_region.to_numpy()
cells["label_changed"]=cells.exact_governorate.notna() & (cells.exact_governorate!=cells.nearest_governorate)
macro={"Al-Hasakeh":"Northern and northeastern interior","Aleppo":"Northern and northeastern interior","Ar-Raqqa":"Northern and northeastern interior","Deir-ez-Zor":"Northern and northeastern interior","Lattakia":"West/coastal/upland belt","Tartous":"West/coastal/upland belt","Idleb":"West/coastal/upland belt","Hama":"West/coastal/upland belt","Homs":"West/coastal/upland belt","As-Sweida":"South/Damascus","Dar'a":"South/Damascus","Quneitra":"South/Damascus","Damascus":"South/Damascus","Rural Damascus":"South/Damascus"}
cells["exact_macro_region"]=cells.exact_governorate.map(macro)
cellmap=cells[["lon","lat","exact_governorate","nearest_governorate","label_changed","exact_macro_region"]]
d=panel.merge(cellmap,on=["lon","lat"],validate="many_to_one")
d=d[d.exact_macro_region=="Northern and northeastern interior"].copy()
d["absolute_difference_mm"]=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d["relative_absolute_difference"]=d.absolute_difference_mm/((d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2+1)
EPISODES={"2002-03":["2002-10","2002-11","2002-12","2003-01","2003-02","2003-03","2003-04"],"2018-19":["2018-10","2018-11","2018-12","2019-01","2019-02","2019-03","2019-04"]}
GOVS=["Al-Hasakeh","Aleppo","Ar-Raqqa","Deir-ez-Zor"]
METRICS=["absolute_difference_mm","relative_absolute_difference"]; WIDTHS=[.25,.5,1.0]; N_BOOT=400

def partial(g,metric):
 x=rankdata(g.imerg_random_error_mm_hr.to_numpy()); y=rankdata(g[metric].to_numpy()); z=rankdata(np.log1p(g.imerg_native_0p1_mm.to_numpy()))
 m=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy(); X=np.column_stack([np.ones(len(g)),z,m])
 rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]; ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
 return float(np.corrcoef(rx,ry)[0,1])
rows=[]; draws=[]; block_counts=[]
for ep,months in EPISODES.items():
 base=d[d.month.isin(months)].copy()
 for gov in GOVS:
  g=base[base.exact_governorate==gov]
  for metric in METRICS: rows.append({"episode":ep,"governorate":gov,"metric":metric,"n_cells":g[["lon","lat"]].drop_duplicates().shape[0],"n_cell_months":len(g),"partial_rank_correlation":partial(g,metric)})
  for width in WIDTHS:
   b=g.copy(); b["block"]=np.floor(b.lon/width).astype(str)+"_"+np.floor(b.lat/width).astype(str)
   blocks=np.array(sorted(b.block.unique())); block_counts.append({"episode":ep,"governorate":gov,"block_width_deg":width,"n_spatial_blocks":len(blocks)})
   for metric in METRICS:
    rng=np.random.default_rng(20261130+int(width*1000)+GOVS.index(gov)*10000+list(EPISODES).index(ep)*100000+METRICS.index(metric)*1000000+17)
    vals=[]
    for rep in range(N_BOOT):
     chosen=rng.choice(blocks,size=len(blocks),replace=True)
     sample=pd.concat([b[b.block==block] for block in chosen],ignore_index=True)
     v=partial(sample,metric)
     if np.isfinite(v): vals.append(v)
    for rep,v in enumerate(vals): draws.append({"episode":ep,"governorate":gov,"metric":metric,"block_width_deg":width,"replicate":rep,"partial_rank_correlation":v})
point=pd.DataFrame(rows); draw=pd.DataFrame(draws); counts=pd.DataFrame(block_counts)
point.to_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_point_estimates.csv",index=False)
draw.to_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_bootstrap_draws.csv",index=False)
counts.to_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_block_counts.csv",index=False)
cellmap.to_csv(OUT/"chirps_imerg_native_cell_governorate_exact_vs_nearest.csv",index=False)
# Compare point estimates and intervals against nearest-centre assignment.
oldpoint=pd.read_csv(OUT/"chirps_imerg_north_governorate_bootstrap_point_estimates.csv")
oldint=pd.read_csv(OUT/"chirps_imerg_north_governorate_spatial_intervals.csv")
interval=[]
for key,g in draw.groupby(["episode","governorate","metric","block_width_deg"]):
 v=g.partial_rank_correlation.to_numpy(); interval.append({"episode":key[0],"governorate":key[1],"metric":key[2],"block_width_deg":key[3],"n_bootstrap":len(v),"point_estimate":point[(point.episode==key[0])&(point.governorate==key[1])&(point.metric==key[2])].partial_rank_correlation.iloc[0],"interval_95_low":np.quantile(v,.025),"interval_95_high":np.quantile(v,.975)})
interval=pd.DataFrame(interval); interval.to_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_intervals.csv",index=False)
comp=point.merge(oldpoint,on=["episode","governorate","metric"],suffixes=("_exact","_nearest"))
comp["delta_exact_minus_nearest"]=comp.partial_rank_correlation_exact-comp.partial_rank_correlation_nearest
comp.to_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_vs_nearest.csv",index=False)
contrasts=[]
for ep in EPISODES:
 for metric in METRICS:
  for width in WIDTHS:
   for a,b in combinations(GOVS,2):
    ga=draw[(draw.episode==ep)&(draw.metric==metric)&(draw.block_width_deg==width)&(draw.governorate==a)].sort_values("replicate")
    gb=draw[(draw.episode==ep)&(draw.metric==metric)&(draw.block_width_deg==width)&(draw.governorate==b)].sort_values("replicate")
    n=min(len(ga),len(gb)); delta=ga.partial_rank_correlation.to_numpy()[:n]-gb.partial_rank_correlation.to_numpy()[:n]
    pa=point[(point.episode==ep)&(point.governorate==a)&(point.metric==metric)].partial_rank_correlation.iloc[0]; pb=point[(point.episode==ep)&(point.governorate==b)&(point.metric==metric)].partial_rank_correlation.iloc[0]
    contrasts.append({"episode":ep,"metric":metric,"block_width_deg":width,"governorate_a":a,"governorate_b":b,"point_difference_a_minus_b":pa-pb,"n_bootstrap_pairs":n,"interval_95_low":np.quantile(delta,.025),"interval_95_high":np.quantile(delta,.975)})
contrasts=pd.DataFrame(contrasts); contrasts.to_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_pairwise_contrasts.csv",index=False)
# Compact plot comparing point estimates under exact polygon vs nearest centre.
fig,axs=plt.subplots(1,2,figsize=(13,6),sharey=True)
for ax,ep in zip(axs,EPISODES):
 a=comp[(comp.episode==ep)&(comp.metric=="absolute_difference_mm")].set_index("governorate").loc[GOVS]
 y=np.arange(len(GOVS)); ax.scatter(a.partial_rank_correlation_nearest,y,label="Nearest centre",marker="o"); ax.scatter(a.partial_rank_correlation_exact,y,label="Exact polygon",marker="s")
 for k,r in enumerate(a.itertuples()): ax.plot([r.partial_rank_correlation_nearest,r.partial_rank_correlation_exact],[k,k],color="grey",linewidth=.8)
 ax.axvline(0,color="black",linewidth=.8); ax.set_title(ep); ax.set_yticks(y,GOVS); ax.grid(axis="x",alpha=.2); ax.set_xlabel("Partial rank correlation"); ax.legend(fontsize=8)
fig.suptitle("Governorate estimates: exact ADM1 point-in-polygon versus nearest-centre assignment")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-north-governorate-exact-polygon-sensitivity.png",dpi=190,bbox_inches="tight"); plt.close(fig)
# Report.
changed=cellmap[cellmap.label_changed]
lines=["# Exact ADM1 polygon sensitivity of northern governorate diagnostics","","## Question and data","","The previous governorate analysis assigned native 0.1-degree IMERG cell centres to the nearest 0.05-degree CHIRPS cell centre carrying an ADM1 label. This analysis replaces that transfer with a direct point-in-polygon assignment using the project-held HDX/OCHA Syria COD-AB ADM1 GeoJSON (14 polygons, EPSG:4326). The analysis unit remains the native IMERG cell centre; it is not an area-weighted polygon intersection of the full 0.1-degree cell footprint.","","The same two selected seven-month episodes, precipitation-intensity adjustment, month fixed effects, and spatial block widths are retained. The same 400 block resamples per governorate/episode/metric/width are used. The episodes are selected and not climatologically representative.","","## Assignment audit","","| Measure | Count |"]
for label,val in [("Native IMERG cell centres",len(cellmap)),("Centres assigned by exact polygon",int(cellmap.exact_governorate.notna().sum())),("Unassigned centres",int(cellmap.exact_governorate.isna().sum())),("Changed label vs nearest-centre method",int(cellmap.label_changed.sum())),("Changed-label share",f"{cellmap.label_changed.mean()*100:.2f}%")]: lines.append(f"| {label} | {val} |")
lines += ["","## Governorate-specific estimate comparison","","| Episode | Governorate | Cells exact | Nearest-centre rho | Exact-polygon rho | Difference |","|---|---|---:|---:|---:|---:|"]
for r in comp[comp.metric=="absolute_difference_mm"].itertuples(index=False): lines.append(f"| {r.episode} | {r.governorate} | {r.n_cells_exact} | {r.partial_rank_correlation_nearest:.3f} | {r.partial_rank_correlation_exact:.3f} | {r.delta_exact_minus_nearest:+.3f} |")
lines += ["","## Exact-polygon spatial-block resampling intervals","","| Episode | Governorate | Block width | Point rho | 95% resampling range | Blocks |","|---|---|---:|---:|---:|---:|"]
for r in interval[interval.metric=="absolute_difference_mm"].itertuples(index=False):
 n=int(counts[(counts.episode==r.episode)&(counts.governorate==r.governorate)&(counts.block_width_deg==r.block_width_deg)].n_spatial_blocks.iloc[0]); lines.append(f"| {r.episode} | {r.governorate} | {r.block_width_deg:.2f} | {r.point_estimate:.3f} | {r.interval_95_low:.3f} to {r.interval_95_high:.3f} | {n} |")
lines += ["","## Interpretation","","If the point estimates and spatial-block patterns remain similar under exact ADM1 point-in-polygon assignment, the previous governorate findings are less likely to be an artefact of nearest-centre label transfer. Material shifts should be interpreted as boundary-assignment sensitivity, not new meteorological evidence. At 1-degree block width, small block counts remain a limitation. The test uses cell centres, not full cell-polygon intersection, and the selected 15 months remain a conditioned sample.","","IMERG randomError is an internal product estimate, not observed error; CHIRPS is not ground truth. No product accuracy, validation, causal or calibration claim follows.","","## Reproducibility","","- `src/analyze_chirps_imerg_north_governorate_exact_polygon_sensitivity.py`","- `outputs/reports/chirps_imerg_north_governorate_exact_polygon_vs_nearest.csv`","- `outputs/reports/chirps_imerg_north_governorate_exact_polygon_intervals.csv`","- `outputs/reports/chirps_imerg_north_governorate_exact_polygon_pairwise_contrasts.csv`","- `outputs/reports/chirps_imerg_native_cell_governorate_exact_vs_nearest.csv`","- `web/chirps-imerg-north-governorate-exact-polygon-sensitivity.png`","" ]
(DOC/"CHIRPS_IMERG_NORTH_GOVERNORATE_EXACT_POLYGON_SENSITIVITY.md").write_text("\n".join(lines),encoding="utf-8")
print("ASSIGNMENT AUDIT",len(cellmap),"unassigned",cellmap.exact_governorate.isna().sum(),"changed",cellmap.label_changed.sum(),"share",cellmap.label_changed.mean())
print("ESTIMATE COMPARISON\n",comp[comp.metric=="absolute_difference_mm"].to_string(index=False))
print("EXACT POLYGON INTERVALS\n",interval[interval.metric=="absolute_difference_mm"].to_string(index=False))
print("PAIRWISE\n",contrasts[(contrasts.metric=="absolute_difference_mm")&(contrasts.block_width_deg==.5)].to_string(index=False))
