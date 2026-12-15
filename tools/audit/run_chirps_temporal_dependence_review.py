from pathlib import Path
import pandas as pd, numpy as np, json, hashlib, subprocess
from scipy.stats import rankdata
root=Path('.'); w=root/'outputs/work/chirps_v3_rnl_rebuild_20261215'; out=w/'temporal_dependence_review_20261215'; out.mkdir(parents=True,exist_ok=True)
cols=['season','cell_id','season_precip_mm','wet_day_frequency_pct','longest_dry_spell_days','mean_ndvi','configuration','class_code']
d=pd.read_csv(w/'spatial_rainfall_ndvi_cell_panel.csv',usecols=cols)
d=d[(d.configuration=='t1_consecutive')&(d.class_code==0)&d.mean_ndvi.notna()].copy()
d['cell_id']=d.cell_id.astype(str)
seasons=sorted(d.season.unique()); metrics=['wet_day_frequency_pct','longest_dry_spell_days']
def residual(v,bc,sc):
 r=rankdata(np.asarray(v,float)); r-=r.mean()
 for _ in range(100):
  old=r.copy()
  for code in (bc,sc):
   sums=np.bincount(code,weights=r); counts=np.bincount(code); r-=(sums/np.maximum(counts,1))[code]
  if np.max(np.abs(r-old))<1e-9: break
 return r
def fit(z,m,control):
 bc,_=pd.factorize(z.cell_id,sort=True); sc,_=pd.factorize(z.season,sort=True)
 x=residual(z[m].to_numpy(),bc,sc); y=residual(z.mean_ndvi.to_numpy(),bc,sc)
 if control:
  p=residual(z.season_precip_mm.to_numpy(),bc,sc); A=np.column_stack([np.ones(len(p)),p]); x-=A@np.linalg.lstsq(A,x,rcond=None)[0]; y-=A@np.linalg.lstsq(A,y,rcond=None)[0]
 return float(np.corrcoef(x,y)[0,1])
# Full panel baseline and leave-one-season-out estimates
rows=[]
for m in metrics:
 for control in [False,True]:
  base=fit(d,m,control)
  for omitted in [None]+seasons:
   z=d if omitted is None else d[d.season!=omitted]
   val=fit(z,m,control)
   rows.append({'analysis':'full' if omitted is None else 'leave_one_season_out','omitted_season':omitted or '', 'metric':m,'control_season_precip':control,'seasons_n':z.season.nunique(),'cell_season_rows':len(z),'estimate':val,'full_panel_estimate':base,'change_vs_full':val-base})
  print('LOSO_DONE',m,control,flush=True)
loso=pd.DataFrame(rows); loso.to_csv(out/'leave_one_season_out_fixed_effects.csv',index=False,float_format='%.8f')
# Chronological half-period sensitivity; not independent validation
split=[]
for label, ss in [('first_12_seasons',seasons[:12]),('last_12_seasons',seasons[12:])]:
 z=d[d.season.isin(ss)]
 for m in metrics:
  for control in [False,True]:
   split.append({'period':label,'first_season':ss[0],'last_season':ss[-1],'metric':m,'control_season_precip':control,'seasons_n':z.season.nunique(),'cell_season_rows':len(z),'partial_rank_rho_two_way_fe':fit(z,m,control)})
split=pd.DataFrame(split); split.to_csv(out/'chronological_half_period_sensitivity.csv',index=False,float_format='%.8f')
# influence summary: range and extreme omitted seasons
summ=[]
for (m,c),g in loso[loso.analysis=='leave_one_season_out'].groupby(['metric','control_season_precip']):
 b=float(g.full_panel_estimate.iloc[0]); lo=g.loc[g.estimate.idxmin()]; hi=g.loc[g.estimate.idxmax()]
 summ.append({'metric':m,'control_season_precip':c,'full_panel_estimate':b,'loso_min':float(lo.estimate),'loso_min_omitted_season':lo.omitted_season,'loso_max':float(hi.estimate),'loso_max_omitted_season':hi.omitted_season,'loso_sign_consistent':bool((g.estimate>0).all() or (g.estimate<0).all()),'loso_range_width':float(hi.estimate-lo.estimate)})
summ=pd.DataFrame(summ); summ.to_csv(out/'temporal_influence_summary.csv',index=False,float_format='%.8f')
report={'status':'COMPLETED_ISOLATED_TEMPORAL_DEPENDENCE_REVIEW','group_id':'rainfall_chirps_v3_daily_rnl','panel':'spatial_rainfall_ndvi_cell_panel.csv','filter':{'configuration':'t1_consecutive','class_code':0,'valid_ndvi':True},'panel_rows':int(len(d)),'cells':int(d.cell_id.nunique()),'seasons':seasons,'season_count':len(seasons),'method':'Two-way cell and season fixed effects on rank-transformed variables; optional season-precipitation control; iterative alternating demeaning. LOSO re-estimates the full model after omitting one entire season. Chronological halves are sensitivity analyses only.','loso_summary':summ.to_dict(orient='records'),'half_period_results':split.to_dict(orient='records'),'limitations':['Only 24 seasonal time units; cell count does not increase the number of independent temporal replicates.','LOSO is an influence diagnostic, not independent validation or a formal temporal-dependence correction.','The first/last 12-season split is descriptive and may reflect climate variability or product changes.','CHIRPS daily timing is ERA5-driven disaggregation of pentadal totals; MODIS NDVI is spatially aggregated; no local gauge validation.','No causal inference; spatial dependence remains material.'],'production_outputs_modified':False,'historical_version_replaced':False}
(out/'temporal_dependence_diagnostics.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
md=['# مراجعة الاعتماد الزمني — CHIRPS v3 Daily RNL × MODIS NDVI','',f"- الصفوف: {len(d):,}؛ الخلايا: {d.cell_id.nunique():,}؛ المواسم: {len(seasons)} ({seasons[0]} إلى {seasons[-1]}).",'- المنهج: fixed effects ثنائية للخلية والموسم على الرتب، مع/دون ضبط إجمالي المطر الموسمي. استُبعد موسم كامل في كل دورة (LOSO).','- تقسيم أول 12 وآخر 12 موسمًا اختبار حساسية وصفي وليس تحققًا مستقلاً.','','## ملخص LOSO','',summ.to_markdown(index=False),'','## نصفا الفترة','',split.to_markdown(index=False),'','## التفسير والقيود','', '- عدد المواسم 24 فقط؛ لا يجوز اعتبار آلاف الخلايا آلاف مشاهدات زمنية مستقلة.','- LOSO يختبر هيمنة موسم بعينه ولا يصحح الاعتماد الزمني أو المكاني بالكامل.','- أي تغير بين النصفين قد يعكس تقلباً مناخياً أو تغيراً في المنتجات/القياس.','- النتائج ارتباطية استكشافية؛ لا سببية ولا تحقق أرضي مستقل.','- لم تُمس بيانات المصدر أو نتائج الإنتاج، ولم تُستبدل النسخة التاريخية.','']
(out/'TEMPORAL_DEPENDENCE_REVIEW_AR.md').write_text('\n'.join(md),encoding='utf-8')
print('SUMMARY\n',summ.to_string(index=False));print('HALVES\n',split.to_string(index=False))
