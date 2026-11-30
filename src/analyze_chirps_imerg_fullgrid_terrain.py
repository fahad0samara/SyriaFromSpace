"""Full-Syria Copernicus terrain stratification of the 15-month CHIRPS?IMERG panel."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import rankdata, spearmanr
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'outputs'/'reports'; W=ROOT/'web'
panel=pd.read_csv(R/'chirps_imerg_spatial_comparison_15months_full_syria.csv')
terrain=pd.read_csv(R/'chirps_syria_grid_copernicus_terrain.csv')
keys=['lon','lat']
if len(terrain)!=7428 or terrain.duplicated(keys).any(): raise RuntimeError('Expected exactly 7,428 unique terrain cells')
if terrain[['elevation_m','slope_horn_3x3_deg']].isna().any().any(): raise RuntimeError('Terrain fields contain missing values')
if panel.month.nunique()!=15: raise RuntimeError('Expected 15 selected months')
matched=panel.merge(terrain,on=keys,how='inner',validate='many_to_one')
if len(matched)!=111420: raise RuntimeError(f'Expected 111,420 cell-month pairs, got {len(matched)}')
cell=matched.groupby(keys+['elevation_m','slope_horn_3x3_deg','tri_riley_3x3_m','local_roughness_sd_3x3_m','tpi_3x3_m'],as_index=False).agg(
 chirps_max_mm=('chirps_mm','max'), imerg_max_mm=('imerg_mm','max'),
 median_monthly_difference_mm=('difference_mm','median'), median_monthly_ratio=('ratio','median'),
 mean_monthly_difference_mm=('difference_mm','mean'), n_months=('month','nunique'))
cell['max_difference_mm']=cell.chirps_max_mm-cell.imerg_max_mm
cell['max_ratio']=np.divide(cell.chirps_max_mm,cell.imerg_max_mm,out=np.full(len(cell),np.nan),where=cell.imerg_max_mm.to_numpy()>0)
if not (cell.n_months==15).all(): raise RuntimeError('Some grid cells lack one or more selected months')

# Terrain quintiles are calculated over the complete Syria grid, separately for each metric.
strata=[]; edges=[]
for var,label in [('elevation_m','Elevation'),('slope_horn_3x3_deg','Slope'),('tri_riley_3x3_m','Terrain ruggedness (TRI)')]:
 q,bins=pd.qcut(cell[var],5,labels=False,retbins=True,duplicates='drop'); cell[var+'_quintile']=q+1
 for i in range(len(bins)-1): edges.append({'terrain_metric':label,'quintile':i+1,'lower_edge':bins[i],'upper_edge':bins[i+1]})
 for b,d in cell.groupby(var+'_quintile',observed=True):
  strata.append({'terrain_metric':label,'quintile':int(b),'cells':len(d),'terrain_median':d[var].median(),
   'CHIRPS_max_median_mm':d.chirps_max_mm.median(),'IMERG_max_median_mm':d.imerg_max_mm.median(),
   'max_difference_median_mm':d.max_difference_mm.median(),'max_ratio_median':d.max_ratio.median(),
   'median_monthly_difference_mm':d.median_monthly_difference_mm.median(),
   'fraction_CHIRPS_max_gt_IMERG_max':(d.max_difference_mm>0).mean()})

thresholds=[]
for t in [200,250,300,350,400,500]:
 a=cell.chirps_max_mm>=t; b=cell.imerg_max_mm>=t
 thresholds.append({'threshold_mm':t,'CHIRPS_cells':int(a.sum()),'IMERG_cells':int(b.sum()),'shared_cells':int((a&b).sum()),
  'union_cells':int((a|b).sum()),'Jaccard':float((a&b).sum()/(a|b).sum()) if (a|b).sum() else np.nan,
  'CHIRPS_only':int((a&~b).sum()),'IMERG_only':int((b&~a).sum()),'neither':int((~a&~b).sum())})

# Bivariate and partial rank associations. Partial rank controls broad spatial/elevation gradients.
def partial_spearman(d,metric):
 X=np.column_stack([np.ones(len(d)),rankdata(d.elevation_m),rankdata(d.lon),rankdata(d.lat)])
 x=rankdata(d.slope_horn_3x3_deg); y=rankdata(d[metric])
 rx=x-X@np.linalg.lstsq(X,x,rcond=None)[0]; ry=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
 return float(np.corrcoef(rx,ry)[0,1])
metrics=['max_difference_mm','max_ratio','median_monthly_difference_mm','median_monthly_ratio']
assoc=[]
for metric in metrics:
 d=cell[[metric,'slope_horn_3x3_deg','elevation_m','lon','lat']].replace([np.inf,-np.inf],np.nan).dropna()
 for var in ['elevation_m','slope_horn_3x3_deg','tri_riley_3x3_m','local_roughness_sd_3x3_m','tpi_3x3_m']:
  rho,_=spearmanr(cell[var],cell[metric],nan_policy='omit')
  assoc.append({'response':metric,'terrain_metric':var,'n_cells':int(cell[[var,metric]].dropna().shape[0]),'spearman_rho':float(rho)})
 if metric in ['max_difference_mm','max_ratio','median_monthly_difference_mm','median_monthly_ratio']:
  assoc.append({'response':metric,'terrain_metric':'slope_partial_rank_control_elevation_lon_lat','n_cells':len(d),'spearman_rho':partial_spearman(d,metric)})

# Spatial block bootstrap: resample geographic blocks, never individual cells.
boot=[]; rng=np.random.default_rng(20261129)
for width in [0.25,0.5,1.0]:
 d=cell.copy(); d['block']=np.floor(d.lon/width).astype(str)+'_'+np.floor(d.lat/width).astype(str)
 block_ids=d.block.unique(); block_groups={b:g for b,g in d.groupby('block')}
 for metric in ['max_difference_mm','max_ratio']:
  vals=[]; pvals=[]
  for rep in range(250):
   chosen=rng.choice(block_ids,size=len(block_ids),replace=True)
   sample=pd.concat([block_groups[b] for b in chosen],ignore_index=True)
   if len(sample)<100: continue
   rho,_=spearmanr(sample.slope_horn_3x3_deg,sample[metric],nan_policy='omit')
   vals.append(float(rho))
   pvals.append(partial_spearman(sample,metric))
  boot.append({'block_width_deg':width,'n_blocks':len(block_ids),'response':metric,
   'observed_spearman':float(spearmanr(d.slope_horn_3x3_deg,d[metric],nan_policy='omit').statistic),
   'observed_partial_spearman':partial_spearman(d,metric),
   'bootstrap_median':float(np.median(vals)),'bootstrap_2_5pct':float(np.quantile(vals,.025)),
   'bootstrap_97_5pct':float(np.quantile(vals,.975)),
   'partial_bootstrap_median':float(np.median(pvals)),
   'partial_bootstrap_2_5pct':float(np.quantile(pvals,.025)),
   'partial_bootstrap_97_5pct':float(np.quantile(pvals,.975)),
   'positive_share':float(np.mean(np.array(vals)>0)),'n_bootstrap':len(vals),'seed':20261129,
   'method':'resample geographic blocks with replacement; partial Spearman residualises ranked slope and response against ranked elevation, longitude, latitude'})

cell.to_csv(R/'chirps_imerg_fullgrid_terrain_cell_metrics.csv',index=False)
pd.DataFrame(strata).to_csv(R/'chirps_imerg_fullgrid_terrain_quintile_summary.csv',index=False)
pd.DataFrame(edges).to_csv(R/'chirps_imerg_fullgrid_terrain_quintile_edges.csv',index=False)
pd.DataFrame(thresholds).to_csv(R/'chirps_imerg_fullgrid_terrain_threshold_overlap.csv',index=False)
pd.DataFrame(assoc).to_csv(R/'chirps_imerg_fullgrid_terrain_associations.csv',index=False)
pd.DataFrame(boot).to_csv(R/'chirps_imerg_fullgrid_terrain_spatial_block_bootstrap.csv',index=False)

fig,axes=plt.subplots(1,2,figsize=(12,4.8))
axes[0].scatter(cell.slope_horn_3x3_deg,cell.max_difference_mm,s=5,alpha=.22)
axes[0].set_xlabel('Copernicus GLO-30 slope (degrees)'); axes[0].set_ylabel('Cell maximum: CHIRPS ? IMERG (mm)')
axes[0].set_title('Full-grid cell maximum difference')
q=pd.DataFrame(strata); q=q[q.terrain_metric=='Elevation']
axes[1].plot(q.quintile,q.max_difference_median_mm,marker='o',label='Elevation quintile')
q2=pd.DataFrame(strata); q2=q2[q2.terrain_metric=='Slope']
axes[1].plot(q2.quintile,q2.max_difference_median_mm,marker='s',label='Slope quintile')
axes[1].axhline(0,linewidth=.8); axes[1].set_xlabel('Quintile (1 = lowest; 5 = highest)')
axes[1].set_ylabel('Median cell-maximum difference (mm)'); axes[1].set_title('Terrain-stratified median difference'); axes[1].legend(frameon=False)
fig.suptitle('CHIRPS?IMERG terrain comparison | Full Syria 0.05? grid',fontsize=12); fig.tight_layout()
fig.savefig(W/'chirps-imerg-fullgrid-terrain.png',dpi=220,bbox_inches='tight')

print('COVERAGE cells',len(cell),'pairs',len(matched),'months',matched.month.nunique(),
 'elevation',cell.elevation_m.min(),cell.elevation_m.max(),'slope',cell.slope_horn_3x3_deg.min(),cell.slope_horn_3x3_deg.max(),flush=True)
print('THRESHOLDS\n',pd.DataFrame(thresholds).to_string(index=False),flush=True)
print('ASSOCIATIONS\n',pd.DataFrame(assoc).to_string(index=False),flush=True)
print('SPATIAL BLOCK BOOTSTRAP\n',pd.DataFrame(boot).to_string(index=False),flush=True)
