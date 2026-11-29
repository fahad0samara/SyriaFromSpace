from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from scipy.stats import pearsonr, spearmanr

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'outputs/reports'; FIG=ROOT/'outputs/figures'
ADMIN=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
SOURCE=R/'chirps_imerg_spatial_comparison_15months_full_syria.csv'
SEED=20261129; N_BOOT=10000
REGION_MAP={
 'Western coastal and upland belt':['Lattakia','Tartous','Idleb','Hama','Homs'],
 'Northern and northeastern interior':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],
 'Southern highlands and Damascus basin':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
PERIODS={
 '2002-03 wet-season episode':['2002-10','2002-11','2002-12','2003-01','2003-02','2003-03','2003-04'],
 'December 2012 event':['2012-12'],
 '2018-19 wet-season episode':['2018-10','2018-11','2018-12','2019-01','2019-02','2019-03','2019-04']}

def weighted_median(values,weights):
 values=np.asarray(values,float); weights=np.asarray(weights,float)
 ok=np.isfinite(values)&np.isfinite(weights)&(weights>0)
 if not ok.any(): return np.nan
 v=values[ok]; w=weights[ok]; order=np.argsort(v); v=v[order]; w=w[order]
 return float(v[np.searchsorted(np.cumsum(w),w.sum()/2,side='left')])

def weighted_mean(values,weights):
 v=np.asarray(values,float); w=np.asarray(weights,float); ok=np.isfinite(v)&np.isfinite(w)&(w>0)
 return float(np.average(v[ok],weights=w[ok])) if ok.any() else np.nan

def main():
 d=pd.read_csv(SOURCE)
 assert len(d)==111420 and d.month.nunique()==15 and d[['lon','lat']].drop_duplicates().shape[0]==7428
 cells=d[['lon','lat','ever_chirps_ge500','recurrence_count']].drop_duplicates(['lon','lat']).copy()
 admin=gpd.read_file(ADMIN)[['adm1_name','geometry']].to_crs('EPSG:4326')
 reverse={n:r for r,ns in REGION_MAP.items() for n in ns}
 assert set(admin.adm1_name)==set(reverse)
 pts=gpd.GeoDataFrame(cells,geometry=gpd.points_from_xy(cells.lon,cells.lat),crs='EPSG:4326')
 joined=gpd.sjoin(pts,admin,how='left',predicate='within')
 if len(joined)!=len(cells) or joined.adm1_name.isna().any() or joined.groupby(['lon','lat']).size().max()!=1: raise RuntimeError('Grid cell-to-admin assignment is not one-to-one and complete')
 joined['macro_region']=joined.adm1_name.map(reverse)
 if joined.macro_region.isna().any(): raise RuntimeError('Unmapped ADM1')
 joined['area_weight_coslat']=np.cos(np.deg2rad(joined.lat))
 joined.drop(columns=['geometry','index_right'],errors='ignore').to_csv(R/'chirps_imerg_full_syria_grid_region_assignments.csv',index=False)
 d=d.merge(joined[['lon','lat','adm1_name','macro_region','area_weight_coslat']],on=['lon','lat'],how='left',validate='many_to_one')
 if d.macro_region.isna().any(): raise RuntimeError('Unassigned panel cells')
 d['event_period']=d.month.map({m:p for p,ms in PERIODS.items() for m in ms})
 d['ratio']=d.chirps_mm/d.imerg_mm.replace(0,np.nan)
 d['difference_mm']=d.chirps_mm-d.imerg_mm
 d.to_csv(R/'chirps_imerg_full_syria_regional_15month_panel.csv',index=False)
 # Grid-level summary: one temporal median per cell, with equal-cell and approximate area weighting.
 cell_rows=[]
 for (reg,lon,lat),g in d.groupby(['macro_region','lon','lat'],sort=False):
  cell_rows.append({'macro_region':reg,'lon':lon,'lat':lat,'adm1_name':g.adm1_name.iloc[0],'ever_chirps_ge500':bool(g.ever_chirps_ge500.iloc[0]),'recurrence_count':int(g.recurrence_count.iloc[0]),'n_months':g.month.nunique(),'median_ratio':g.ratio.median(),'median_difference_mm':g.difference_mm.median(),'median_chirps_mm':g.chirps_mm.median(),'median_imerg_mm':g.imerg_mm.median(),'area_weight_coslat':g.area_weight_coslat.iloc[0]})
 cell=pd.DataFrame(cell_rows); cell.to_csv(R/'chirps_imerg_full_syria_regional_cell_summary.csv',index=False)
 region_rows=[]
 for reg,g in cell.groupby('macro_region',sort=False):
  w=g.area_weight_coslat.to_numpy()
  region_rows.append({'macro_region':reg,'n_cells':len(g),'n_ever_ge500_cells':int(g.ever_chirps_ge500.sum()),'share_cells_ever_ge500':float(g.ever_chirps_ge500.mean()),'median_cell_15month_ratio':g.median_ratio.median(),'area_weighted_median_cell_15month_ratio':weighted_median(g.median_ratio,w),'median_cell_difference_mm':g.median_difference_mm.median(),'area_weighted_median_cell_difference_mm':weighted_median(g.median_difference_mm,w),'ratio_of_area_weighted_mean_precip':weighted_mean(g.median_chirps_mm,w)/weighted_mean(g.median_imerg_mm,w),'share_cells_ratio_above_1':float((g.median_ratio>1).mean()),'area_weighted_share_cells_ratio_above_1':float(w[g.median_ratio.to_numpy()>1].sum()/w.sum())})
 region=pd.DataFrame(region_rows); region.to_csv(R/'chirps_imerg_full_syria_regional_summary.csv',index=False)
 # Episode-specific spatial summaries: reduce time within each cell first.
 episode_rows=[]; episode_cells=[]
 for period,months in PERIODS.items():
  for reg,g in d[d.event_period==period].groupby('macro_region',sort=False):
   per=g.groupby(['lon','lat'],as_index=False).agg(median_ratio=('ratio','median'),median_difference_mm=('difference_mm','median'),median_chirps_mm=('chirps_mm','median'),median_imerg_mm=('imerg_mm','median'),area_weight_coslat=('area_weight_coslat','first'),ever_chirps_ge500=('ever_chirps_ge500','first'),adm1_name=('adm1_name','first'))
   per['macro_region']=reg; per['event_period']=period; per['n_months']=len(months)
   episode_cells.append(per)
   w=per.area_weight_coslat.to_numpy()
   episode_rows.append({'macro_region':reg,'event_period':period,'n_months':len(months),'n_cells':len(per),'median_cell_ratio':per.median_ratio.median(),'area_weighted_median_cell_ratio':weighted_median(per.median_ratio,w),'median_cell_difference_mm':per.median_difference_mm.median(),'area_weighted_median_cell_difference_mm':weighted_median(per.median_difference_mm,w),'ratio_of_area_weighted_mean_precip':weighted_mean(per.median_chirps_mm,w)/weighted_mean(per.median_imerg_mm,w),'share_cells_ratio_above_1':float((per.median_ratio>1).mean()),'area_weighted_share_cells_ratio_above_1':float(w[per.median_ratio.to_numpy()>1].sum()/w.sum()),'share_cells_ever_ge500':float(per.ever_chirps_ge500.mean())})
 episodes=pd.DataFrame(episode_rows); episodes.to_csv(R/'chirps_imerg_full_syria_regional_episode_summary.csv',index=False)
 epcells=pd.concat(episode_cells,ignore_index=True); epcells.to_csv(R/'chirps_imerg_full_syria_regional_episode_cells.csv',index=False)
 # Per-month regional spatial correlations and contrasts; months are not pooled as independent replicates.
 monthly=[]
 for (reg,month),g in d.groupby(['macro_region','month'],sort=False):
  x=g.chirps_mm.to_numpy(); y=g.imerg_mm.to_numpy(); ok=np.isfinite(x)&np.isfinite(y); w=g.area_weight_coslat.to_numpy()[ok]
  monthly.append({'macro_region':reg,'month':month,'n_cells':int(ok.sum()),'pearson_r':pearsonr(x[ok],y[ok]).statistic,'spearman_rho':spearmanr(x[ok],y[ok]).statistic,'median_cell_ratio':np.nanmedian(g.ratio),'area_weighted_median_cell_ratio':weighted_median(g.ratio,w),'median_difference_mm':np.nanmedian(g.difference_mm),'area_weighted_median_difference_mm':weighted_median(g.difference_mm,w),'ratio_of_area_weighted_mean_precip':weighted_mean(x[ok],w)/weighted_mean(y[ok],w)})
 monthly=pd.DataFrame(monthly); monthly.to_csv(R/'chirps_imerg_full_syria_regional_monthly_metrics.csv',index=False)
 # Spatial-block sensitivity is computed separately by bootstrap_chirps_imerg_full_syria_macroregions.py.
 # Monthly group and ADM1 counts.
 adm=cell.groupby(['macro_region','adm1_name'],as_index=False).agg(n_cells=('lon','size'),n_ever_ge500=('ever_chirps_ge500','sum'),share_ever_ge500=('ever_chirps_ge500','mean'))
 adm.to_csv(R/'chirps_imerg_full_syria_regional_adm1_counts.csv',index=False)
 # Figure 1: per-cell median ratio map across the 15 selected months.
 import matplotlib; matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,ax=plt.subplots(figsize=(9,8))
 admin2=admin.copy(); admin2['macro_region']=admin2.adm1_name.map(reverse)
 admin2.boundary.plot(ax=ax,color='#777777',linewidth=.55,zorder=1)
 sc=ax.scatter(cell.lon,cell.lat,c=cell.median_ratio,s=5,cmap='RdBu_r',vmin=.5,vmax=1.5,alpha=.9,linewidths=0,zorder=2)
 cb=fig.colorbar(sc,ax=ax,shrink=.78); cb.set_label('Cell median CHIRPS / IMERG ratio')
 ax.set_xlim(35.5,42.5); ax.set_ylim(32,37.5); ax.set_xlabel('Longitude (°E)'); ax.set_ylabel('Latitude (°N)'); ax.set_title('CHIRPS / IMERG across 7,428 Syrian grid cells\nMedian cell ratio over 15 selected months',weight='bold'); ax.grid(alpha=.15); fig.tight_layout(); fig.savefig(FIG/'chirps_imerg_full_syria_regional_cell_ratio_map.png',dpi=220,bbox_inches='tight'); plt.close(fig)
 # Figure 2: region episode ratios, equal cell vs approximate area weighted.
 order=list(REGION_MAP); periods=list(PERIODS)
 fig,axs=plt.subplots(1,3,figsize=(15,5),sharey=True)
 for ax,reg in zip(axs,order):
  q=episodes[episodes.macro_region==reg].set_index('event_period').reindex(periods)
  xx=np.arange(3); ax.plot(xx,q.median_cell_ratio,marker='o',lw=2,label='Equal-cell median'); ax.plot(xx,q.area_weighted_median_cell_ratio,marker='s',lw=2,label='Area-weighted median')
  ax.axhline(1,color='black',ls='--',lw=1); ax.set_xticks(xx,['2002–03\n7 months','Dec 2012\n1 month','2018–19\n7 months']); ax.set_title(reg.replace(' and ',' & ')); ax.grid(axis='y',alpha=.2)
 axs[0].set_ylabel('Median cell CHIRPS / IMERG ratio'); axs[-1].legend(frameon=False,fontsize=8); fig.suptitle('Regional CHIRPS–IMERG ratios across selected episodes',weight='bold'); fig.text(.5,.01,'Windows selected around CHIRPS extremes; December 2012 is a single month.',ha='center',fontsize=9); fig.tight_layout(rect=[0,.05,1,.92]); fig.savefig(FIG/'chirps_imerg_full_syria_regional_episode_ratios.png',dpi=220,bbox_inches='tight'); plt.close(fig)
 print('CELL COUNTS\n',region.to_string(index=False))
 print('\nEPISODES\n',episodes.to_string(index=False))
 print('\nMONTHLY CORRELATION RANGES\n',monthly.groupby('macro_region').agg(median_r=('pearson_r','median'),min_r=('pearson_r','min'),max_r=('pearson_r','max')).to_string())
 print('\nADM1 COUNTS\n',adm.to_string(index=False))
if __name__=='__main__': main()
