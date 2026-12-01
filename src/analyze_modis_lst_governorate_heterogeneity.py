"""Governorate-specific temporal associations of MODIS LST, CHIRPS events and NDVI."""
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import rankdata, spearmanr
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/'outputs/reports/modis_lst_chirps_event_ndvi_joined.csv'
ADM=ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
OUT=ROOT/'outputs/reports'; WEB=ROOT/'web'
SEED=20261201
MACRO={'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],
       'West/coastal/upland':['Lattakia','Tartous','Idleb','Hama','Homs'],
       'South/Damascus':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
PAIRS=[
 ('day_night_strict_difference_c','ndvi_winter_mean','Day?night LST difference ? NDVI','LST contrast vs vegetation'),
 ('day_lst_strict_mean_c','ndvi_winter_mean','Daytime LST ? NDVI','Daytime surface temperature vs vegetation'),
 ('night_lst_strict_mean_c','ndvi_winter_mean','Nighttime LST ? NDVI','Nighttime surface temperature vs vegetation'),
 ('wet_day_frequency_pct_area_weighted_mean','day_lst_strict_mean_c','Wet-day frequency ? daytime LST','Wet-day frequency vs daytime surface temperature'),
 ('longest_dry_spell_days_area_weighted_mean','day_lst_strict_mean_c','Longest dry spell ? daytime LST','Dry-spell length vs daytime surface temperature'),
 ('event_count_area_weighted_mean','day_lst_strict_mean_c','Event count ? daytime LST','Rainfall event count vs daytime surface temperature')]
def residual(y,controls):
 A=np.column_stack([np.ones(len(y)),controls]);return y-A@np.linalg.lstsq(A,y,rcond=None)[0]
def estimates(z,x,y):
 a=rankdata(z[x].to_numpy(float));b=rankdata(z[y].to_numpy(float));p=rankdata(z.season_precip_mm_area_weighted_mean.to_numpy(float));t=rankdata(z.season_start_year.to_numpy(float))
 raw=float(spearmanr(z[x],z[y]).statistic)
 # Partial rank association controlling same-season total precipitation and linear temporal position.
 C=np.column_stack([p,t]);ra=residual(a,C);rb=residual(b,C);adj=float(np.corrcoef(ra,rb)[0,1]) if ra.std()>0 and rb.std()>0 else np.nan
 return raw,adj
def main():
 d=pd.read_csv(IN);d=d[(d.season_data_status_lst=='COMPLETE')&(d.season_data_status=='COMPLETE')].copy()
 d=d[d.configuration.eq('t1_consecutive') & d.threshold_mm_day.eq(1.0)].copy()
 d['season_start_year']=d.winter_season.str[:4].astype(int)
 if len(d)!=322 or d.adm1_name.nunique()!=14 or d.winter_season.nunique()!=23:raise ValueError(f'Expected 322 complete governorate-seasons, got {d.shape}')
 rows=[]
 for gov,g in d.groupby('adm1_name',sort=True):
  for x,y,label,_ in PAIRS:
   z=g[[x,y,'season_precip_mm_area_weighted_mean','season_start_year','valid_months']].dropna()
   if len(z)<18:continue
   raw,adj=estimates(z,x,y);omit=[]
   for season in z.season_start_year:
    q=z[z.season_start_year.ne(season)]
    if len(q)>=17:
     rr,aa=estimates(q,x,y);omit.append((rr,aa))
   a=np.asarray(omit,float)
   rows.append({'governorate':gov,'adm1_pcode':g.adm1_pcode.iloc[0],'predictor':x,'outcome':y,'relationship':label,'n_seasons':len(z),'first_season':z.season_start_year.min(),'last_season':z.season_start_year.max(),'raw_spearman':raw,'partial_rank_precip_and_year':adj,'raw_loso_same_sign_pct':100*np.mean(np.sign(a[:,0])==np.sign(raw)) if len(a) else np.nan,'adjusted_loso_same_sign_pct':100*np.mean(np.sign(a[:,1])==np.sign(adj)) if len(a) else np.nan,'valid_ndvi_months_median':float(z.valid_months.median())})
  # NDVI coverage sensitivity: at least five valid winter months.
  for x,y,label,_ in PAIRS[:3]:
   z=g[g.valid_months.ge(5)][[x,y,'season_precip_mm_area_weighted_mean','season_start_year','valid_months']].dropna()
   if len(z)>=12:
    raw,adj=estimates(z,x,y);rows.append({'governorate':gov,'adm1_pcode':g.adm1_pcode.iloc[0],'predictor':x,'outcome':y,'relationship':label+' (NDVI ?5 months)','n_seasons':len(z),'first_season':z.season_start_year.min(),'last_season':z.season_start_year.max(),'raw_spearman':raw,'partial_rank_precip_and_year':adj,'raw_loso_same_sign_pct':np.nan,'adjusted_loso_same_sign_pct':np.nan,'valid_ndvi_months_median':float(z.valid_months.median())})
 result=pd.DataFrame(rows);result.to_csv(OUT/'modis_lst_governorate_heterogeneity.csv',index=False,float_format='%.8f')
 # Macroregional equal-governorate summaries of the primary six relationships.
 result['macroregion']=result.governorate.map({g:r for r,gs in MACRO.items() for g in gs})
 sm=[]
 for (region,rel),g in result[~result.relationship.str.contains('NDVI ?5')].groupby(['macroregion','relationship'],sort=False):
  sm.append({'macroregion':region,'relationship':rel,'governorates':g.governorate.nunique(),'median_raw_spearman':g.raw_spearman.median(),'median_partial_rank_precip_year':g.partial_rank_precip_and_year.median(),'positive_raw_governorates':int((g.raw_spearman>0).sum()),'negative_raw_governorates':int((g.raw_spearman<0).sum()),'median_raw_loso_same_sign_pct':g.raw_loso_same_sign_pct.median(),'median_adjusted_loso_same_sign_pct':g.adjusted_loso_same_sign_pct.median()})
 pd.DataFrame(sm).to_csv(OUT/'modis_lst_governorate_macroregion_summary.csv',index=False,float_format='%.8f')
 # Three choropleths for core questions; governorate-specific 23-winter temporal coefficient.
 adm=gpd.read_file(ADM)
 if 'adm1_name' not in adm:raise ValueError(f'Unexpected boundary columns {adm.columns.tolist()}')
 geo=adm.merge(result[~result.relationship.str.contains('NDVI ?5')],left_on='adm1_name',right_on='governorate',how='left')
 if geo.groupby('relationship').governorate.nunique().min()<10:raise ValueError('Governorate boundary names do not join to analysis')
 specs=PAIRS[:3];fig,axs=plt.subplots(1,3,figsize=(15,7),dpi=220)
 for ax,(x,y,label,title) in zip(axs,specs):
  q=geo[(geo.predictor==x)&(geo.outcome==y)]
  vmax=max(.2,float(np.nanmax(np.abs(q.partial_rank_precip_and_year))))
  q.plot(column='partial_rank_precip_and_year',ax=ax,cmap='RdBu_r',vmin=-vmax,vmax=vmax,edgecolor='#333333',linewidth=.45,legend=True,missing_kwds={'color':'#eeeeee','label':'No data'},legend_kwds={'shrink':.65,'label':'Partial rank coefficient'})
  ax.set_title(title,fontsize=9,weight='bold');ax.set_axis_off()
  for _,r in q.iterrows():
   if r.geometry is not None and not r.geometry.is_empty:
    pt=r.geometry.representative_point();ax.text(pt.x,pt.y,f"{r.partial_rank_precip_and_year:+.2f}\n(n={int(r.n_seasons)})",ha='center',va='center',fontsize=6)
 fig.suptitle('Governorate-specific MODIS land-surface temperature and winter NDVI associations',fontsize=13,weight='bold')
 fig.text(.5,.04,'Each coefficient is a within-governorate temporal association across up to 23 complete winters, controlling ranked same-season precipitation and linear time. Not a spatial pixel-level or causal estimate.',ha='center',fontsize=8)
 fig.tight_layout(rect=[0,.07,1,.93]);fig.savefig(WEB/'modis-lst-governorate-ndvi-heterogeneity.png',bbox_inches='tight');plt.close(fig)
 # Coefficient dot plot for all six primary pairings.
 main=result[~result.relationship.str.contains('NDVI ?5')].copy();order=[p[2] for p in PAIRS];govs=sorted(main.governorate.unique());fig,ax=plt.subplots(figsize=(12,8),dpi=200)
 for j,rel in enumerate(order):
  q=main[main.relationship.eq(rel)].set_index('governorate').reindex(govs);yy=np.arange(len(govs))+(j-2.5)*.11
  ax.scatter(q.partial_rank_precip_and_year,yy,s=22,label=rel)
 ax.axvline(0,color='black',lw=.8);ax.set_yticks(np.arange(len(govs)),govs);ax.set_xlim(-1,1);ax.set_xlabel('Partial rank coefficient (controls: seasonal precipitation and linear time)');ax.set_title('Governorate-specific temporal associations (23-winter series)',weight='bold');ax.grid(axis='x',alpha=.2);ax.legend(fontsize=7,loc='lower right');fig.tight_layout();fig.savefig(WEB/'modis-lst-governorate-association-dotplot.png',bbox_inches='tight');plt.close(fig)
 print('PANEL',len(d),'governorates',d.adm1_name.nunique(),'seasons',d.winter_season.nunique(),'association_rows',len(result),flush=True)
 print('\nCORE RESULTS\n',main.groupby('relationship').agg(governorates=('governorate','nunique'),median_raw=('raw_spearman','median'),median_adjusted=('partial_rank_precip_and_year','median'),median_loso_raw=('raw_loso_same_sign_pct','median'),median_loso_adjusted=('adjusted_loso_same_sign_pct','median')).to_string(float_format=lambda x:f'{x:+.3f}'),flush=True)
 print('\nMACROREGION\n',pd.DataFrame(sm).to_string(index=False,float_format=lambda x:f'{x:+.3f}'),flush=True)
if __name__=='__main__':main()
