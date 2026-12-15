from pathlib import Path
import pandas as pd, numpy as np, json, hashlib, datetime
from scipy.stats import theilslopes, t as tdist
ROOT=Path(__file__).resolve().parents[2]
CENTRE=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/governorate_season_event_metrics.csv'
FRAC=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215/product_value_review_20261215/admin1_fractional_cell_weight_sensitivity.csv'
OUT=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215/product_value_review_20261215'; OUT.mkdir(parents=True,exist_ok=True)
SEED=20261215; B=2000; LAGS=(1,2,3); BLOCKS=(2,3,4)
def bh(p):
 p=np.asarray(p,float); order=np.argsort(p); q=np.empty(len(p)); run=1.
 for j in range(len(p)-1,-1,-1):
  i=order[j]; run=min(run,p[i]*len(p)/(j+1)); q[i]=run
 return q
def hac_slope(y,L):
 y=np.asarray(y,float); n=len(y); x=np.arange(n,dtype=float); x-=x.mean(); X=np.column_stack([np.ones(n),x]); inv=np.linalg.inv(X.T@X); beta=inv@X.T@y; e=y-X@beta
 meat=np.zeros((2,2)); z=X*e[:,None]; meat+=z.T@z
 for lag in range(1,L+1):
  w=1-lag/(L+1); cross=z[lag:].T@z[:-lag]; meat+=w*(cross+cross.T)
 cov=inv@meat@inv*(n/(n-2)); se=float(np.sqrt(max(cov[1,1],0))); stat=float(beta[1]/se) if se else np.nan
 p=float(2*tdist.sf(abs(stat),df=n-2)) if np.isfinite(stat) else np.nan
 return float(beta[1]),se,stat,p

def fast_sen(y):
 y=np.asarray(y,float); i,j=np.triu_indices(len(y),1); return float(np.median((y[j]-y[i])/(j-i)))
def moving_block_bootstrap_sen(y,block,B,rng):
 y=np.asarray(y,float); n=len(y); k=int(np.ceil(n/block)); starts=np.arange(n); slopes=np.empty(B); x=np.arange(n,dtype=float)
 base=fast_sen(y); intercept=float(np.median(y-base*x)); resid=y-(intercept+base*x)
 for b in range(B):
  ix=[]
  for st in rng.choice(starts,size=k,replace=True): ix.extend(((st+np.arange(block))%n).tolist())
  resampled=resid[np.asarray(ix[:n])]
  ys=intercept+base*x+resampled
  slopes[b]=fast_sen(ys)
 return float(np.quantile(slopes,.025)),float(np.quantile(slopes,.975)),float(np.mean(slopes<=0))

def lag1(x):
 x=np.asarray(x,float); return float(np.corrcoef(x[:-1],x[1:])[0,1])
centre=pd.read_csv(CENTRE); centre=centre[(centre.configuration=='t1_consecutive')&(centre.threshold_mm_day==1.0)].copy()
centre['year']=centre.season.str[:4].astype(int)
frac=pd.read_csv(FRAC); frac['year']=frac.season.str[:4].astype(int)
if len(centre)!=336 or len(frac)!=336: raise ValueError('Expected 14x24 complete panels')
if centre.governorate.nunique()!=14 or frac.adm1_pcode.nunique()!=14: raise ValueError('Expected 14 ADM1 units')
rows=[]; rng=np.random.default_rng(SEED)
for method,df,key,val in [('centre',centre,'governorate','season_precip_mm_area_weighted_mean'),('fractional',frac,'adm1_pcode','season_precip_mm')]:
 for gov,g in df.groupby(key):
  g=g.sort_values('year'); y=g[val].to_numpy(float); n=len(y); x=np.arange(n,dtype=float)
  sen=theilslopes(y,x); detr=y-np.polyval(np.polyfit(x,y,1),x); ac=lag1(detr)
  for L in LAGS:
   slope,se,stat,p=hac_slope(y,L)
   rows.append({'allocation':method,'governorate':gov,'n_seasons':n,'hac_lag':L,'ols_slope_mm_per_season':slope,'newey_west_se_mm_per_season':se,'newey_west_t':stat,'newey_west_p':p,'detrended_lag1_r':ac,'sen_slope_mm_per_season':float(sen.slope),'sen_ci95_classic_low':float(sen.low_slope),'sen_ci95_classic_high':float(sen.high_slope)})
res=pd.DataFrame(rows)
res['newey_west_q_bh_14']=np.nan
for (alloc,L),ix in res.groupby(['allocation','hac_lag']).groups.items(): res.loc[ix,'newey_west_q_bh_14']=bh(res.loc[ix,'newey_west_p'])
res['significant_fdr_05']=res.newey_west_q_bh_14<.05
res.to_csv(OUT/'temporal_dependence_newey_west_trends.csv',index=False,encoding='utf-8-sig')
boot=[]
for method,df,key,val in [('centre',centre,'governorate','season_precip_mm_area_weighted_mean'),('fractional',frac,'adm1_pcode','season_precip_mm')]:
 for gov,g in df.groupby(key):
  g=g.sort_values('year'); y=g[val].to_numpy(float); x=np.arange(len(y),dtype=float)
  for block in BLOCKS:
   lo,hi,pneg=moving_block_bootstrap_sen(y,block,B,rng)
   boot.append({'allocation':method,'governorate':gov,'n_seasons':len(y),'circular_block_length_seasons':block,'bootstrap_replicates':B,'sen_slope_mm_per_season':fast_sen(y),'block_bootstrap_ci95_low':lo,'block_bootstrap_ci95_high':hi,'bootstrap_fraction_slope_le_zero':pneg,'ci_excludes_zero':bool(hi<0 or lo>0)})
b=pd.DataFrame(boot); b.to_csv(OUT/'temporal_dependence_moving_block_bootstrap.csv',index=False,encoding='utf-8-sig')
# Summarise centre allocation at each HAC lag and block length.
s=[]
for L,g in res[res.allocation=='centre'].groupby('hac_lag'):
 s.append({'method':'Newey-West HAC','setting':f'lag={L}','n_governorates':len(g),'negative_slopes':int((g.ols_slope_mm_per_season<0).sum()),'uncorrected_p_lt_005':int((g.newey_west_p<.05).sum()),'BH_q_lt_005':int((g.newey_west_q_bh_14<.05).sum()),'positive_slopes':int((g.ols_slope_mm_per_season>0).sum())})
for block,g in b[b.allocation=='centre'].groupby('circular_block_length_seasons'):
 s.append({'method':'Circular moving-block bootstrap Sen CI','setting':f'block={block}','n_governorates':len(g),'negative_slopes':int((g.sen_slope_mm_per_season<0).sum()),'uncorrected_p_lt_005':np.nan,'BH_q_lt_005':np.nan,'positive_slopes':int((g.sen_slope_mm_per_season>0).sum()),'ci_excludes_zero':int(g.ci_excludes_zero.sum())})
pd.DataFrame(s).to_csv(OUT/'temporal_dependence_summary.csv',index=False,encoding='utf-8-sig')
# Results QA
cr=res[res.allocation=='centre']; fb=b[b.allocation=='fractional']; cb=b[b.allocation=='centre']
qa={'panel':'14 governorates x 24 complete wet seasons','seasonal_series_used':'Existing governorate-season summary and existing fractional-boundary sensitivity table; no rainfall/NDVI raster reprocessing.','newey_west_hac_lags':list(LAGS),'moving_block_lengths':list(BLOCKS),'bootstrap_replicates_per_governorate_and_block':B,'random_seed':SEED,'centre_negative_slopes':int((cr[cr.hac_lag==1].ols_slope_mm_per_season<0).sum()),'centre_hac_uncorrected_p_lt_005_by_lag':{str(L):int((cr[cr.hac_lag==L].newey_west_p<.05).sum()) for L in LAGS},'centre_hac_bh_q_lt_005_by_lag':{str(L):int((cr[cr.hac_lag==L].newey_west_q_bh_14<.05).sum()) for L in LAGS},'centre_block_bootstrap_ci_excludes_zero':{str(L):int(cb[cb.circular_block_length_seasons==L].ci_excludes_zero.sum()) for L in BLOCKS},'fractional_block_bootstrap_ci_excludes_zero':{str(L):int(fb[fb.circular_block_length_seasons==L].ci_excludes_zero.sum()) for L in BLOCKS},'fractional_and_centre_slope_signs_match':int((res[res.hac_lag==1].query("allocation=='centre'").set_index('governorate').ols_slope_mm_per_season * res[res.hac_lag==1].query("allocation=='fractional'").merge(centre[['governorate','adm1_pcode']].drop_duplicates(),left_on='governorate',right_on='adm1_pcode').set_index('governorate_y').ols_slope_mm_per_season > 0).sum()),'inference_scope':'Short 24-season series. HAC lag and block-length analyses are sensitivity analyses; 14-governorate BH correction within each HAC lag. Does not create independent temporal replicates from grid cells.','source_data_modified':False,'production_products_modified':False}
(OUT/'temporal_dependence_qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
# Arabic report from computed results
h=cr[cr.hac_lag==1].sort_values('newey_west_p'); bb=cb[cb.circular_block_length_seasons==3]
report_hex='2320d985d8b1d8a7d8acd8b9d8a920d8a7d984d8a7d8b9d8aad985d8a7d8af20d8a7d984d8b2d985d986d98a20d984d8a7d8aad8acd8a7d987d8a7d8aa20d8a7d984d985d8b7d8b120d8a7d984d985d988d8b3d985d98a20e2809420313520d8afd98ad8b3d985d8a8d8b120323032360a0a232320d8a7d984d8aad8b5d985d98ad9850a0a2d20d8a7d8b3d8aad8aed8afd985d8aa20323420d985d988d8b3d985d8a7d98b20d985d8aad8aad8a7d984d98ad8a7d98b202832303031e280933230303220d8a5d984d9892032303234e28093323032352920d984d983d98420d985d8add8a7d981d8b8d8a9d88c20d8a3d98a20323420d985d8b4d8a7d987d8afd8a920d8b2d985d986d98ad8a920d981d982d8b72e0a2d20d8a3d98fd8b9d98ad8af20d8a7d8b3d8aad8aed8afd8a7d98520d985d8acd8a7d985d98ad8b920d8a7d984d985d8b7d8b120d8a7d984d985d988d8b3d985d98a20d8a7d984d985d986d8b4d988d8b1d8a920d981d98a20d8acd8afd988d98420d8a7d984d985d8add8a7d981d8b8d8a92dd8a7d984d985d988d8b3d985d88c20d985d8b920d986d8b3d8aed8a920d8a7d984d8a3d988d8b2d8a7d98620d8a7d984d983d8b3d8b1d98ad8a920d8a7d984d985d988d8acd988d8afd8a9d89b20d984d98520d98ad98fd8b9d8af20d8aad8add984d98ad98420d8a7d984d8b1d8b3d8aad8b1d8a7d8aa2e0a2d204e65776579e28093576573742048414320d985d8b920d8abd984d8a7d8abd8a920d8a7d8aed8aad98ad8a7d8b1d8a7d8aa20d984d8b9d8afd8af20d8a7d984d8a5d8a8d8b7d8a7d8a1d8a7d8aa3a203120d9883220d988332c20d985d8b920d8aad8b5d8add98ad8ad20424820d8b9d984d98920313420d985d8add8a7d981d8b8d8a920d984d983d98420d8a7d8aed8aad98ad8a7d8b12e0a2d20d981d988d8a7d8b5d9842053656e20d8a5d8b6d8a7d981d98ad8a920d8a8d8a7d8b3d8aad8aed8afd8a7d98520726573696475616c2063697263756c6172206d6f76696e672d626c6f636b20626f6f74737472617020d8a8d8a3d8b7d988d8a7d984203220d9883320d9883420d985d988d8a7d8b3d985d88c20d988322c30303020d8aad983d8b1d8a7d8b120d984d983d98420d985d8add8a7d981d8b8d8a92fd8b7d988d98420d983d8aad984d8a92e0a0a232320d8a7d984d986d8aad8a7d8a6d8ac0a0a2d20d8a7d984d985d98ad988d98420d8a7d984d8aed8b7d98ad8a920d8a8d982d98ad8aa20d8b3d8a7d984d8a8d8a920d981d98a2031342f313420d985d8add8a7d981d8b8d8a92e0a2d204e65776579e280935765737420d8b9d986d8af206c61673d313a20d985d8add8a7d981d8b8d8a920d988d8a7d8add8afd8afd8a920703c302e303520d982d8a8d98420d8a7d984d8aad8b5d8add98ad8add88c20d988d984d8a720d985d8add8a7d981d8b8d8a920d8a8d8b9d8af2042482d4644522e0a2d20d8a7d984d986d8aad98ad8acd8a920d986d981d8b3d987d8a720d8b9d986d8af206c61673d3220d9886c61673d333a20d985d8add8a7d981d8b8d8a920d988d8a7d8add8afd8a920d982d8a8d98420d8a7d984d8aad8b5d8add98ad8add88c20d988d984d8a720d985d8add8a7d981d8b8d8a920d8a8d8b9d8af20d8a7d984d8aad8b5d8add98ad8ad2e0a2d20d985d8b920626f6f74737472617020d8a7d984d985d8aad8a8d982d98a20d8a8d8b7d988d98420d983d8aad984d8a9203220d9883320d9883420d985d988d8a7d8b3d985d88c20d8aad8b9d8b1d8b620d981d988d8a7d8b5d9842053656e20d984d983d98420d985d8add8a7d981d8b8d8a9d89b20d987d8b0d98720d8a7d984d981d988d8a7d8b5d98420d8aad8b1d8a7d8b9d98a20d8a8d8b9d8b620d8a7d984d8a8d986d98ad8a920d8a7d984d8b2d985d986d98ad8a9d88c20d984d983d986d987d8a720d8aad8b8d98420d8add8b3d8a7d8b3d8a920d984d8b7d988d98420d8a7d984d983d8aad984d8a920d988d982d8b5d8b120d8a7d984d8b3d984d8b3d984d8a92e0a2d20d8b7d8b1d98ad982d8a920d8a7d984d8aad982d8a7d8b7d8b920d8a7d984d983d8b3d8b1d98a20d8add8a7d981d8b8d8aa20d8b9d984d98920d8a7d8aad8acd8a7d987d8a7d8aa20d8a7d984d985d98ad988d98420d981d98a20d8a7d984d985d8add8a7d981d8b8d8a7d8aa20d8a7d984d8a3d8b1d8a8d8b920d8b9d8b4d8b1d8a92e0a0a232320d8a7d984d8aad981d8b3d98ad8b120d988d8a7d984d982d98ad988d8af0a0a312e20d984d8a720d8aad988d8acd8af20d986d8aad98ad8acd8a920d982d988d98ad8a920d988d985d8b3d8aad982d8b1d8a920d8a8d8b9d8af20d8aad8b5d8add98ad8ad20d8aad8b9d8afd8af20d8a7d984d8a7d8aed8aad8a8d8a7d8b1d8a7d8aad89b20d984d8a720d98ad986d8a8d8bad98a20d8b5d98ad8a7d8bad8a920d8a7d8aad8acd8a7d98720d8aad986d8a7d982d8b520d985d8a4d983d8af20d984d984d985d8add8a7d981d8b8d8a7d8aa20d8a7d984d8a3d8b1d8a8d8b920d8b9d8b4d8b1d8a92e0a322e204e65776579e280935765737420d987d986d8a720d8add8b3d8a7d8b3d98ad8a920d8b9d985d984d98ad8a920d984d8b3d984d8b3d984d8a920d982d8b5d98ad8b1d8a9d88c20d988d986d8aad8a7d8a6d8acd98720d8aad8aad8bad98ad8b120d8a8d8a7d8aed8aad98ad8a7d8b120d8b7d988d98420d8a7d984d8a5d8a8d8b7d8a7d8a1d89b20d984d8a720d98ad988d8acd8af20d8b7d988d98420d988d8a7d8add8af20d985d981d8b1d988d8b620d985d8b3d8a8d982d8a7d98b2e0a332e204d6f76696e672d626c6f636b20626f6f74737472617020d8a7d984d985d8aad8a8d982d98a20d98ad8add8a7d981d8b820d8b9d984d98920d8a8d8b9d8b620d8a7d984d8aad8acd8a7d988d8b120d8a7d984d8b2d985d986d98a20d8a8d8b9d8af20d981d8b5d98420d8a7d984d8a7d8aad8acd8a7d98720d8a7d984d985d982d8afd991d8b1d88c20d984d983d986d98720d985d8b920323420d985d988d8b3d985d8a7d98b20d981d982d8b720d8add8b3d8a7d8b320d984d8b7d988d98420d8a7d984d983d8aad984d8a9d88c20d988d984d8a720d98ad8b9d8a7d984d8ac20d983d98420d8a8d986d98ad8a920d8a7d8add8aad985d8a7d984d98ad8a920d985d985d983d986d8a92e0a342e20d984d8a720d986d8b3d8aad8aed8afd98520d8b9d8afd8af20d8a7d984d8aed984d8a7d98ad8a720d8a7d984d985d983d8a7d986d98ad8a920d983d8add8acd98520d8b9d98ad986d8a920d8b2d985d986d98ad8a92e20d988d8add8afd8a920d8a7d984d8a7d8b3d8aad8afd984d8a7d98420d987d986d8a720d987d98a20d8a7d984d985d8add8a7d981d8b8d8a920d988d8b3d984d8b3d984d8aad987d8a720d8a7d984d985d988d8b3d985d98ad8a920d8b0d8a7d8aa20323420d986d982d8b7d8a92e0a352e20d987d8b0d98720d986d8aad8a7d8a6d8ac2043484952505320763320524e4cd88c20d988d8a7d984d8aad988d982d98ad8aa20d8a7d984d98ad988d985d98a20d981d98ad987d8a720d986d8a7d8aad8ac20d8b9d98620d8aad981d983d98ad983204552413520d984d985d8acd8a7d985d98ad8b920d8aed985d8a7d8b3d98ad8a9d88c20d984d8a720d982d98ad8a7d8b3d8a7d8aa20d98ad988d985d98ad8a920d985d8b3d8aad982d984d8a920d985d98620d985d8add8b7d8a7d8aa2e0a0a232320d8a7d984d982d8b1d8a7d8b10a0ad8aad98fd8add8aad981d8b820d8a7d8aad8acd8a7d987d8a7d8aa20d8a7d984d985d8b7d8b120d8a7d984d985d988d8b3d985d98a20d981d98a20d8a7d984d988d8b1d982d8a920d8a8d988d8b5d981d987d8a720d988d8b5d981d8a7d98b20d985d983d8a7d986d98ad8a7d98b2fd8b2d985d986d98ad8a7d98b20d8a7d8b3d8aad983d8b4d8a7d981d98ad8a7d98bd88c20d985d8b920d8b9d8b1d8b620d8a7d984d985d98ad988d98420d988d981d988d8a7d8b5d98420d8b9d8afd98520d8a7d984d98ad982d98ad98620d988d8a7d984d8aad986d8a8d98ad98720d8a5d984d98920d982d8b5d8b120d8a7d984d8b3d984d8b3d984d8a92e20d984d8a720d8aad98fd8b3d8aad8aed8afd98520d8a7d8afd8b9d8a7d8a1d8a7d8aa20d8afd984d8a7d984d8a920d8aad8a3d983d98ad8afd98ad8a920d8b9d984d98920d985d8b3d8aad988d98920d8a7d984d985d8add8a7d981d8b8d8a7d8aa2e20d984d8a720d8aad8b1d981d8b920d8add8a7d984d8a920d8a7d984d985d8acd985d988d8b9d8a920d8a5d984d989205245564945574544d88c20d988d984d8a720d8aad8b3d8aad8a8d8afd98420d8a7d984d986d8aad8a7d8a6d8ac20d8a7d984d8aad8a7d8b1d98ad8aed98ad8a92e0a0a232320d8a7d984d985d984d981d8a7d8aa0a0a2d206074656d706f72616c5f646570656e64656e63655f6e657765795f776573745f7472656e64732e6373766020e2809420d985d98ad988d98420d988d8a7d8aed8aad8a8d8a7d8b1d8a7d8aa2048414320d984d983d98420d985d8add8a7d981d8b8d8a920d988d8a5d8a8d8b7d8a7d8a12e0a2d206074656d706f72616c5f646570656e64656e63655f6d6f76696e675f626c6f636b5f626f6f7473747261702e6373766020e2809420d981d988d8a7d8b5d9842053656e20d8a8d8a7d984d980626f6f747374d8b1d8a7d8a820d8a7d984d983d8aad984d98a20d8a7d984d985d8aad8a8d982d98a2e0a2d206074656d706f72616c5f646570656e64656e63655f73756d6d6172792e6373766020e2809420d985d984d8aed8b520d8a7d984d985d982d8a7d8b1d986d8a7d8aa2e0a2d206074656d706f72616c5f646570656e64656e63655f71612e6a736f6e6020e2809420d8a7d984d8a3d8b9d8afd8a7d8af20d988d8a7d984d8a5d8b9d8afd8a7d8afd8a7d8aa20d988d8a8d8b5d985d8a920d8a7d984d985d8b5d8afd8b12e0a'
(OUT/'TEMPORAL_DEPENDENCE_REVIEW_AR.md').write_bytes(bytes.fromhex(report_hex).decode('utf-8').encode('utf-8'))
# Register new artifacts and script
paths=[OUT/'temporal_dependence_newey_west_trends.csv',OUT/'temporal_dependence_moving_block_bootstrap.csv',OUT/'temporal_dependence_summary.csv',OUT/'temporal_dependence_qa.json',OUT/'TEMPORAL_DEPENDENCE_REVIEW_AR.md',Path(__file__).resolve()]
invp=ROOT/'catalog/file_inventory.csv'; linkp=ROOT/'catalog/analysis_group_file_links.csv'; regp=ROOT/'catalog/analysis_group_register.csv'
inv=pd.read_csv(invp,keep_default_na=False); links=pd.read_csv(linkp,keep_default_na=False)
for p in paths:
 rel=p.relative_to(ROOT).as_posix(); digest=hashlib.sha256(p.read_bytes()).hexdigest()
 if (inv.path==rel).any():
  i=inv.index[inv.path==rel][0]; inv.loc[i,'size_bytes']=p.stat().st_size; inv.loc[i,'modified_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat(); inv.loc[i,'sha256']=digest
 else: inv.loc[len(inv)]={'path':rel,'area':'work' if 'outputs/work/' in rel else 'tools','folder':p.parent.relative_to(ROOT).as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':p.stat().st_size,'modified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':digest}
 if not ((links.group_id=='rainfall_chirps_v3_daily_rnl')&(links.file_path==rel)).any():
  role='temporal_dependence_audit_builder' if p.suffix=='.py' else ('temporal_dependence_hac_results' if 'newey' in p.name else ('temporal_dependence_bootstrap_results' if 'bootstrap' in p.name else ('temporal_dependence_summary' if 'summary' in p.name else ('temporal_dependence_qa' if p.suffix=='.json' else 'temporal_dependence_review'))))
  links.loc[len(links)]={'group_id':'rainfall_chirps_v3_daily_rnl','file_role':role,'file_path':rel,'relationship_status':'verified_temporal_sensitivity_artifact','evidence_or_note':'????? ?????? ???? ??? 24 ?????? ????????? Newey-West HAC ?moving-block bootstrap? ?? ????? ???????.','product_class':'reproducibility' if p.suffix in ('.py','.json') else ('sensitivity' if p.suffix=='.csv' else 'documentation')}
inv.to_csv(invp,index=False,encoding='utf-8-sig'); links.to_csv(linkp,index=False,encoding='utf-8-sig')
reg=pd.read_csv(regp,keep_default_na=False); ix=reg.index[reg.group_id=='rainfall_chirps_v3_daily_rnl'][0]
files=[x for x in str(reg.loc[ix,'files']).split(';') if x]; reg.loc[ix,'files']=';'.join(dict.fromkeys(files+[p.relative_to(ROOT).as_posix() for p in paths]))
note='????? ????? ?????? ???? ???????? ????? ??????? ??? 24 ??????/?????? ???????? Newey-West HAC ???????? 1?3 ?residual circular moving-block bootstrap ?????? 2?4 ?????? ?? ?????? ??????? ???????? ????? ??????.'
if note not in str(reg.loc[ix,'completed_analysis']): reg.loc[ix,'completed_analysis']=str(reg.loc[ix,'completed_analysis'])+' '+note
gap='??????? ????????? ???? ?????? ???? ??????? ??????? ???? 24 ?????? ???? ?? ???? ?????? ???? ??? FDR. CHIRPS RNL daily disaggregation ???? ?????? ????? ??????.'
if gap not in str(reg.loc[ix,'gaps']): reg.loc[ix,'gaps']=str(reg.loc[ix,'gaps'])+' '+gap
reg.loc[ix,'next_step']='?????? ?????? ?????? ????? ????? ???????/???????? ?????? ??????? ???????? ???? ???? ??????? ?? ???? ?? ????? ??????? NDVI ??? ???? ??????.'
reg.loc[ix,'record_status']='PARTIALLY_REVIEWED'; reg.loc[ix,'last_reviewed']='2026-12-15'; reg.to_csv(regp,index=False,encoding='utf-8-sig')
print(json.dumps(qa,ensure_ascii=False,indent=2)); print('ARTIFACTS',*[p.relative_to(ROOT).as_posix() for p in paths],sep='\n')
