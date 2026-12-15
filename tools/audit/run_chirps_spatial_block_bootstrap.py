from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import rankdata
rng=np.random.default_rng(20261216); root=Path('.');w=root/'outputs/work/chirps_v3_rnl_rebuild_20261215';out=w/'spatial_dependence_review_20261215';out.mkdir(parents=True,exist_ok=True)
cols=['season','cell_id','longitude','latitude','cell_area_weight','season_precip_mm','wet_day_frequency_pct','longest_dry_spell_days','mean_ndvi','configuration','class_code']
d=pd.read_csv(w/'spatial_rainfall_ndvi_cell_panel.csv',usecols=cols);d=d[(d.configuration=='t1_consecutive')&(d.class_code==0)&d.mean_ndvi.notna()].copy()
def aggregate(size):
 q=d.copy();q['block']=np.floor(q.longitude/size).astype(int).astype(str)+'_'+np.floor(q.latitude/size).astype(int).astype(str)
 v=['season_precip_mm','wet_day_frequency_pct','longest_dry_spell_days','mean_ndvi']
 a=q.groupby(['season','block'],sort=False).apply(lambda x:pd.Series({c:np.average(x[c],weights=x.cell_area_weight) for c in v}),include_groups=False).reset_index()
 return a.dropna().copy()
def resid(v,bc,sc):
 r=rankdata(np.asarray(v,float));r-=r.mean()
 for _ in range(60):
  old=r.copy()
  for code in (bc,sc):
   sums=np.bincount(code,weights=r);counts=np.bincount(code);r-=(sums/np.maximum(counts,1))[code]
  if np.max(np.abs(r-old))<1e-8:break
 return r
def fit(a,m,control):
 bc,_=pd.factorize(a.boot_block,sort=False);sc,_=pd.factorize(a.season,sort=True)
 x=resid(a[m],bc,sc);y=resid(a.mean_ndvi,bc,sc)
 if control:
  p=resid(a.season_precip_mm,bc,sc);A=np.column_stack([np.ones(len(p)),p]);x-=A@np.linalg.lstsq(A,x,rcond=None)[0];y-=A@np.linalg.lstsq(A,y,rcond=None)[0]
 return float(np.corrcoef(x,y)[0,1])
rows=[]
for size in [.5,1.0]:
 a=aggregate(size); blocks=a.block.unique(); B=len(blocks)
 for metric in ['wet_day_frequency_pct','longest_dry_spell_days']:
  for control in [False,True]:
   base=a.rename(columns={'block':'boot_block'}); point=fit(base,metric,control); vals=[]
   for b in range(399):
    draw=rng.choice(blocks,size=B,replace=True); pieces=[]
    for k,block in enumerate(draw):
     z=a[a.block==block].copy();z['boot_block']=f'b{k:04d}';pieces.append(z)
    boot=pd.concat(pieces,ignore_index=True);vals.append(fit(boot,metric,control))
   v=np.asarray(vals);rows.append({'block_size_degrees':size,'metric':metric,'control_season_precip':control,'clusters':B,'bootstrap_replicates':len(v),'estimate':point,'ci_2_5':float(np.nanpercentile(v,2.5)),'ci_97_5':float(np.nanpercentile(v,97.5)),'bootstrap_median':float(np.nanmedian(v))})
   print('BOOT_DONE',size,metric,control,'CI',rows[-1]['ci_2_5'],rows[-1]['ci_97_5'],flush=True)
pd.DataFrame(rows).to_csv(out/'spatial_block_bootstrap_intervals.csv',index=False,float_format='%.8f')
print(pd.DataFrame(rows).to_string(index=False))
