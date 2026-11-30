from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import box
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs/reports"; DOC=ROOT/"docs"; WEB=ROOT/"web"
panel=pd.read_csv(OUT/"chirps_imerg_native_0p1deg_matched_panel.csv")
centres=panel[["lon","lat"]].drop_duplicates().reset_index(drop=True)
adm=gpd.read_file(ROOT/"data/external/hdx_cod_ab_syr/syr_admin1.geojson").to_crs("EPSG:6933")
# Native grid is nominal 0.1 degree; represent each cell by its full square footprint.
grid=gpd.GeoDataFrame(centres.copy(),geometry=[box(x-.05,y-.05,x+.05,y+.05) for x,y in zip(centres.lon,centres.lat)],crs="EPSG:4326").to_crs("EPSG:6933")
# Intersect only candidate ADM1 polygons, then calculate area fractions in equal-area projection.
candidates=gpd.sjoin(grid,adm[["adm1_name","geometry"]],how="inner",predicate="intersects")
fractions=[]
for r in candidates.itertuples():
 cellgeom=grid.geometry.iloc[r.Index]; poly=adm.geometry.loc[r.index_right]
 area=cellgeom.intersection(poly).area
 if area>0: fractions.append({"lon":r.lon,"lat":r.lat,"governorate":adm.loc[r.index_right,"adm1_name"],"intersection_area_km2":area/1e6,"cell_area_km2":cellgeom.area/1e6,"area_fraction":area/cellgeom.area})
frac=pd.DataFrame(fractions)
frac.to_csv(OUT/"chirps_imerg_native_cell_adm1_area_fractions.csv",index=False)
# Summarize full-cell support and boundary crossings.
fs=frac.groupby("governorate").agg(n_cells_intersecting=("area_fraction","size"),sum_fraction=("area_fraction","sum"),median_fraction=("area_fraction","median"),minimum_fraction=("area_fraction","min"),maximum_fraction=("area_fraction","max")).reset_index()
fs.to_csv(OUT/"chirps_imerg_native_adm1_area_fraction_summary.csv",index=False)
# Weighted midranks, handling ties by the midpoint of their cumulative weight.
def weighted_rank(x,w):
 x=np.asarray(x,float); w=np.asarray(w,float); order=np.argsort(x,kind="mergesort"); xs=x[order]; ws=w[order]; out=np.empty(len(x),float)
 starts=np.r_[0,np.flatnonzero(xs[1:]!=xs[:-1])+1]; ends=np.r_[starts[1:],len(xs)]
 cumulative=0.0
 for a,b in zip(starts,ends):
  group=float(ws[a:b].sum()); rank=cumulative+group/2; out[order[a:b]]=rank; cumulative+=group
 return out/(w.sum())
def weighted_partial(g):
 w=g.area_fraction.to_numpy(); x=weighted_rank(g.imerg_random_error_mm_hr.to_numpy(),w); y=weighted_rank(g.absolute_difference_mm.to_numpy(),w); z=weighted_rank(np.log1p(g.imerg_native_0p1_mm.to_numpy()),w)
 months=pd.get_dummies(g.month,drop_first=True,dtype=float).to_numpy(); X=np.column_stack([np.ones(len(g)),z,months]); sw=np.sqrt(w)
 beta=np.linalg.lstsq(X*sw[:,None],x*sw,rcond=None)[0]; rx=x-X@beta
 beta=np.linalg.lstsq(X*sw[:,None],y*sw,rcond=None)[0]; ry=y-X@beta
 return float(np.sum(w*rx*ry)/np.sqrt(np.sum(w*rx**2)*np.sum(w*ry**2)))
EPISODES={"2002-03":["2002-10","2002-11","2002-12","2003-01","2003-02","2003-03","2003-04"],"2018-19":["2018-10","2018-11","2018-12","2019-01","2019-02","2019-03","2019-04"]}
GOVS=["Al-Hasakeh","Aleppo","Ar-Raqqa","Deir-ez-Zor"]; WIDTHS=[.25,.5,1.0]; N_BOOT=200
# Repeat cell-month observations for each polygon fraction; shared boundary cells enter both governorates with fractional weights.
d=panel.merge(frac,on=["lon","lat"],how="inner",validate="many_to_many")
d["absolute_difference_mm"]=(d.chirps_native_0p1_mm-d.imerg_native_0p1_mm).abs()
d["relative_absolute_difference"]=d.absolute_difference_mm/((d.chirps_native_0p1_mm+d.imerg_native_0p1_mm)/2+1)
point=[]; draws=[]; blocks=[]
for ep,months in EPISODES.items():
 base=d[d.month.isin(months)].copy()
 for gov in GOVS:
  g=base[base.governorate==gov].copy()
  point.append({"episode":ep,"governorate":gov,"n_cells_intersecting":g[["lon","lat"]].drop_duplicates().shape[0],"n_cell_months":len(g),"sum_area_fraction":g.drop_duplicates(["lon","lat"]).area_fraction.sum(),"partial_weighted_rank_correlation":weighted_partial(g)})
  for width in WIDTHS:
   b=g.copy(); b["block"]=np.floor(b.lon/width).astype(str)+"_"+np.floor(b.lat/width).astype(str)
   unique=b[["lon","lat","block"]].drop_duplicates(); bs=np.array(sorted(unique.block.unique())); blocks.append({"episode":ep,"governorate":gov,"block_width_deg":width,"n_spatial_blocks":len(bs)})
   rng=np.random.default_rng(20261130+int(width*1000)+GOVS.index(gov)*10000+list(EPISODES).index(ep)*100000+17)
   for rep in range(N_BOOT):
    chosen=rng.choice(bs,size=len(bs),replace=True); sample=pd.concat([b[b.block==q] for q in chosen],ignore_index=True)
    v=weighted_partial(sample)
    if np.isfinite(v): draws.append({"episode":ep,"governorate":gov,"block_width_deg":width,"replicate":rep,"partial_weighted_rank_correlation":v})
point=pd.DataFrame(point); draws=pd.DataFrame(draws); blocks=pd.DataFrame(blocks)
point.to_csv(OUT/"chirps_imerg_north_governorate_fractional_area_point_estimates.csv",index=False)
draws.to_csv(OUT/"chirps_imerg_north_governorate_fractional_area_bootstrap_draws.csv",index=False)
blocks.to_csv(OUT/"chirps_imerg_north_governorate_fractional_area_block_counts.csv",index=False)
interval=[]
for key,g in draws.groupby(["episode","governorate","block_width_deg"]):
 v=g.partial_weighted_rank_correlation.to_numpy(); p=point[(point.episode==key[0])&(point.governorate==key[1])].partial_weighted_rank_correlation.iloc[0]
 interval.append({"episode":key[0],"governorate":key[1],"block_width_deg":key[2],"n_bootstrap":len(v),"point_estimate":p,"interval_95_low":np.quantile(v,.025),"interval_95_high":np.quantile(v,.975)})
interval=pd.DataFrame(interval); interval.to_csv(OUT/"chirps_imerg_north_governorate_fractional_area_intervals.csv",index=False)
# Compare exact-centre unweighted estimates with full-footprint area-weighted estimates.
exact=pd.read_csv(OUT/"chirps_imerg_north_governorate_exact_polygon_point_estimates.csv")
comp=point.merge(exact[exact.metric=="absolute_difference_mm"][["episode","governorate","n_cells","partial_rank_correlation"]],on=["episode","governorate"],how="left")
comp.rename(columns={"n_cells":"n_exact_centre_cells","partial_rank_correlation":"exact_centre_unweighted_rho"},inplace=True)
comp["delta_fractional_minus_centre"]=comp.partial_weighted_rank_correlation-comp.exact_centre_unweighted_rho
comp.to_csv(OUT/"chirps_imerg_north_governorate_fractional_vs_centre.csv",index=False)
# Pairwise differences with spatial-block resampling; independent governorate draws.
pairs=[]
for ep in EPISODES:
 for width in WIDTHS:
  for i,a in enumerate(GOVS):
   for b in GOVS[i+1:]:
    ga=draws[(draws.episode==ep)&(draws.governorate==a)&(draws.block_width_deg==width)].sort_values("replicate")
    gb=draws[(draws.episode==ep)&(draws.governorate==b)&(draws.block_width_deg==width)].sort_values("replicate")
    n=min(len(ga),len(gb)); delta=ga.partial_weighted_rank_correlation.to_numpy()[:n]-gb.partial_weighted_rank_correlation.to_numpy()[:n]
    pa=point[(point.episode==ep)&(point.governorate==a)].partial_weighted_rank_correlation.iloc[0]; pb=point[(point.episode==ep)&(point.governorate==b)].partial_weighted_rank_correlation.iloc[0]
    pairs.append({"episode":ep,"block_width_deg":width,"governorate_a":a,"governorate_b":b,"point_difference_a_minus_b":pa-pb,"interval_95_low":np.quantile(delta,.025),"interval_95_high":np.quantile(delta,.975)})
pairs=pd.DataFrame(pairs); pairs.to_csv(OUT/"chirps_imerg_north_governorate_fractional_area_pairwise.csv",index=False)
# Figure: compare exact-centre and fractional-area estimates.
fig,axs=plt.subplots(1,2,figsize=(13,6),sharey=True)
for ax,ep in zip(axs,EPISODES):
 s=comp[comp.episode==ep].set_index("governorate").loc[GOVS]; y=np.arange(len(GOVS))
 ax.scatter(s.exact_centre_unweighted_rho,y,label="Centre-in-polygon",marker="o"); ax.scatter(s.partial_weighted_rank_correlation,y,label="Fractional cell area",marker="s")
 for k,r in enumerate(s.itertuples()): ax.plot([r.exact_centre_unweighted_rho,r.partial_weighted_rank_correlation],[k,k],color="grey",linewidth=.8)
 ax.axvline(0,color="black",linewidth=.8); ax.set_title(ep); ax.set_yticks(y,GOVS); ax.set_xlabel("Partial rank association"); ax.grid(axis="x",alpha=.2); ax.legend(fontsize=8)
fig.suptitle("Governorate estimates: centre assignment vs fractional full-cell area weighting")
fig.tight_layout(); fig.savefig(WEB/"chirps-imerg-north-governorate-fractional-area-sensitivity.png",dpi=190,bbox_inches="tight"); plt.close(fig)
# Report.
lines=["# Fractional native-cell area sensitivity of northern governorate diagnostics","","## Question and spatial support","","Exact point-in-polygon assignment classifies a native IMERG cell by its centre, but a 0.1-degree cell can straddle an ADM1 boundary. This analysis constructs the full nominal 0.1-degree cell footprint (centre +/- 0.05 degrees in longitude and latitude), projects the cell and HDX/OCHA ADM1 polygons to equal-area EPSG:6933, and calculates each cell's fractional intersection area with each governorate. A boundary cell may contribute fractionally to more than one governorate. This is not a claim that the satellite product itself has sharp administrative boundaries; it is a spatial allocation sensitivity test.","","The weighted partial rank association uses area fractions as observation weights. Weighted midranks are computed with tied values receiving the midpoint of their cumulative weight. Weighted least squares residualizes randomError and absolute disagreement against ranked log(1 + IMERG monthly precipitation) and month fixed effects; the weighted correlation of residuals is reported. The same two selected seven-month episodes are retained. Two hundred spatial-block resamples are used per governorate/episode/block width (0.25, 0.5 and 1 degree); ranges are exploratory sensitivity summaries, not formal confidence intervals.","","## Cell-footprint allocation summary","","| Governorate | Intersecting native cells | Sum of cell fractions | Median cell fraction | Minimum fraction | Maximum fraction |","|---|---:|---:|---:|---:|---:|"]
cell_totals=frac.groupby(["lon","lat"]).area_fraction.sum()
lines += ["","## Cell-footprint allocation audit","","| Measure | Value |","|---|---:|",f"| Native cells with at least one ADM1 intersection | {len(cell_totals)} |",f"| Fully covered by Syrian ADM1 polygons (fraction sum >= 0.999999) | {int(np.isclose(cell_totals,1.0,atol=1e-6).sum())} |",f"| Partly clipped by national boundary | {int((cell_totals<0.999999).sum())} |",f"| Minimum total ADM1 fraction for a native cell | {cell_totals.min():.3f} |",f"| Median total ADM1 fraction | {cell_totals.median():.3f} |"]
for r in fs[fs.governorate.isin(GOVS)].itertuples(index=False): lines.append(f"| {r.governorate} | {r.n_cells_intersecting} | {r.sum_fraction:.2f} | {r.median_fraction:.3f} | {r.minimum_fraction:.3f} | {r.maximum_fraction:.3f} |")
lines += ["","## Centre assignment versus fractional-area estimates","","| Episode | Governorate | Centre cells | Fractional intersecting cells | Centre rho | Fractional weighted rho | Difference |","|---|---|---:|---:|---:|---:|---:|"]
for r in comp.itertuples(index=False): lines.append(f"| {r.episode} | {r.governorate} | {r.n_exact_centre_cells} | {r.n_cells_intersecting} | {r.exact_centre_unweighted_rho:.3f} | {r.partial_weighted_rank_correlation:.3f} | {r.delta_fractional_minus_centre:+.3f} |")
lines += ["","## Fractional-area spatial-block resampling","","| Episode | Governorate | Block width | Weighted rho | 95% resampling range | Blocks |","|---|---|---:|---:|---:|---:|"]
for r in interval.itertuples(index=False):
 n=int(blocks[(blocks.episode==r.episode)&(blocks.governorate==r.governorate)&(blocks.block_width_deg==r.block_width_deg)].n_spatial_blocks.iloc[0]); lines.append(f"| {r.episode} | {r.governorate} | {r.block_width_deg:.2f} | {r.point_estimate:.3f} | {r.interval_95_low:.3f} to {r.interval_95_high:.3f} | {n} |")
lines += ["","## Pairwise contrasts under fractional-area weighting","","A minus B; 95% ranges from independent governorate-specific block resamples.","","| Episode | Block width | A | B | Point difference | 95% resampling range |","|---|---:|---|---|---:|---:|"]
for r in pairs.itertuples(index=False): lines.append(f"| {r.episode} | {r.block_width_deg:.2f} | {r.governorate_a} | {r.governorate_b} | {r.point_difference_a_minus_b:+.3f} | {r.interval_95_low:.3f} to {r.interval_95_high:.3f} |")
lines += ["","## Limitations","","The 0.1-degree footprints are nominal square geographic cells, not a reconstruction of the satellite retrieval's exact effective footprint. The EPSG:6933 overlay allocates geometric area, not population, rainfall or observation confidence. The 15 selected months are not climatologically representative; spatial blocks can be sparse at 1 degree. IMERG randomError is an internal estimate, not observed error, and CHIRPS is not ground truth. These results are descriptive allocation sensitivity, not product validation, causal evidence or calibration.","","## Reproducibility","","- `src/analyze_chirps_imerg_north_governorate_fractional_cell_overlap.py`","- `outputs/reports/chirps_imerg_native_cell_adm1_area_fractions.csv`","- `outputs/reports/chirps_imerg_north_governorate_fractional_area_point_estimates.csv`","- `outputs/reports/chirps_imerg_north_governorate_fractional_area_intervals.csv`","- `outputs/reports/chirps_imerg_north_governorate_fractional_vs_centre.csv`","- `outputs/reports/chirps_imerg_north_governorate_fractional_area_pairwise.csv`","- `web/chirps-imerg-north-governorate-fractional-area-sensitivity.png`","" ]
(DOC/"CHIRPS_IMERG_NORTH_GOVERNORATE_FRACTIONAL_AREA_SENSITIVITY.md").write_text("\n".join(lines),encoding="utf-8")
print("AREA FRACTION SUMMARY\n",fs[fs.governorate.isin(GOVS)].to_string(index=False))
print("POINT COMPARISON\n",comp.to_string(index=False))
print("BLOCK INTERVALS\n",interval.to_string(index=False))
print("PAIRWISE ALEPPO-DEIR 2018-19\n",pairs[(pairs.episode=="2018-19")&(pairs.governorate_a=="Aleppo")&(pairs.governorate_b=="Deir-ez-Zor")].to_string(index=False))
