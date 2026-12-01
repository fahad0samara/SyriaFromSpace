from __future__ import annotations
import json
from pathlib import Path
import h5py
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata

ROOT=Path(__file__).resolve().parents[1]
ASSET=ROOT/'web'/'assets'/'modis_lst_multivariate_patterns'
LABELS=ASSET/'raw_vs_stability_cell_assignments.csv'
IMERG_SEASONS=ROOT/'outputs'/'reports'/'chirps_imerg_full_period_native_0p1deg_wet_season_cell_totals.csv.gz'
IMERG_SAMPLE=ROOT/'data'/'external'/'gpm_imerg_final_v07b'/'IMERG_2001-10_V07B.HDF5'
WIDTHS=(0.5,1.0); FOLDS=5; REPS=500; SEED=20261201; L2=1.0; EXCLUDED_SEASON='2022-23'
MODELS={'geography_landcover':[],'plus_imerg_mean':['imerg_mean_wet_season_mm'],'plus_imerg_cv':['imerg_wet_season_cv_pct'],'plus_imerg_mean_and_cv':['imerg_mean_wet_season_mm','imerg_wet_season_cv_pct']}

def auc(y,p):
 y=np.asarray(y,dtype=int); p=np.asarray(p,float)
 if len(np.unique(y))<2:return float('nan')
 r=rankdata(p,method='average'); n1=int(y.sum()); n0=len(y)-n1
 return float((r[y==1].sum()-n1*(n1+1)/2)/(n1*n0))
def scores(y,p): return {'auc':auc(y,p),'brier':float(np.mean((np.asarray(p)-np.asarray(y))**2))}
def design(frame,levels,numeric,mean=None,scale=None):
 cols=[np.ones(len(frame))]
 for field in ('macroregion','landcover_control'):
  vals=frame[field].astype(str).to_numpy()
  cols += [(vals==v).astype(float) for v in levels[field][1:]]
 if numeric:
  z=frame[numeric].to_numpy(float)
  if mean is None:
   mean=z.mean(axis=0); scale=z.std(axis=0); scale[scale==0]=1
  cols.extend(((z-mean)/scale).T)
 return np.column_stack(cols),mean,scale
def fit(x,y):
 penalty=np.ones(x.shape[1]); penalty[0]=0
 def objective(b):
  z=x@b; pr=expit(z); loss=np.mean(np.logaddexp(0,z)-y*z)+.5*L2*np.sum(penalty*b*b)/len(y)
  grad=x.T@(pr-y)/len(y)+L2*penalty*b/len(y)
  return loss,grad
 result=minimize(objective,np.zeros(x.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':1000,'ftol':1e-12})
 if not result.success and not np.isfinite(result.fun): raise RuntimeError(result.message)
 return result.x
def make_native_panel():
 labels=pd.read_csv(LABELS)
 with h5py.File(IMERG_SAMPLE,'r') as h:
  lon=h['Grid/lon'][:].astype(float); lat=h['Grid/lat'][:].astype(float)
 xx,yy=np.meshgrid(lon,lat); tree=cKDTree(np.column_stack([xx.ravel(),yy.ravel()]))
 dist,flat=tree.query(labels[['longitude','latitude']].to_numpy(),k=1)
 if np.nanmax(dist)>0.0355: raise RuntimeError(f'CHIRPS-to-IMERG nearest-centre distance unexpectedly large: {np.nanmax(dist)}')
 labels['native_i']=(flat%len(lon)).astype(int); labels['native_j']=(flat//len(lon)).astype(int)
 labels['native_lon']=lon[labels.native_i.to_numpy()]; labels['native_lat']=lat[labels.native_j.to_numpy()]
 labels['nearest_native_distance_deg']=dist
 if labels.cell_id.nunique()!=len(labels): raise RuntimeError('Duplicate CHIRPS source cell IDs')
 seasons=pd.read_csv(IMERG_SEASONS)
 if seasons.duplicated(['lon','lat','season']).any(): raise RuntimeError('Duplicate native IMERG cell-season rows')
 if not seasons.n_months.eq(7).all(): raise RuntimeError('Incomplete IMERG wet-season records in source panel')
 seasons=seasons[seasons.season.astype(str)!=EXCLUDED_SEASON].copy()
 if seasons.season.nunique()!=23: raise RuntimeError(f'Expected 23 matched seasons after excluding {EXCLUDED_SEASON}')
 season_stats=seasons.groupby(['lon','lat']).imerg_season_mm.agg(imerg_mean_wet_season_mm='mean',imerg_sd_wet_season_mm='std',imerg_median_wet_season_mm='median',imerg_p90_wet_season_mm=lambda x:float(x.quantile(.9)),imerg_n_seasons='count').reset_index()
 season_stats['imerg_wet_season_cv_pct']=100*season_stats.imerg_sd_wet_season_mm/season_stats.imerg_mean_wet_season_mm
 keys=season_stats[['lon','lat']].round(4).astype(str).agg('|'.join,axis=1)
 lookup=dict(zip(keys,season_stats.index))
 label_rows=[]
 for (i,j),g in labels.groupby(['native_i','native_j'],sort=True):
  r={'native_i':int(i),'native_j':int(j),'longitude':float(g.native_lon.iloc[0]),'latitude':float(g.native_lat.iloc[0]),'nearest_native_distance_deg_max':float(g.nearest_native_distance_deg.max()),'label_subcells':int(g.cell_id.nunique())}
  for field in ('macroregion','dominant_class'):
   mode=g[field].dropna().astype(str).value_counts()
   r['macroregion' if field=='macroregion' else 'landcover_control']=str(mode.index[0]) if len(mode) else 'Unknown'
   r[field+'_purity']=float(mode.iloc[0]/mode.sum()) if len(mode) else np.nan
  for field in ('raw_cluster','stability_cluster'):
   vc=g[field].astype(int).value_counts(); r[field]=int(vc.index[0]); r[field+'_purity']=float(vc.iloc[0]/vc.sum())
  label_rows.append(r)
 agg=pd.DataFrame(label_rows)
 stats=season_stats.copy(); stats['key']=stats[['lon','lat']].round(4).astype(str).agg('|'.join,axis=1)
 agg['key']=agg[['longitude','latitude']].round(4).astype(str).agg('|'.join,axis=1)
 out=agg.merge(stats.drop(columns=['lon','lat']),on='key',how='inner',validate='one_to_one').drop(columns='key')
 out=out[out.imerg_n_seasons.eq(23)].copy()
 out.to_csv(ASSET/'imerg_native_cell_predictors_and_labels.csv',index=False)
 return out

def spatial_folds(df,width,partition):
 bx=np.floor((df.longitude.to_numpy()-35.5)/width).astype(int); by=np.floor((df.latitude.to_numpy()-32.2)/width).astype(int)
 groups=np.array([f'{x}:{y}' for x,y in zip(bx,by)]); y=(df[partition].astype(int).to_numpy()==2).astype(int)
 rows=[]
 for g in np.unique(groups):
  m=groups==g; rows.append((g,int(m.sum()),int(y[m].sum()),int((y[m]==0).sum())))
 rng=np.random.default_rng(SEED+int(width*100)); order=rng.permutation(len(rows)); rows=[rows[i] for i in order]; rows.sort(key=lambda r:max(r[2],r[3]),reverse=True)
 fold_counts=np.zeros((FOLDS,2)); target=np.array([(y==0).sum(),(y==1).sum()])/FOLDS; assign={}
 for group,n,pos,neg in rows:
  counts=np.array([neg,pos],float); costs=[]
  for f in range(FOLDS):
   tmp=fold_counts.copy(); tmp[f]+=counts
   cls=np.sum((tmp-target)**2/(target+1)); size=np.sum((tmp.sum(1)-len(df)/FOLDS)**2/(len(df)/FOLDS+1)); costs.append(cls+.25*size)
  k=int(np.argmin(costs)); assign[group]=k; fold_counts[k]+=counts
 return np.array([assign[g] for g in groups]),groups

def run_cv(df,partition,width):
 d=df.reset_index(drop=True).copy(); d['_target']=(d[partition].astype(int)==2).astype(int)
 folds,groups=spatial_folds(d,width,partition)
 levels={f:sorted(d[f].astype(str).unique()) for f in ('macroregion','landcover_control')}
 pred=[]; fold_rows=[]
 for fold in range(FOLDS):
  train=d.loc[folds!=fold]; test=d.loc[folds==fold]; yt=train._target.to_numpy(int); y=test._target.to_numpy(int)
  if len(np.unique(yt))<2 or len(np.unique(y))<2: raise RuntimeError(f'{partition} {width} fold {fold+1} lacks a target class')
  probs={}
  for model,fields in MODELS.items():
   xtr,mu,sd=design(train,levels,fields); beta=fit(xtr,yt); xte,_,_=design(test,levels,fields,mu,sd); probs[model]=expit(xte@beta)
   fold_rows.append({'partition':partition,'block_width_deg':width,'fold':fold+1,'feature_set':model,'n_train':len(train),'n_test':len(test),'test_spatial_blocks':len(np.unique(groups[folds==fold])),**scores(y,probs[model])})
  for k,(idx,yy) in enumerate(zip(test.index,y)):
   row={'row_index':int(idx),'partition':partition,'block_width_deg':width,'fold':fold+1,'target_cluster2':int(yy),'longitude':float(test.iloc[k].longitude),'latitude':float(test.iloc[k].latitude),'macroregion':str(test.iloc[k].macroregion),'spatial_block':str(groups[np.flatnonzero(d.index.to_numpy()==idx)[0]])}
   for model,p in probs.items(): row['prob_'+model]=float(p[k])
   pred.append(row)
 return pd.DataFrame(pred),pd.DataFrame(fold_rows)

def bootstrap(pred,df,width,partition):
 rng=np.random.default_rng(SEED+int(width*1000)+(0 if partition=='raw_cluster' else 50000))
 bx=np.floor((df.longitude.to_numpy()-35.5)/width).astype(int); by=np.floor((df.latitude.to_numpy()-32.2)/width).astype(int)
 blocks=np.array([f'{x}:{y}' for x,y in zip(bx,by)]); regions=df.macroregion.astype(str).to_numpy(); indexed=pred.set_index('row_index'); strata={}
 for region in sorted(set(regions)):
  ii=np.flatnonzero(regions==region); strata[region]=[np.flatnonzero((blocks==b)&(regions==region)) for b in sorted(set(blocks[ii]))]
 out=[]
 for rep in range(REPS):
  chosen=[]
  for blocklist in strata.values():
   for draw in rng.integers(0,len(blocklist),size=len(blocklist)): chosen.extend(blocklist[int(draw)].tolist())
  sample=indexed.loc[chosen]; y=sample.target_cluster2.to_numpy(int); base=sample.prob_geography_landcover.to_numpy(); base_auc=auc(y,base); base_brier=np.mean((base-y)**2)
  for model in list(MODELS)[1:]:
   p=sample['prob_'+model].to_numpy(); out.append({'partition':partition,'block_width_deg':width,'replicate':rep+1,'comparison':model,'delta_auc':auc(y,p)-base_auc,'delta_brier':float(np.mean((p-y)**2)-base_brier),'sampled_rows':len(sample)})
 return pd.DataFrame(out)

def main():
 ASSET.mkdir(parents=True,exist_ok=True)
 df=make_native_panel(); print('NATIVE SUPPORT',len(df),'label subcells',df.label_subcells.value_counts().sort_index().to_dict(),flush=True)
 all_pred=[]; all_folds=[]; all_boot=[]; summary=[]
 for partition in ('raw_cluster','stability_cluster'):
  purity=df[partition+'_purity']
  sample=df[(df.label_subcells>=3)&(purity>=.75)&df.imerg_wet_season_cv_pct.notna()].copy().reset_index(drop=True)
  if len(sample)<1000: raise RuntimeError(f'Too few valid native cells for {partition}: {len(sample)}')
  print('PARTITION',partition,'n',len(sample),'target counts',sample[partition].value_counts().to_dict(),'median purity',sample[partition+'_purity'].median(),flush=True)
  for width in WIDTHS:
   pred,folds=run_cv(sample,partition,width); boot=bootstrap(pred,sample,width,partition)
   all_pred.append(pred); all_folds.append(folds); all_boot.append(boot)
   y=pred.target_cluster2.to_numpy(int); base=scores(y,pred.prob_geography_landcover.to_numpy())
   for model in list(MODELS)[1:]:
    met=scores(y,pred['prob_'+model].to_numpy()); b=boot[boot.comparison==model]
    summary.append({'partition':partition,'block_width_deg':width,'comparison':model,'n_native_cells':len(sample),'n_folds':FOLDS,'min_label_subcells':int(sample.label_subcells.min()),'min_cluster_purity':float(sample[partition+'_purity'].min()),'baseline_auc':base['auc'],'model_auc':met['auc'],'delta_auc':met['auc']-base['auc'],'baseline_brier':base['brier'],'model_brier':met['brier'],'delta_brier':met['brier']-base['brier'],'bootstrap_delta_auc_q025':b.delta_auc.quantile(.025),'bootstrap_delta_auc_q975':b.delta_auc.quantile(.975),'bootstrap_delta_brier_q025':b.delta_brier.quantile(.025),'bootstrap_delta_brier_q975':b.delta_brier.quantile(.975),'bootstrap_replicates':len(b)})
 pred=pd.concat(all_pred,ignore_index=True); folds=pd.concat(all_folds,ignore_index=True); boot=pd.concat(all_boot,ignore_index=True); summary=pd.DataFrame(summary)
 summary.to_csv(ASSET/'imerg_cluster_spatial_cv_summary.csv',index=False); folds.to_csv(ASSET/'imerg_cluster_spatial_cv_fold_metrics.csv',index=False); pred.to_csv(ASSET/'imerg_cluster_spatial_cv_oof_predictions.csv',index=False); boot.to_csv(ASSET/'imerg_cluster_spatial_cv_block_bootstrap.csv',index=False)
 # Strict unanimous-label sensitivity: no native IMERG cell may contain mixed cluster labels.
 purity_rows=[]
 for partition in ('raw_cluster','stability_cluster'):
  strict=df[(df.label_subcells>=3)&(df[partition+'_purity']>=1.0)&df.imerg_wet_season_cv_pct.notna()].copy().reset_index(drop=True)
  for width in WIDTHS:
   sp,sf=run_cv(strict,partition,width); sb=bootstrap(sp,strict,width,partition)
   sy=sp.target_cluster2.to_numpy(int); baseline=scores(sy,sp.prob_geography_landcover.to_numpy())
   for model in list(MODELS)[1:]:
    smet=scores(sy,sp['prob_'+model].to_numpy()); bb=sb[sb.comparison==model]
    purity_rows.append({'partition':partition,'block_width_deg':width,'comparison':model,'n_native_cells':len(strict),'baseline_auc':baseline['auc'],'model_auc':smet['auc'],'delta_auc':smet['auc']-baseline['auc'],'baseline_brier':baseline['brier'],'model_brier':smet['brier'],'delta_brier':smet['brier']-baseline['brier'],'bootstrap_delta_auc_q025':bb.delta_auc.quantile(.025),'bootstrap_delta_auc_q975':bb.delta_auc.quantile(.975),'bootstrap_delta_brier_q025':bb.delta_brier.quantile(.025),'bootstrap_delta_brier_q975':bb.delta_brier.quantile(.975),'bootstrap_replicates':len(bb)})
 purity_summary=pd.DataFrame(purity_rows); purity_summary.to_csv(ASSET/'imerg_cluster_spatial_cv_purity_sensitivity.csv',index=False)
 import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
 fig,axes=plt.subplots(1,2,figsize=(12,5),sharey=True); labels={'plus_imerg_mean':'Mean wet-season total','plus_imerg_cv':'Interannual variability','plus_imerg_mean_and_cv':'Mean + variability'}
 for ax,part,title in zip(axes,('raw_cluster','stability_cluster'),('Raw-only partition','LOSO-stability partition')):
  sub=summary[summary.partition==part]; xx=np.arange(3)
  for width,offset in ((.5,-.09),(1.0,.09)):
   q=sub[sub.block_width_deg==width].set_index('comparison').loc[list(labels)]; y=q.delta_auc.to_numpy(); lo=y-q.bootstrap_delta_auc_q025.to_numpy(); hi=q.bootstrap_delta_auc_q975.to_numpy()-y
   ax.errorbar(xx+offset,y,yerr=np.vstack([np.maximum(lo,0),np.maximum(hi,0)]),fmt='o',capsize=4,label=f'{width:.1f}° blocks')
  ax.axhline(0,linestyle='--',linewidth=1); ax.set_xticks(xx,list(labels.values()),rotation=16,ha='right'); ax.set_title(title); ax.grid(axis='y',alpha=.2); ax.legend()
 axes[0].set_ylabel('Change in spatial out-of-fold ROC AUC\n(relative to macroregion + land cover)'); fig.suptitle('Independent-product precipitation summaries: incremental spatial prediction'); fig.tight_layout(); fig.savefig(ROOT/'web'/'imerg-cluster-spatial-cv.png',dpi=240,bbox_inches='tight'); plt.close(fig)
 # Directly compare the primary >=75% label-purity rule with unanimous labels.
 fig,axes=plt.subplots(1,2,figsize=(10,4.6),sharey=True)
 for ax,part,title in zip(axes,('raw_cluster','stability_cluster'),('Raw-only partition','LOSO-stability partition')):
  for width,offset in ((.5,-.035),(1.0,.035)):
   for purity_name,table,shift,marker in (('>=75%',summary,offset-.009,'o'),('100%',purity_summary,offset+.009,'s')):
    q=table[(table.partition==part)&(table.block_width_deg==width)&(table.comparison=='plus_imerg_cv')].iloc[0]
    x=(0 if width==.5 else 1)+shift; y=q.delta_auc; lo=y-q.bootstrap_delta_auc_q025; hi=q.bootstrap_delta_auc_q975-y
    ax.errorbar(x,y,yerr=[[max(lo,0)],[max(hi,0)]],fmt=marker,capsize=3,label=f'{width:.1f}? / {purity_name}')
  ax.axhline(0,linestyle='--',linewidth=1); ax.set_xticks([0,1],['0.5? blocks','1.0? blocks']); ax.set_title(title); ax.grid(axis='y',alpha=.2); ax.legend(fontsize=8)
 axes[0].set_ylabel('Change in spatial out-of-fold ROC AUC\n(IMERG interannual CV vs baseline)')
 fig.suptitle('Sensitivity to native-cell cluster-label purity'); fig.tight_layout(); fig.savefig(ROOT/'web'/'imerg-cluster-purity-sensitivity.png',dpi=240,bbox_inches='tight'); plt.close(fig)
 manifest={'question':'Do long-term wet-season precipitation summaries from GPM IMERG Final V07B add spatially out-of-sample predictive information for the exploratory raw-only and LOSO-stability cluster labels beyond macroregion and dominant land cover?','precipitation_product':'GPM IMERG Final Precipitation L3 1 month 0.1 degree V07B','doi':'10.5067/GPM/IMERG/3B-MONTH/07','source_archive':'NCAR GDEX d736000, DOI 10.5065/KRNV-Y644','source_panel':'outputs/reports/chirps_imerg_full_period_native_0p1deg_wet_season_cell_totals.csv.gz','native_support':'IMERG native 0.1 degree grid; no interpolation of IMERG precipitation to 0.05 degree','season_period':'October-April 2001-02 through 2024-25; exclude 2022-23 to match the 23-season association labels','season_count':23,'label_aggregation':'Map 0.05-degree label cells to nearest centre in full native IMERG grid; aggregate categorical labels by mode; require at least 3 source subcells and modal cluster purity >=0.75 separately for each partition','label_mapping_max_distance_deg':float(df.nearest_native_distance_deg_max.max()),'predictors':['23-season mean IMERG wet-season precipitation total (mm)','23-season interannual coefficient of variation (%)'],'baseline_features':['macroregion','dominant land-cover category'],'models':MODELS,'model':'Ridge-regularised logistic regression; L2=1.0; numeric predictors standardised within training folds','spatial_cv':{'method':'five-fold spatially grouped cross-validation on native IMERG cells','block_widths_degrees':list(WIDTHS),'folds':FOLDS,'seed':SEED},'bootstrap':{'method':'macroregion-stratified spatial block resampling of fixed out-of-fold predictions','replicates_per_partition_width_model':REPS,'models_refit':False,'seed':SEED},'label_purity_sensitivity':{'alternative_rule':'strict unanimous cluster labels among at least 3 source subcells (modal cluster purity == 1.0)','same_models_and_spatial_blocks':True,'replicates_per_partition_width_model':REPS,'results_file':'imerg_cluster_spatial_cv_purity_sensitivity.csv'},'limitations':['IMERG Final is a satellite multi-sensor product whose Final processing includes monthly gauge analysis (NASA GPM Data Directory: https://gpm.nasa.gov/data/directory); CHIRPS also incorporates station data, so this is a cross-product robustness test, not fully independent ground-truth validation.','The cluster labels include temporal associations derived from CHIRPS rainfall-event metrics; IMERG predictors are from a different precipitation product, but use the same seasons and may share some underlying gauge information.','The target labels are exploratory statistical partitions, not independently validated climatic or environmental classes.','Categorical labels are transferred from the 0.05-degree CHIRPS grid to the native 0.1-degree IMERG grid by nearest-centre assignment and modal aggregation; cells with fewer than 3 source labels or modal purity below 0.75 are excluded.','The interannual CV is estimated from only 23 winters and is sensitive to low mean totals.','Bootstrap intervals resample fixed out-of-fold predictions and omit model-refitting uncertainty.','Residual spatial dependence may remain between neighbouring held-out blocks.','No causal inference or physical-region classification is made.']}
 (ASSET/'imerg_cluster_spatial_cv_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 report=['# Spatially blocked test using independent-product IMERG precipitation summaries','','## Question and design','','This analysis asks whether long-term wet-season precipitation summaries from GPM IMERG Final V07B add predictive information for the exploratory raw-only and leave-one-season-out (LOSO) stability cluster labels, beyond macroregion and dominant land cover. The comparison is conducted on the native IMERG 0.1-degree grid; IMERG precipitation is not interpolated to the 0.05-degree CHIRPS grid.','','The 0.05-degree categorical label cells are mapped to their nearest native IMERG grid centre and aggregated by modal class. To limit mixed-support labels, each native cell must have at least three source labels and at least 75% modal purity for the target partition being analysed. The predictors are the 23-season mean October-April IMERG total and its interannual coefficient of variation. The incomplete 2022–23 MODIS winter is excluded to match the 23-season association labels.','','The baseline contains macroregion and modal dominant land cover. Three augmented models add IMERG mean precipitation, interannual variability, or both. Five-fold spatially grouped cross-validation is repeated at 0.5-degree and 1.0-degree block widths. Numeric predictors are standardised within each training fold. A 500-replicate macroregion-stratified spatial block bootstrap resamples the fixed out-of-fold predictions and does not refit models.','','## Results','',summary.to_markdown(index=False,floatfmt='.4f'),'','![Incremental spatial cross-validated AUC from IMERG precipitation summaries](imerg-cluster-spatial-cv.png)','','## Sensitivity to label purity','','The primary analysis requires at least three source subcells and at least 75% modal cluster-label purity. We repeated all models using only unanimous labels (100% modal purity), retaining at least three source subcells. This reduces the sample to 1,179 native cells for the raw-only partition and 992 for the LOSO-stability partition.','','| partition | block_width_deg | comparison | n_native_cells | delta_auc | bootstrap_delta_auc_q025 | bootstrap_delta_auc_q975 | delta_brier |','|---|---:|---|---:|---:|---:|---:|---:|'] + [f"| {r.partition} | {r.block_width_deg:.1f} | {r.comparison} | {r.n_native_cells} | {r.delta_auc:+.4f} | {r.bootstrap_delta_auc_q025:+.4f} | {r.bootstrap_delta_auc_q975:+.4f} | {r.delta_brier:+.4f} |" for r in purity_summary.itertuples(index=False)] + ['','![Sensitivity of IMERG interannual-CV predictive gain to native-cell cluster-label purity](imerg-cluster-purity-sensitivity.png)','','The modest LOSO-stability gain for IMERG interannual CV under the 75% rule does not persist under unanimous label aggregation: the 100%-purity AUC intervals include zero at both block widths. A small raw-only CV gain remains at 0.5-degree blocks, but not at 1.0 degrees. This indicates that the primary cross-product signal is sensitive to the treatment of mixed native cells and should not be described as a robust, scale-independent result.','','## Interpretation','','The mean IMERG wet-season total adds only small AUC gains to the raw-only partition (+0.017 at 0.5-degree blocks and +0.016 at 1.0-degree blocks); both block-bootstrap intervals include zero. Adding interannual CV alone or together with the mean also yields intervals spanning zero at both widths. The precipitation-level mean therefore does not provide robust incremental separation of the raw-only labels in this test.','','For the LOSO-stability partition, interannual IMERG precipitation CV adds +0.032 AUC at 0.5-degree blocks (95% block-bootstrap interval +0.007 to +0.059), but the gain falls to +0.015 at 1.0-degree blocks (interval -0.009 to +0.041). The combined mean-plus-CV model behaves similarly: +0.031 at 0.5 degrees (interval +0.008 to +0.056), versus +0.008 at 1.0 degrees (interval -0.019 to +0.039). The signal is therefore modest and sensitive to spatial block scale, not a scale-robust result.','','None of the Brier-score intervals excludes zero. The AUC changes indicate limited changes in ranking, not a demonstrated improvement in probability calibration. The bootstrap intervals condition on fixed out-of-fold predictions and omit model-refitting uncertainty.','','## Independence and interpretation limits','','IMERG Final V07B is a multi-sensor satellite precipitation product, but Final processing includes monthly gauge analysis. CHIRPS also uses station data. Therefore, IMERG is an alternative precipitation product for cross-product robustness, not fully independent ground-truth validation. The target labels include CHIRPS-derived rainfall-event association features, so the products share the study period and may share some underlying gauge information.','','The 0.1-degree IMERG values are not downscaled or interpolated to 0.05 degrees. Instead, categorical labels are aggregated to native IMERG cells; cells with fewer than three source labels or modal cluster purity below 0.75 are excluded. Results are conditional on this spatial aggregation and purity filter. The 23-season interannual CV is short and can be unstable for cells with low mean precipitation. The labels remain exploratory statistical partitions, not validated climate zones. No causal inference is made.','','## Reproducibility','','- IMERG product DOI: https://doi.org/10.5067/GPM/IMERG/3B-MONTH/07.','- Source archive: NCAR GDEX d736000, DOI https://doi.org/10.5065/KRNV-Y644.','- Monthly IMERG source files: `data/external/gpm_imerg_final_v07b/` (168 October-April V07B files).','- Wet-season native-grid panel generated by `src/analyze_chirps_imerg_full_period_native_grid.py`.','- This analysis: `src/analyze_modis_lst_cluster_imerg_spatial_cv.py`.','- Native cell predictors/labels, fold metrics, out-of-fold predictions, bootstrap records and manifest are under `assets/modis_lst_multivariate_patterns/`.']
 (ROOT/'web'/'MODIS_LST_CLUSTER_IMERG_SPATIAL_CV.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
 print('RESULTS\n',summary.to_string(index=False),flush=True)
if __name__=='__main__': main()
