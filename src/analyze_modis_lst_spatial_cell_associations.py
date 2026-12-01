"""Cellwise temporal co-variation of 1-km MODIS LST, CHIRPS events and NDVI."""
from pathlib import Path
import json
import numpy as np,pandas as pd,geopandas as gpd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import rankdata,spearmanr
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events';WEB=ROOT/'web'
LST=OUT/'modis_lst_cell_season.csv';MANIFEST=OUT/'modis_lst_cell_season_manifest.json';EVENTS=OUT/'cell_season_event_metrics.csv';NDVI=OUT/'spatial_cell_season_landcover_ndvi.csv';LOOKUP=OUT/'cell_governorate_lookup.csv';GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
SEED=20261201;BOOT=500;BLOCK=.5;MIN_SEASONS=18
MACRO={'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],'West/coastal/upland':['Lattakia','Tartous','Idleb','Hama','Homs'],'South/Damascus':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
PAIRS=[('day_night_strict_difference_c','mean_ndvi','Day-night LST difference -> NDVI'),('day_lst_strict_mean_c','mean_ndvi','Daytime LST -> NDVI'),('night_lst_strict_mean_c','mean_ndvi','Nighttime LST -> NDVI'),('wet_day_frequency_pct','day_lst_strict_mean_c','Wet-day frequency -> daytime LST'),('longest_dry_spell_days','day_lst_strict_mean_c','Longest dry spell -> daytime LST'),('event_count','day_lst_strict_mean_c','Event count -> daytime LST')]
CLASS={10:'Tree cover',20:'Shrubland',30:'Grassland',40:'Cropland',50:'Built-up',60:'Bare / sparse vegetation',90:'Herbaceous wetland'}
def residual(y,c):
 A=np.column_stack([np.ones(len(y)),c]);return y-A@np.linalg.lstsq(A,y,rcond=None)[0]
def estimate(z,x,y):
 a=rankdata(z[x].to_numpy(float));b=rankdata(z[y].to_numpy(float));c=np.column_stack([rankdata(z.season_precip_mm.to_numpy(float)),rankdata(z.season_start_year.to_numpy(float))]);raw=float(spearmanr(z[x],z[y]).statistic);ra=residual(a,c);rb=residual(b,c);partial=float(np.corrcoef(ra,rb)[0,1]) if ra.std()>0 and rb.std()>0 else np.nan;return raw,partial
def run():
 manifest=json.loads(MANIFEST.read_text(encoding='utf-8'));complete=sorted(s for s,v in manifest['seasons'].items() if v['composite_dates_processed']==v['composite_dates_expected']==27)
 if len(complete)!=23:raise ValueError(f'Expected 23 complete MODIS LST winters, found {len(complete)}: {complete}')
 complete_full=[f'{int(s[:4])}-{int(s[:4])+1:04d}' for s in complete]
 lst=pd.read_csv(LST);lst['season']=lst.season.map(lambda s:f'{int(s[:4])}-{int(s[:4])+1:04d}');lst=lst[lst.season.isin(complete_full)]
 ev=pd.read_csv(EVENTS);ev=ev[ev.configuration.eq('t1_consecutive')&(ev.threshold_mm_day==1.0)]
 nd=pd.read_csv(NDVI);nd=nd[nd.class_code.eq(0)][['season','cell_id','valid_modis_pixels','mean_ndvi']]
 d=ev.merge(nd,on=['season','cell_id'],how='inner',validate='one_to_one').merge(lst,on=['season','cell_id'],how='inner',validate='one_to_one')
 d['season_start_year']=d.season.str[:4].astype(int)
 lookup=pd.read_csv(LOOKUP)[['cell_id','adm1_name']].rename(columns={'adm1_name':'lookup_adm1_name'});d=d.merge(lookup,on='cell_id',how='left',validate='many_to_one')
 if not d.adm1_name.eq(d.lookup_adm1_name).all():raise ValueError('Governorate assignments differ between event panel and cell lookup')
 d=d.drop(columns='lookup_adm1_name');d['macroregion']=d.adm1_name.map({g:r for r,gs in MACRO.items() for g in gs})
 if d.macroregion.isna().any():raise ValueError('Unmapped governorate cells')
 # Assign each CHIRPS footprint its dominant fixed-2021 WorldCover class from total valid MODIS NDVI pixels.
 lc=pd.read_csv(OUT/'spatial_cell_season_landcover_ndvi.csv');lc=lc[lc.class_code.isin(CLASS)].groupby(['cell_id','class_code']).valid_modis_pixels.sum().reset_index();lc=lc.sort_values(['cell_id','valid_modis_pixels','class_code'],ascending=[True,False,True]).drop_duplicates('cell_id');lc['dominant_class']=lc.class_code.map(CLASS)
 d=d.merge(lc[['cell_id','class_code','dominant_class']],on='cell_id',how='left',validate='many_to_one')
 rows=[]
 for cid,g in d.groupby('cell_id',sort=False):
  base={'cell_id':int(cid),'longitude':float(g.longitude.iloc[0]),'latitude':float(g.latitude.iloc[0]),'adm1_name':g.adm1_name.iloc[0],'macroregion':g.macroregion.iloc[0],'dominant_class':g.dominant_class.iloc[0],'dominant_class_code':g.class_code.iloc[0] if pd.notna(g.class_code.iloc[0]) else np.nan,'seasons_available':int(g.season.nunique())}
  for x,y,label in PAIRS:
   z=g[[x,y,'season_precip_mm','season_start_year']].dropna()
   if len(z)<MIN_SEASONS:continue
   raw,adj=estimate(z,x,y);loso=[]
   for year in z.season_start_year:
    q=z[z.season_start_year.ne(year)]
    if len(q)>=MIN_SEASONS-1:loso.append(estimate(q,x,y))
   a=np.asarray(loso,float)
   rows.append({**base,'relationship':label,'predictor':x,'outcome':y,'n_seasons':len(z),'raw_spearman':raw,'partial_rank_precip_year':adj,'raw_loso_same_sign_pct':100*np.mean(np.sign(a[:,0])==np.sign(raw)) if len(a) else np.nan,'partial_loso_same_sign_pct':100*np.mean(np.sign(a[:,1])==np.sign(adj)) if len(a) else np.nan})
 result=pd.DataFrame(rows);result.to_csv(OUT/'modis_lst_spatial_cellwise_associations.csv',index=False,float_format='%.8f')
 # Block bootstrap of cellwise coefficient medians within macroregion x dominant land-cover class x relationship.
 rng=np.random.default_rng(SEED);summ=[]
 for (region,cls,rel),g in result.groupby(['macroregion','dominant_class','relationship'],dropna=False,sort=False):
  if pd.isna(cls):continue
  q=g.dropna(subset=['partial_rank_precip_year']).copy();q['block_id']=np.floor(q.longitude/BLOCK).astype(int).astype(str)+'_'+np.floor(q.latitude/BLOCK).astype(int).astype(str)
  blocks=q.groupby('block_id').partial_rank_precip_year.median();nblocks=len(blocks);lo=hi=np.nan
  if nblocks>=10:
   arr=blocks.to_numpy();draw=rng.choice(arr,size=(BOOT,nblocks),replace=True);bs=np.median(draw,axis=1);lo,hi=np.quantile(bs,[.025,.975])
  summ.append({'macroregion':region,'dominant_landcover_class':cls,'relationship':rel,'cells':len(q),'spatial_blocks':nblocks,'median_raw_spearman':q.raw_spearman.median(),'median_partial_rank_precip_year':q.partial_rank_precip_year.median(),'partial_block_bootstrap_ci_low':lo,'partial_block_bootstrap_ci_high':hi,'positive_partial_cells_pct':100*(q.partial_rank_precip_year>0).mean(),'median_partial_loso_same_sign_pct':q.partial_loso_same_sign_pct.median(),'bootstrap_replicates':BOOT if nblocks>=10 else 0,'block_width_degrees':BLOCK,'minimum_blocks_for_interval':10})
 summary=pd.DataFrame(summ);summary.to_csv(OUT/'modis_lst_spatial_macroregion_landcover_bootstrap.csv',index=False,float_format='%.8f')
 # Core cellwise coefficient maps (raw and partial) for temperature-vegetation and rainfall-temperature links.
 grid=pd.read_csv(GRID);boundary=gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson').to_crs('EPSG:4326')
 specs=[PAIRS[0],PAIRS[1],PAIRS[3]];fig,axs=plt.subplots(2,3,figsize=(16,10),dpi=200)
 for j,(x,y,label) in enumerate(specs):
  rel=label;z=result[result.relationship.eq(rel)]
  for i,col in enumerate(['raw_spearman','partial_rank_precip_year']):
   ax=axs[i,j];boundary.boundary.plot(ax=ax,color='#303030',linewidth=.4,zorder=3);q=z.dropna(subset=[col]);sc=ax.scatter(q.longitude,q.latitude,c=q[col],cmap='RdBu_r',vmin=-1,vmax=1,s=7,marker='s',linewidths=0,zorder=2);ax.set_title(('Raw Spearman' if i==0 else 'Partial rank: precipitation + time')+'\n'+label,fontsize=8,weight='bold');ax.set_xlim(35.3,42.8);ax.set_ylim(32.0,37.7);ax.set_aspect('equal',adjustable='box');ax.set_axis_off();cb=fig.colorbar(sc,ax=ax,fraction=.04,pad=.01);cb.ax.tick_params(labelsize=7)
 fig.suptitle('Cellwise temporal co-variation of MODIS LST, CHIRPS rainfall events and winter NDVI',fontsize=13,weight='bold');fig.text(.5,.015,'Each square is a 0.05-degree CHIRPS cell; MODIS 1-km pixel centres are aggregated within the same cell footprints. Partial rank controls cell-season total precipitation and linear time. Not causal.',ha='center',fontsize=8);fig.tight_layout(rect=[0,.04,1,.95]);fig.savefig(WEB/'modis-lst-chirps-cellwise-associations.png',bbox_inches='tight');plt.close(fig)
 # Summary manifest
 meta={'complete_seasons':complete,'cells_with_any_association':int(result.cell_id.nunique()),'association_rows':len(result),'relationships':len(PAIRS),'minimum_seasons_per_cell':MIN_SEASONS,'spatial_block_width_degrees':BLOCK,'bootstrap_replicates':BOOT,'dominant_landcover_definition':'Class with largest sum of valid MODIS NDVI pixels across 23 winters in the 0.05-degree footprint; not class-specific LST.','partial_rank_controls':['same-cell seasonal total CHIRPS precipitation','linear season year'],'interpretation':'Temporal cellwise correlations; spatial block bootstrap measures spatial sampling stability, not temporal uncertainty or causality'}
 (OUT/'modis_lst_spatial_cell_association_manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
 print('CELL_PANEL',len(d),'rows',d.cell_id.nunique(),'cells',d.season.nunique(),'seasons',flush=True)
 print('ASSOCIATIONS',len(result),'cells',result.cell_id.nunique(),flush=True)
 print('\nCORE SUMMARY\n',result.groupby('relationship').agg(cells=('cell_id','nunique'),median_raw=('raw_spearman','median'),median_partial=('partial_rank_precip_year','median'),median_partial_loso=('partial_loso_same_sign_pct','median')).to_string(float_format=lambda x:f'{x:+.3f}'),flush=True)
 print('\nMACROREGION LANDCOVER BOOTSTRAP\n',summary.to_string(index=False,float_format=lambda x:f'{x:+.3f}'),flush=True)
if __name__=='__main__':run()
