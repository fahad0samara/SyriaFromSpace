"""Macroregion x WorldCover class fixed-effect associations for primary CHIRPS event definition."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
PANEL=OUT/'spatial_rainfall_ndvi_cell_panel.csv'; B=250000
MACRO={'North/northeast':['Aleppo','Al-Hasakeh','Ar-Raqqa','Deir-ez-Zor'],'West/coastal/upland':['Lattakia','Tartous','Idleb','Hama','Homs'],'South/Damascus':['As-Sweida',"Dar'a",'Quneitra','Damascus','Rural Damascus']}
MAP={g:r for r,gs in MACRO.items() for g in gs}
METRICS={'wet_day_frequency_pct':'Wet-day frequency','event_count':'Event count','mean_event_duration_days':'Mean event duration','longest_dry_spell_days':'Longest dry spell','top_event_share_season_pct':'Top-event share'}
USE=['season','cell_id','configuration','season_precip_mm','adm1_name','class_code','valid_modis_pixels','mean_ndvi',*METRICS]
def residual(v,cell,season):
 r=np.asarray(v,float).copy();r-=r.mean()
 for _ in range(100):
  old=r.copy()
  for codes in (cell,season):
   sums=np.bincount(codes,weights=r);counts=np.bincount(codes);r-= (sums/np.maximum(counts,1))[codes]
  if np.max(np.abs(r-old))<1e-9:break
 return r
def corr(g,xcol,ycol,control):
 x=rankdata(g[xcol].to_numpy(float));y=rankdata(g[ycol].to_numpy(float));_,ci=np.unique(g.cell_id.to_numpy(),return_inverse=True);_,si=np.unique(g.season.to_numpy(),return_inverse=True)
 xr=residual(x,ci,si);yr=residual(y,ci,si)
 if control:
  pr=residual(rankdata(g.season_precip_mm.to_numpy(float)),ci,si);A=np.column_stack([np.ones(len(pr)),pr]);xr-=A@np.linalg.lstsq(A,xr,rcond=None)[0];yr-=A@np.linalg.lstsq(A,yr,rcond=None)[0]
 if xr.std()==0 or yr.std()==0:return np.nan
 return float(np.corrcoef(xr,yr)[0,1])
def main():
 chunks=[]; total=0
 for ch in pd.read_csv(PANEL,usecols=USE,chunksize=B):
  ch=ch[ch.configuration.eq('t1_consecutive') & ch.class_code.isin([0,10,20,30,40,50,60,90])].copy()
  if ch.empty:continue
  ch['macroregion']=ch.adm1_name.map(MAP)
  if ch.macroregion.isna().any():raise ValueError('Unmapped admin1')
  chunks.append(ch);total+=len(ch)
 d=pd.concat(chunks,ignore_index=True);print('primary rows',len(d),'source chunks retained',len(chunks),flush=True)
 if d.duplicated(['season','cell_id','class_code']).any():raise ValueError('Duplicate cell-season-class records')
 rows=[]
 for (region,code),g in d.groupby(['macroregion','class_code'],sort=False):
  if len(g)<1000 or g.cell_id.nunique()<50:continue
  label=g.landcover_class.iloc[0] if 'landcover_class' in g else {0:'All pixels',10:'Tree cover',20:'Shrubland',30:'Grassland',40:'Cropland',50:'Built-up',60:'Bare/sparse',90:'Herbaceous wetland'}[code]
  for metric,mlabel in METRICS.items():
   ok=g[[metric,'mean_ndvi','season_precip_mm']].notna().all(axis=1);z=g.loc[ok]
   if len(z)<1000 or z.cell_id.nunique()<50:continue
   raw=corr(z,metric,'mean_ndvi',False);adj=corr(z,metric,'mean_ndvi',True)
   rows.append({'macroregion':region,'class_code':int(code),'landcover_class':label,'metric':metric,'metric_label':mlabel,'cell_season_pairs':len(z),'unique_cells':z.cell_id.nunique(),'governorates':z.adm1_name.nunique(),'seasons':z.season.nunique(),'two_way_FE_rank_rho':raw,'two_way_FE_rank_rho_controlling_season_precip':adj,'rainfall_exposure':'cell-wide; repeated across within-cell land-cover strata'})
 res=pd.DataFrame(rows);res.to_csv(OUT/'spatial_ndvi_macroregion_landcover_fixed_effects.csv',index=False,float_format='%.8f')
 # Four-panel heatmap: raw and precipitation-controlled within-cell/season rank associations.
 regions=['North/northeast','West/coastal/upland','South/Damascus']
 classes=[(0,'All pixels'),(10,'Tree cover'),(20,'Shrubland'),(30,'Grassland'),(40,'Cropland'),(50,'Built-up'),(60,'Bare/sparse')]
 panels=[('wet_day_frequency_pct','two_way_FE_rank_rho','Wet-day frequency - raw'),('wet_day_frequency_pct','two_way_FE_rank_rho_controlling_season_precip','Wet-day frequency - precipitation-adjusted'),('longest_dry_spell_days','two_way_FE_rank_rho','Longest dry spell - raw'),('longest_dry_spell_days','two_way_FE_rank_rho_controlling_season_precip','Longest dry spell - precipitation-adjusted')]
 fig,axs=plt.subplots(2,2,figsize=(14,9),dpi=200)
 for ax,(metric,col,title) in zip(axs.flat,panels):
  z=res[res.metric.eq(metric)].pivot(index='macroregion',columns='class_code',values=col).reindex(index=regions,columns=[c for c,_ in classes])
  vals=z.to_numpy(float);im=ax.imshow(np.ma.masked_invalid(vals),cmap='RdBu_r',vmin=-.25,vmax=.25,aspect='auto')
  ax.set_xticks(range(len(classes)),[n for _,n in classes],rotation=35,ha='right',fontsize=8);ax.set_yticks(range(len(regions)),regions,fontsize=8);ax.set_title(title,fontsize=10,weight='bold')
  for i,reg in enumerate(regions):
   for j,(code,_) in enumerate(classes):
    row=res[(res.macroregion.eq(reg))&(res.class_code.eq(code))&(res.metric.eq(metric))]
    if len(row):
     r=row.iloc[0];ax.text(j,i,f'{r[col]:+.2f}\n({r.unique_cells:,})',ha='center',va='center',fontsize=7,color='black')
    else: ax.text(j,i,'n/a',ha='center',va='center',fontsize=7,color='#777777')
  ax.set_xticks(np.arange(-.5,len(classes),1),minor=True);ax.set_yticks(np.arange(-.5,len(regions),1),minor=True);ax.grid(which='minor',color='white',linewidth=1.5);ax.tick_params(which='minor',bottom=False,left=False)
 fig.subplots_adjust(right=.88,hspace=.58,wspace=.25,bottom=.18,top=.92)
 cax=fig.add_axes([.91,.22,.018,.58]);cb=fig.colorbar(im,cax=cax);cb.set_label('Two-way fixed-effect partial rank rho',fontsize=8)
 fig.suptitle('Macroregion - land-cover associations: rainfall events and winter NDVI',fontsize=13,weight='bold')
 fig.text(.5,.025,'Each cell shows pooled within-cell and within-season rank association (unique CHIRPS cells in parentheses). Rainfall event metrics are cell-wide and repeated across land-cover strata; no class-specific rainfall exposure is implied.',ha='center',fontsize=8)
 fig.savefig(ROOT/'web/chirps-v3-rnl-spatial-ndvi-macroregion-landcover.png',bbox_inches='tight');plt.close(fig)
 print(res.to_string(index=False,float_format=lambda x:f'{x:.3f}'),flush=True)
if __name__=='__main__':main()
