from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata

ROOT=Path(__file__).resolve().parents[1]
ASSET=ROOT/'web'/'assets'/'modis_lst_multivariate_patterns'
EVENTS=ROOT/'outputs'/'reports'/'chirps_v3_rnl_daily_events'/'cell_season_event_metrics.csv'
LST=ROOT/'outputs'/'reports'/'chirps_v3_rnl_daily_events'/'modis_lst_cell_season.csv'
BASE=ASSET/'terrain_national_cell_assignments.csv'
WIDTHS=(0.5,1.0); FOLDS=5; REPS=500; SEED=20261201; L2=1.0
MODELS={
 'geography_landcover': [],
 'plus_precipitation': ['mean_wetseason_precip_mm','precip_interannual_cv_pct'],
 'plus_thermal': ['mean_day_lst_c','mean_night_lst_c','mean_day_night_difference_c'],
 'plus_precipitation_and_thermal': ['mean_wetseason_precip_mm','precip_interannual_cv_pct','mean_day_lst_c','mean_night_lst_c','mean_day_night_difference_c'],
}

def auc(y,p):
 y=np.asarray(y,dtype=int); p=np.asarray(p,float)
 if len(np.unique(y))<2:return float('nan')
 r=rankdata(p,method='average'); n1=int(y.sum()); n0=len(y)-n1
 return float((r[y==1].sum()-n1*(n1+1)/2)/(n1*n0))
def scores(y,p):
 return {'auc':auc(y,p),'brier':float(np.mean((np.asarray(p)-np.asarray(y))**2))}
def design(frame, levels, numeric, mean=None, scale=None):
 cols=[np.ones(len(frame))]
 for field in ('macroregion','landcover_control'):
  vals=frame[field].astype(str).to_numpy()
  cols += [(vals==v).astype(float) for v in levels[field][1:]]
 if numeric:
  z0=frame[numeric].to_numpy(float)
  if mean is None:
   mean=z0.mean(axis=0); scale=z0.std(axis=0); scale[scale==0]=1
  cols.extend(((z0-mean)/scale).T)
 return np.column_stack(cols),mean,scale
def fit(x,y):
 pen=np.ones(x.shape[1]); pen[0]=0
 def obj(b):
  z=x@b; pr=expit(z); loss=np.mean(np.logaddexp(0,z)-y*z)+.5*L2*np.sum(pen*b*b)/len(y)
  grad=x.T@(pr-y)/len(y)+L2*pen*b/len(y)
  return loss,grad
 res=minimize(obj,np.zeros(x.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':1000,'ftol':1e-12})
 if not res.success and not np.isfinite(res.fun): raise RuntimeError(res.message)
 return res.x
def spatial_folds(df,width):
 bx=np.floor((df.longitude.to_numpy()-35.5)/width).astype(int); by=np.floor((df.latitude.to_numpy()-32.2)/width).astype(int)
 groups=np.array([f'{x}:{y}' for x,y in zip(bx,by)]); y=df._target.to_numpy(int)
 rows=[]
 for g in np.unique(groups):
  m=groups==g; rows.append((g,int(m.sum()),int(y[m].sum()),int((y[m]==0).sum())))
 rng=np.random.default_rng(SEED+int(width*100)); order=rng.permutation(len(rows)); rows=[rows[i] for i in order]; rows.sort(key=lambda r:max(r[2],r[3]),reverse=True)
 fc=np.zeros((FOLDS,2)); target=np.array([(y==0).sum(),(y==1).sum()])/FOLDS; assign={}
 for g,n,pos,neg in rows:
  cnt=np.array([neg,pos],float); ss=[]
  for f in range(FOLDS):
   t=fc.copy(); t[f]+=cnt; ce=np.sum((t-target)**2/(target+1)); se=np.sum((t.sum(1)-len(df)/FOLDS)**2/(len(df)/FOLDS+1)); ss.append(ce+.25*se)
  k=int(np.argmin(ss)); assign[g]=k; fc[k]+=cnt
 return np.array([assign[g] for g in groups]),groups
def cv(df,partition,width):
 d=df.copy(); d['_target']=(d[partition].astype(int).to_numpy()==2).astype(int); folds,groups=spatial_folds(d,width)
 levels={f:sorted(d[f].astype(str).unique()) for f in ('macroregion','landcover_control')}
 rows=[]; foldrows=[]
 for fold in range(FOLDS):
  tr=d.loc[folds!=fold]; te=d.loc[folds==fold]; yt=tr._target.to_numpy(int); y=te._target.to_numpy(int)
  if len(np.unique(yt))<2 or len(np.unique(y))<2: raise RuntimeError(f'{partition} {width} fold {fold} missing class')
  probs={}
  for model,fields in MODELS.items():
   xt,mu,sd=design(tr,levels,fields); b=fit(xt,yt); xv,_,_=design(te,levels,fields,mu,sd); probs[model]=expit(xv@b)
   foldrows.append({'partition':partition,'block_width_deg':width,'fold':fold+1,'feature_set':model,'n_train':len(tr),'n_test':len(te),'test_blocks':len(np.unique(groups[folds==fold])),**scores(y,probs[model])})
  for j,(idx,yy) in enumerate(zip(te.index,y)):
   rec={'row_index':int(idx),'partition':partition,'block_width_deg':width,'fold':fold+1,'target_cluster2':int(yy),'macroregion':str(te.iloc[j].macroregion),'spatial_block':str(groups[np.flatnonzero(d.index.to_numpy()==idx)[0]])}
   for model,p in probs.items(): rec['prob_'+model]=float(p[j])
   rows.append(rec)
 return pd.DataFrame(rows),pd.DataFrame(foldrows)
def bootstrap(pred,df,width,partition):
 rng=np.random.default_rng(SEED+int(width*1000)+(0 if partition=='raw_cluster' else 50000)); bx=np.floor((df.longitude.to_numpy()-35.5)/width).astype(int); by=np.floor((df.latitude.to_numpy()-32.2)/width).astype(int); groups=np.array([f'{x}:{y}' for x,y in zip(bx,by)])
 strata={}
 for region in sorted(df.macroregion.astype(str).unique()):
  ii=np.flatnonzero(df.macroregion.astype(str).to_numpy()==region); strata[region]=[np.flatnonzero((groups==g)&(df.macroregion.astype(str).to_numpy()==region)) for g in sorted(set(groups[ii]))]
 indexed=pred.set_index('row_index'); out=[]
 for rep in range(REPS):
  chosen=[]
  for blocks in strata.values():
   for draw in rng.integers(0,len(blocks),size=len(blocks)): chosen.extend(blocks[int(draw)].tolist())
  s=indexed.loc[chosen]; y=s.target_cluster2.to_numpy(int); p0=s.prob_geography_landcover.to_numpy()
  for model in list(MODELS)[1:]:
   p=s['prob_'+model].to_numpy(); out.append({'partition':partition,'block_width_deg':width,'replicate':rep+1,'comparison':model,'delta_auc':auc(y,p)-auc(y,p0),'delta_brier':float(np.mean((p-y)**2)-np.mean((p0-y)**2)),'sampled_rows':len(s)})
 return pd.DataFrame(out)
def main():
 ASSET.mkdir(parents=True,exist_ok=True)
 base=pd.read_csv(BASE); ev=pd.read_csv(EVENTS); ev=ev[(ev.configuration=='t1_consecutive') & (ev.threshold_mm_day==1.0) & (ev.gap_bridge_days==0)].copy()
 # Restrict to the same 23 complete winters used to construct the LST association labels.
 lst=pd.read_csv(LST); incomplete='2022-23'; lst_seasons=sorted(set(lst.season.astype(str))-{incomplete})
 if len(lst_seasons)!=23: raise RuntimeError(f'Expected 23 complete winters; got {len(lst_seasons)}')
 lst=lst[lst.season.astype(str).isin(lst_seasons)].copy()
 lst['season_event_key']=lst.season.astype(str).map(lambda x: f'{int(x[:4])}-{int(x[:4])+1}')
 seasons=sorted(lst.season_event_key.unique())
 ev=ev[ev.season.astype(str).isin(seasons)]
 if ev.duplicated(['cell_id','season']).any(): raise RuntimeError('Primary CHIRPS panel has duplicate cell-season rows')
 if lst.duplicated(['cell_id','season']).any(): raise RuntimeError('MODIS LST panel has duplicate cell-season rows')
 p=ev.groupby('cell_id').season_precip_mm.agg(['mean','std','count']).reset_index().rename(columns={'mean':'mean_wetseason_precip_mm','std':'precip_sd_mm','count':'precip_seasons'})
 p['precip_interannual_cv_pct']=100*p.precip_sd_mm/p.mean_wetseason_precip_mm
 t=lst.groupby('cell_id').agg(mean_day_lst_c=('day_lst_strict_mean_c','mean'),mean_night_lst_c=('night_lst_strict_mean_c','mean'),mean_day_night_difference_c=('day_night_strict_difference_c','mean'),lst_seasons=('season','nunique')).reset_index()
 climate=p.merge(t,on='cell_id',how='inner')
 df=base.merge(climate,on='cell_id',how='inner')
 if len(df)!=6967 or df.cell_id.nunique()!=6967: raise RuntimeError(f'Expected 6967 matched cells; got {len(df)}')
 if not (df.precip_seasons.eq(23).all() and df.lst_seasons.eq(23).all()): raise RuntimeError('Climate summaries do not all use 23 seasons')
 df.to_csv(ASSET/'cluster_climate_predictors.csv',index=False)
 preds=[]; folds=[]; boots=[]
 for width in WIDTHS:
  for part in ('raw_cluster','stability_cluster'):
   pr,fo=cv(df,part,width); preds.append(pr); folds.append(fo); boots.append(bootstrap(pr,df,width,part))
 pred=pd.concat(preds,ignore_index=True); fold=pd.concat(folds,ignore_index=True); boot=pd.concat(boots,ignore_index=True)
 summary=[]
 for (part,width),g in pred.groupby(['partition','block_width_deg']):
  y=g.target_cluster2.to_numpy(int); base_m=scores(y,g.prob_geography_landcover.to_numpy())
  for model in list(MODELS)[1:]:
   m=scores(y,g['prob_'+model].to_numpy()); b=boot[(boot.partition==part)&(boot.block_width_deg==width)&(boot.comparison==model)]
   summary.append({'partition':part,'block_width_deg':width,'comparison':model,'n_cells':len(g),'n_folds':FOLDS,'baseline_auc':base_m['auc'],'model_auc':m['auc'],'delta_auc':m['auc']-base_m['auc'],'baseline_brier':base_m['brier'],'model_brier':m['brier'],'delta_brier':m['brier']-base_m['brier'],'bootstrap_delta_auc_q025':b.delta_auc.quantile(.025),'bootstrap_delta_auc_q975':b.delta_auc.quantile(.975),'bootstrap_delta_brier_q025':b.delta_brier.quantile(.025),'bootstrap_delta_brier_q975':b.delta_brier.quantile(.975),'bootstrap_replicates':len(b)})
 summary=pd.DataFrame(summary)
 # Visualise incremental AUC with block-bootstrap intervals for each target partition.
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axes=plt.subplots(1,2,figsize=(12,5),sharey=True)
 labels={'plus_precipitation':'Precipitation','plus_thermal':'Thermal summaries','plus_precipitation_and_thermal':'Both'}
 for ax,part,title in zip(axes,('raw_cluster','stability_cluster'),('Raw-only partition','LOSO-stability partition')):
  sub=summary[summary.partition==part]
  xx=np.arange(3); offsets={0.5:-0.09,1.0:0.09}
  for width in WIDTHS:
   q=sub[sub.block_width_deg==width].set_index('comparison').loc[list(labels)]
   yy=q.delta_auc.to_numpy(); lo=yy-q.bootstrap_delta_auc_q025.to_numpy(); hi=q.bootstrap_delta_auc_q975.to_numpy()-yy
   ax.errorbar(xx+offsets[width],yy,yerr=np.vstack([np.maximum(lo,0),np.maximum(hi,0)]),fmt='o',capsize=4,label=f'{width:.1f}? blocks')
  ax.axhline(0,linestyle='--',linewidth=1); ax.set_xticks(xx,list(labels.values()),rotation=15); ax.set_title(title); ax.grid(axis='y',alpha=.2); ax.legend()
 axes[0].set_ylabel('Change in spatial out-of-fold ROC AUC\n(relative to geography + land cover)')
 fig.suptitle('Incremental predictive information from long-term climate summaries')
 fig.tight_layout(); fig.savefig(ROOT/'web'/'modis-lst-cluster-climate-spatial-cv.png',dpi=240,bbox_inches='tight'); plt.close(fig)
 summary.to_csv(ASSET/'cluster_climate_spatial_cv_summary.csv',index=False); fold.to_csv(ASSET/'cluster_climate_spatial_cv_fold_metrics.csv',index=False); pred.to_csv(ASSET/'cluster_climate_spatial_cv_oof_predictions.csv',index=False); boot.to_csv(ASSET/'cluster_climate_spatial_cv_block_bootstrap.csv',index=False)
 manifest={'question':'Do long-term wet-season precipitation and thermal summaries add spatially out-of-sample predictive information for the exploratory raw and LOSO-stability cluster labels?','cells':len(df),'complete_wet_seasons_event_format':seasons,'complete_lst_seasons':lst_seasons,'excluded_incomplete_lst_season':incomplete,'precipitation_source':'CHIRPS v3 RNL daily-event cell-season metrics; season_precip_mm, primary t1_consecutive configuration; used only as seasonal total aggregation','thermal_source':'MOD11A2.061 strict-QA day/night LST aggregated to CHIRPS 0.05-degree cell footprints; arithmetic mean of 23 complete winter cell-season summaries','feature_sets':MODELS,'model':'ridge-regularised logistic regression; L2=1.0; numeric predictors standardised within each training fold','spatial_cv':{'method':'five-fold spatially grouped CV; all cells in a geographic block held out together','block_widths_degrees':list(WIDTHS),'folds':FOLDS,'seed':SEED},'bootstrap':{'method':'macroregion-stratified spatial block resampling of out-of-fold predictions; compare each augmented model with geography+landcover baseline','replicates_per_partition_width_comparison':REPS,'models_refit':False,'seed':SEED},'limitations':['The cluster labels were constructed from temporal associations that include LST/NDVI; adding long-term LST summaries is therefore potentially circular and is a descriptive sensitivity test, not independent validation.','CHIRPS precipitation is a gridded satellite-gauge product, not independent local gauge observations; long-term mean and CV summarize the same product family used to construct event metrics.','The precipitation predictor is a 23-winter mean and interannual coefficient of variation, not an independent climate normal.','Thermal and precipitation summaries use the same 23 complete winters as the underlying association features.','Bootstrap intervals resample fixed out-of-fold predictions and do not include model-refitting uncertainty.','Residual spatial dependence may remain between neighbouring held-out blocks.','Cluster labels are exploratory statistical partitions, not validated climate or environmental zones.','MODIS LST is surface skin temperature, not 2-m air temperature.']}
 (ASSET/'cluster_climate_spatial_cv_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 report=['# Spatially blocked test of long-term climate predictors for exploratory LST pattern clusters','','## Question and design','','This analysis tests whether long-term wet-season precipitation and land-surface-temperature summaries add out-of-sample predictive information about the raw-only and leave-one-season-out (LOSO) stability cluster labels, beyond macroregion and dominant footprint land cover. The labels are exploratory statistical partitions, not independently validated climate zones.','','All predictors are aggregated over the same 23 complete winters used by the underlying cellwise association features; the incomplete 2022–23 MODIS LST winter is excluded. Precipitation predictors are the 23-winter mean October–April CHIRPS seasonal total and its interannual coefficient of variation. Thermal predictors are 23-winter means of strict-QA MODIS daytime LST, nighttime LST and their difference, aggregated to CHIRPS 0.05-degree cells.','','Four ridge-logistic feature sets are compared: macroregion + dominant land cover (baseline); baseline + precipitation; baseline + thermal summaries; and baseline + both precipitation and thermal summaries. Five-fold spatially grouped cross-validation holds all cells in each 0.5-degree or 1.0-degree block together. Numeric predictors are standardised within training folds only. A 500-replicate macroregion-stratified spatial block bootstrap resamples the fixed out-of-fold predictions; it does not refit models.','','## Results','',summary.to_markdown(index=False,floatfmt='.4f'),'','![Incremental spatial cross-validated AUC from climate summaries](modis-lst-cluster-climate-spatial-cv.png)','','## Interpretation','','The precipitation-only model increases raw-partition AUC by about 0.048 at both block widths, with block-bootstrap intervals above zero; its Brier score also improves. For the LOSO-stability partition, precipitation alone produces essentially no AUC gain at either width, and intervals span zero. Thus, long-term CHIRPS seasonal-total summaries help distinguish the raw-only labels in this predictive setup, but do not explain the stability partition. This is not independent gauge validation because the precipitation summaries and event metrics derive from the CHIRPS product family.','','The thermal-only model increases LOSO-stability AUC by about 0.050 at 0.5-degree blocks and 0.035 at 1-degree blocks, with both bootstrap intervals above zero. The combined precipitation-plus-thermal model also improves stability-partition AUC at both widths. However, the target labels were constructed from cellwise association features that include MODIS LST/NDVI, so thermal predictor gains are potentially circular and must not be presented as independent validation or discovery of physical climate zones.','','For the raw-only partition, thermal-only AUC gains are smaller (about 0.032 at 0.5 degrees and 0.028 at 1 degree); the 1-degree bootstrap interval includes zero. Adding both precipitation and thermal summaries gives the largest raw-only gains (about 0.061?0.063) and improves Brier scores at both widths. These results describe prediction of the existing statistical labels, not causal climate controls.','','A positive AUC change indicates improved ranking; a negative Brier change indicates improved probability accuracy. The block-bootstrap intervals condition on fixed out-of-fold predictions and do not include model-refitting uncertainty. Compare both spatial scales and both partitions rather than selecting a single favourable result.','','## Important independence and interpretation limits','','The thermal predictors are not independent validation: the cluster labels were derived from cellwise temporal association features that include MODIS LST and NDVI. Long-term mean LST is a different summary from those temporal correlations, but it is still drawn from the same thermal product and period, so predictive gains may partly reflect shared information. The precipitation summaries also use CHIRPS, the product family underlying the rainfall-event features; they are not independent gauge validation.','','CHIRPS precipitation is a gridded satellite-gauge product and the study does not have a dense local gauge network for independent validation. MODIS LST is land-surface skin temperature, not 2-m air temperature. The spatial block bootstrap conditions on fitted out-of-fold predictions and omits model-refitting uncertainty; spatial dependence can remain across neighbouring blocks. Only additive linear numeric effects were tested. These results do not establish causal climate controls or validated environmental regions.','','## Reproducibility','','Script: `src/analyze_modis_lst_cluster_climate_spatial_cv.py`. Inputs: national cell assignments, primary CHIRPS cell-season event metrics, and strict-QA MOD11A2 cell-season summaries. Predictor table, fold metrics, out-of-fold predictions, bootstrap records and manifest are under `assets/modis_lst_multivariate_patterns/`.']
 (ROOT/'web'/'MODIS_LST_CLUSTER_CLIMATE_SPATIAL_CV.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
 print('COMPLETE SEASONS',len(seasons),seasons); print('LST SEASONS',lst_seasons); print('PREDICTOR N',len(df)); print(summary.to_string(index=False),flush=True)
if __name__=='__main__': main()
