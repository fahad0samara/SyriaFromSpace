from pathlib import Path
import numpy as np,pandas as pd,json,time
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.stats import rankdata
rng=np.random.default_rng(20261215)
root=Path('.'); w=root/'outputs/work/chirps_v3_rnl_rebuild_20261215'; out=w/'spatial_dependence_review_20261215';out.mkdir(parents=True,exist_ok=True)
# Load one value per CHIRPS cell for spatial autocorrelation diagnostics.
cells=pd.read_csv(w/'spatial_cellwise_temporal_ndvi_correlations.csv')
metrics=['wetday_spearman','wetday_partial_precip_rank','dryspell_spearman','dryspell_partial_precip_rank']
# Queen-neighbour approximation on the 0.05-degree grid; longitude adjusted by cos(latitude).
xy=np.column_stack([cells.longitude.to_numpy()*np.cos(np.deg2rad(cells.latitude.to_numpy())),cells.latitude.to_numpy()])
tree=cKDTree(xy); pairs=tree.query_pairs(r=0.0715,output_type='ndarray')
i=np.r_[pairs[:,0],pairs[:,1]];j=np.r_[pairs[:,1],pairs[:,0]]
W=coo_matrix((np.ones(len(i)),(i,j)),shape=(len(cells),len(cells))).tocsr(); W.setdiag(0);W.eliminate_zeros(); S0=float(W.sum())
def moran(x):
 x=np.asarray(x,float); ok=np.isfinite(x); x=x[ok]; idx=np.flatnonzero(ok); ww=W[idx,:][:,idx]; z=x-x.mean(); den=float(z@z); obs=float((len(x)/ww.sum())*(z@(ww@z))/den)
 # permutation test with fixed neighbour graph
 ge=0; vals=np.empty(999)
 for k in range(len(vals)):
  zp=rng.permutation(z); vals[k]=(len(x)/ww.sum())*(zp@(ww@zp))/den
  if abs(vals[k])>=abs(obs):ge+=1
 return {'n_cells':len(x),'moran_i':obs,'permutation_p_two_sided':(ge+1)/(len(vals)+1),'permutations':len(vals),'mean_degree':float(np.mean(np.diff(ww.indptr)))}
moran_rows=[]
for m in metrics:
 r=moran(cells[m].to_numpy());r['metric']=m;moran_rows.append(r)
pd.DataFrame(moran_rows).to_csv(out/'cellwise_moran_autocorrelation.csv',index=False,float_format='%.8f')
# Spatial block aggregation of cell-season observations; area-weighted means.
cols=['season','cell_id','longitude','latitude','cell_area_weight','season_precip_mm','wet_day_frequency_pct','event_count','longest_dry_spell_days','top_event_share_season_pct','mean_event_duration_days','mean_ndvi']
panel=pd.read_csv(w/'spatial_rainfall_ndvi_cell_panel.csv',usecols=cols+['configuration','class_code'])
panel=panel[(panel.configuration=='t1_consecutive')&(panel.class_code==0)&panel.mean_ndvi.notna()].copy()
metrics_panel=['wet_day_frequency_pct','event_count','longest_dry_spell_days','top_event_share_season_pct','mean_event_duration_days']
fe_rows=[]
def residual(v,bc,sc):
 r=rankdata(np.asarray(v,float)); r-=r.mean()
 for _ in range(100):
  old=r.copy()
  for code in (bc,sc):
   sums=np.bincount(code,weights=r); counts=np.bincount(code);r-= (sums/np.maximum(counts,1))[code]
  if np.max(np.abs(r-old))<1e-9:break
 return r
def assoc(z,m,control):
 x=residual(z[m].to_numpy(),z._bc,z._sc); y=residual(z.mean_ndvi.to_numpy(),z._bc,z._sc)
 if control:
  p=residual(z.season_precip_mm.to_numpy(),z._bc,z._sc); A=np.column_stack([np.ones(len(p)),p]);x-=A@np.linalg.lstsq(A,x,rcond=None)[0];y-=A@np.linalg.lstsq(A,y,rcond=None)[0]
 return float(np.corrcoef(x,y)[0,1])
for size in [.25,.5,1.0,1.5]:
 d=panel.copy();d['block']=np.floor(d.longitude/size).astype(int).astype(str)+'_'+np.floor(d.latitude/size).astype(int).astype(str)
 # aggregate with cell-area weights for every variable
 vars_=metrics_panel+['season_precip_mm','mean_ndvi']; g=d.groupby(['season','block'],sort=False)
 ag=g.apply(lambda q: pd.Series({c:np.average(q[c],weights=q.cell_area_weight) for c in vars_}),include_groups=False).reset_index()
 ag=ag.dropna(subset=['mean_ndvi','season_precip_mm'])
 ag['_bc'],_=pd.factorize(ag.block,sort=True);ag['_sc'],_=pd.factorize(ag.season,sort=True)
 for m in metrics_panel:
  for control in [False,True]:
   fe_rows.append({'block_size_degrees':size,'metric':m,'control_season_precip':control,'block_season_rows':len(ag),'unique_blocks':ag.block.nunique(),'seasons':ag.season.nunique(),'partial_rank_rho_two_way_fe':assoc(ag,m,control)})
 print('BLOCK_DONE',size,'rows',len(ag),'blocks',ag.block.nunique(),flush=True)
pd.DataFrame(fe_rows).to_csv(out/'spatial_block_fixed_effects_sensitivity.csv',index=False,float_format='%.8f')
summary={'status':'COMPLETED_ISOLATED_SPATIAL_DEPENDENCE_DIAGNOSTICS','neighbourhood':'Queen-like adjacency within 0.0715 degrees after longitude*cos(latitude) adjustment on 0.05-degree grid','moran_permutations':999,'seed':20261215,'moran_results':moran_rows,'block_sizes_degrees':[.25,.5,1.,1.5],'block_aggregation':'Area-weighted cell-season means; two-way fixed effects for spatial block and season; rank-transformed metrics; optional control for season precipitation.','panel_rows':int(len(panel)),'panel_cells':int(panel.cell_id.nunique()),'panel_seasons':int(panel.season.nunique()),'limitations':['Moran tests describe spatial clustering of cellwise coefficients; they do not by themselves correct inferential uncertainty in the original panel.','Permutation p-values are global randomization tests, not spatially constrained permutations.','Block fixed-effects estimates are sensitivity analyses with changing spatial support and ecological aggregation; they are not replacements for cell-level effects.','No causal inference; temporal dependence and local gauge validation remain unresolved.'],'production_outputs_modified':False}
(out/'spatial_dependence_diagnostics.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('MORAN',pd.DataFrame(moran_rows).to_string(index=False));print('BLOCKS',pd.DataFrame(fe_rows).to_string(index=False))
