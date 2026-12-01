from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import rankdata
ROOT=Path.cwd();OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
PANEL=OUT/'spatial_rainfall_ndvi_cell_panel.csv'

def corr(a,b):
 if np.std(a)==0 or np.std(b)==0:return np.nan
 return float(np.corrcoef(a,b)[0,1])
def partial(x,y,p):
 x=rankdata(x);y=rankdata(y);p=rankdata(p)
 A=np.column_stack([np.ones(len(p)),p]);x=x-A@np.linalg.lstsq(A,x,rcond=None)[0];y=y-A@np.linalg.lstsq(A,y,rcond=None)[0]
 return corr(x,y)
def main():
 d=pd.read_csv(PANEL);d=d[(d.configuration=='t1_consecutive')&(d.class_code==0)].copy()
 metrics={'wet_day_frequency_pct':'wetday','longest_dry_spell_days':'dryspell'}
 rows=[]
 for cid,g in d.groupby('cell_id'):
  g=g.sort_values('season_start_year');
  if len(g)!=24 or g.mean_ndvi.isna().any():continue
  nd=g.mean_ndvi.to_numpy();p=g.season_precip_mm.to_numpy()
  for m,label in metrics.items():
   x=g[m].to_numpy();base=corr(rankdata(x),rankdata(nd));pbase=partial(x,nd,p)
   vals=[];pvals=[]
   for j in range(len(g)):
    keep=np.arange(len(g))!=j;vals.append(corr(rankdata(x[keep]),rankdata(nd[keep])));pvals.append(partial(x[keep],nd[keep],p[keep]))
   vals=np.array(vals);pvals=np.array(pvals)
   rows.append({'cell_id':cid,'metric':label,'full_spearman':base,'full_partial':pbase,'loo_min':np.nanmin(vals),'loo_max':np.nanmax(vals),'loo_sign_stable':int(np.all(np.sign(vals)==np.sign(base))),'loo_partial_min':np.nanmin(pvals),'loo_partial_max':np.nanmax(pvals),'loo_partial_sign_stable':int(np.all(np.sign(pvals)==np.sign(pbase))),'loo_partial_crosszero':int(np.nanmin(pvals)<=0<=np.nanmax(pvals)),'n':24})
 out=pd.DataFrame(rows);out.to_csv(OUT/'spatial_ndvi_cellwise_leave_one_season_out.csv',index=False,float_format='%.8f')
 summaries=[]
 for m,g in out.groupby('metric'):
  summaries.append({'metric':m,'cells':len(g),'full_median':g.full_spearman.median(),'loo_sign_stable_share':g.loo_sign_stable.mean(),'full_positive_share':(g.full_spearman>0).mean(),'median_loo_min':g.loo_min.median(),'median_loo_max':g.loo_max.median(),'partial_median':g.full_partial.median(),'partial_sign_stable_share':g.loo_partial_sign_stable.mean(),'partial_crosszero_share':g.loo_partial_crosszero.mean(),'median_partial_loo_min':g.loo_partial_min.median(),'median_partial_loo_max':g.loo_partial_max.median()})
 pd.DataFrame(summaries).to_csv(OUT/'spatial_ndvi_cellwise_leave_one_season_out_summary.csv',index=False,float_format='%.8f');print(pd.DataFrame(summaries).to_string(index=False),flush=True);print('cells=',len(out),flush=True)
if __name__=='__main__':main()
