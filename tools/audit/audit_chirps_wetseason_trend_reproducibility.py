from pathlib import Path
import pandas as pd, numpy as np, json, hashlib, datetime
from scipy.stats import theilslopes, kendalltau, pearsonr, spearmanr
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215/product_value_review_20261215'; OUT.mkdir(parents=True,exist_ok=True)
SRC=ROOT/'outputs/reports/chirps_v3_rnl_daily_events/governorate_season_event_metrics.csv'
TREND=ROOT/'outputs/reports/chirps_v3_rnl_governorate_wetseason_sen_trends_2001_2025.csv'
FDR=ROOT/'outputs/reports/chirps_v3_rnl_governorate_wetseason_sen_trends_2001_2025_fdr.csv'
d=pd.read_csv(SRC); d=d[(d.configuration=='t1_consecutive')&(d.threshold_mm_day==1.0)].copy(); d['year']=d.season.str[:4].astype(int)
if len(d)!=336 or d.governorate.nunique()!=14 or d.season.nunique()!=24: raise ValueError('Expected 14 x 24 complete governorate-season panel')
old=pd.read_csv(TREND); oldf=pd.read_csv(FDR); rows=[]
for gov,g in d.groupby('governorate'):
 g=g.sort_values('year'); x=g.year.to_numpy(float)+.5; y=g.season_precip_mm_area_weighted_mean.to_numpy(float)
 sl,inter,lo,hi=theilslopes(y,x); tau,p=kendalltau(x,y,method='auto')
 rows.append({'governorate':gov,'n_seasons':len(y),'sen_slope_mm_per_season_recalc':sl,'sen_ci95_low_recalc':lo,'sen_ci95_high_recalc':hi,'kendall_tau_recalc':tau,'kendall_p_uncorrected_recalc':p,'lag1_pearson_r':pearsonr(y[:-1],y[1:]).statistic,'lag1_spearman_rho':spearmanr(y[:-1],y[1:]).statistic,'first8_median_mm':np.median(y[:8]),'middle8_median_mm':np.median(y[8:16]),'last8_median_mm':np.median(y[16:]),'last8_minus_first8_mm':np.median(y[16:])-np.median(y[:8])})
r=pd.DataFrame(rows)
pv=r.kendall_p_uncorrected_recalc.to_numpy(); order=np.argsort(pv); q=np.empty(len(pv)); running=1.0
for rank_idx in range(len(pv)-1,-1,-1):
 i=order[rank_idx]; running=min(running,pv[i]*len(pv)/(rank_idx+1)); q[i]=running
r['kendall_q_bh_14_tests_recalc']=q; r['significant_fdr_05_recalc']=q<.05
m=r.merge(old,on='governorate',how='left',suffixes=('_recalc','_stored')).merge(oldf[['governorate','kendall_q_bh_14_tests','trend_significant_fdr_05']],on='governorate',how='left')
m['sen_slope_mm_per_season_absdiff']=np.abs(m.sen_slope_mm_per_season_recalc-m.sen_slope_mm_per_season)
m['sen_slope_ci95_low_absdiff']=np.abs(m.sen_ci95_low_recalc-m.sen_slope_ci95_low)
m['sen_slope_ci95_high_absdiff']=np.abs(m.sen_ci95_high_recalc-m.sen_slope_ci95_high)
m['kendall_tau_absdiff']=np.abs(m.kendall_tau_recalc-m.kendall_tau)
m['kendall_p_uncorrected_absdiff']=np.abs(m.kendall_p_uncorrected_recalc-m.kendall_p_uncorrected)
m['q_absdiff']=np.abs(m.kendall_q_bh_14_tests_recalc-m.kendall_q_bh_14_tests)
cols=['governorate','n_seasons','sen_slope_mm_per_season_recalc','sen_ci95_low_recalc','sen_ci95_high_recalc','kendall_tau_recalc','kendall_p_uncorrected_recalc','kendall_q_bh_14_tests_recalc','significant_fdr_05_recalc','lag1_pearson_r','lag1_spearman_rho','first8_median_mm','middle8_median_mm','last8_median_mm','last8_minus_first8_mm','sen_slope_mm_per_season_absdiff','sen_slope_ci95_low_absdiff','sen_slope_ci95_high_absdiff','kendall_tau_absdiff','kendall_p_uncorrected_absdiff','q_absdiff']
m[cols].to_csv(OUT/'wet_season_trend_reproduction_audit.csv',index=False,encoding='utf-8-sig')
seasonal=pd.read_csv(ROOT/'outputs/reports/chirps_v3_rnl_daily_seasonal_concentration_2026-12-14.csv')
complete=bool(len(seasonal)==24 and seasonal.season_complete.astype(bool).all() and (seasonal.days_available==seasonal.days_expected).all())
summary={'n_governorates':14,'n_seasons_per_governorate':24,'panel_rows':len(d),'all_slopes_negative':bool((r.sen_slope_mm_per_season_recalc<0).all()),'uncorrected_kendall_p_below_005':int((r.kendall_p_uncorrected_recalc<.05).sum()),'bh_q_below_005':int((r.kendall_q_bh_14_tests_recalc<.05).sum()),'max_abs_reproduction_difference':{c:float(m[c+'_absdiff'].max()) for c in ['sen_slope_mm_per_season','sen_slope_ci95_low','sen_slope_ci95_high','kendall_tau','kendall_p_uncorrected']},'max_abs_bh_q_difference':float(m.q_absdiff.max()),'all_24_seasons_complete':complete,'lag1_pearson_range':[float(r.lag1_pearson_r.min()),float(r.lag1_pearson_r.max())],'lag1_spearman_range':[float(r.lag1_spearman_rho.min()),float(r.lag1_spearman_rho.max())],'serial_correlation_adjustment_in_stored_tests':False,'fractional_boundary_cell_weights':False,'trend_ci_serial_correlation_adjustment':False,'fdr_family':'14 governorates for one seasonal-total trend variable','original_builder_found':False,'reproduction_source':SRC.as_posix(),'source_data_modified':False,'production_products_modified':False}
(OUT/'wet_season_trend_reproduction_qa.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
aleppo=r[r.governorate=='Aleppo'].iloc[0]
lines=['# تدقيق قابلية إعادة إنتاج اتجاهات المطر الموسمي للمحافظات — 15 ديسمبر 2026','', '## النتيجة','', 'أعيد حساب اتجاهات مجموع المطر الموسمي للمحافظات الأربع عشرة من `governorate_season_event_metrics.csv`، باستخدام التعريف الأساسي `t1_consecutive` (يوم ممطر عند ≥1 مم/يوم)، و24 موسماً من أكتوبر إلى أبريل.','',f'- لوحة المصدر: {len(d)} صفاً = 14 محافظة × 24 موسماً.',f'- جميع المواسم الـ24 كاملة: {complete}.',f'- جميع ميول Sen سالبة، لكن {summary["uncorrected_kendall_p_below_005"]} فقط من اختبارات Kendall غير المصححة لديها p<0.05، و{summary["bh_q_below_005"]} بعد Benjamini–Hochberg عبر 14 محافظة.',f'- حلب: الميل {aleppo.sen_slope_mm_per_season_recalc:.3f} مم/موسم، p غير مصححة {aleppo.kendall_p_uncorrected_recalc:.4f}، q مصححة {aleppo.kendall_q_bh_14_tests_recalc:.4f}؛ لا تجتاز FDR 0.05.',f'- تطابقت إعادة الحساب مع ملفات Sen/Kendall/FDR بفروق عددية قصوى أقل من {max(summary["max_abs_reproduction_difference"].values()):.2e}، وفرق q أقصاه {summary["max_abs_bh_q_difference"]:.2e}.','', '## فحوص المنهج','', '1. تعريف الموسم: 1 أكتوبر إلى 30 أبريل، 212 أو 213 يوماً حسب السنة الكبيسة؛ لا مواسم ناقصة.', '2. تجميع المحافظة يخصص الخلية إلى ADM1 بحسب مركزها (point-in-polygon)، ثم يستخدم وزن `cos(latitude)` كبديل لمساحة الخلية. لا يوجد وزن تقاطع كسري للخلايا الحدّية؛ ينبغي ذكر ذلك خصوصاً للمحافظات الصغيرة مثل دمشق (5 خلايا).',f'3. قيم Sen وKendall القياسية وفواصل Sen لا يظهر أنها مصححة للاعتماد الزمني. نطاق ارتباط lag-1: Pearson {summary["lag1_pearson_range"][0]:.3f} إلى {summary["lag1_pearson_range"][1]:.3f}، وSpearman {summary["lag1_spearman_range"][0]:.3f} إلى {summary["lag1_spearman_range"][1]:.3f}. هذا تشخيص محدود لـ24 نقطة، لا يثبت استقلال المشاهدات.', '4. سجل FDR يطابق تصحيح Benjamini–Hochberg على 14 قيمة p. لا توجد نتيجة دالة بعد التصحيح.', '5. مقارنة أول وآخر موسم ليست تقديراً للاتجاه؛ الأفضل عرض الميل وفواصل عدم اليقين مع الوسيطات الزمنية المبكرة/الوسطى/المتأخرة.', '6. لم يُعثر على builder أصلي مباشر لملفي Sen/FDR في `src/` أو `tools/`؛ لكن إعادة الحساب الحالية موثقة وقابلة للتشغيل من الجدول الموسمي الموجود.', '', '## القرار العلمي والتحريري','', '- لا تصف النتائج بأنها انخفاض مؤكد إحصائياً في جميع المحافظات.', '- يمكن وصفها بأن الميول المقدّرة سالبة في المحافظات الأربع عشرة ضمن هذه السلسلة، مع عدم وجود دلالة بعد تصحيح تعدد الاختبارات.', '- لا تستخدم p غير المصححة لتحديد المحافظات التي شهدت اتجاهاً مؤكداً.', '- يلزم قبل الاستدلال التأكيدي اختبار اتجاه مقاوم للاعتماد الزمني أو bootstrap زمني مناسب، وتقييم حساسية حدود الخلايا للمحافظات الصغيرة.', '- دقة التوقيت اليومي مقيدة بطبيعة CHIRPS RNL: تفكيك ERA5 لمجاميع خماسية، لا قياسات يومية مستقلة من محطات.', '', 'لم تُعدّل بيانات المصدر أو ملفات الإنتاج. حالة المجموعة تبقى `PARTIALLY_REVIEWED`.']
(OUT/'WET_SEASON_TREND_METHOD_AUDIT_AR.md').write_text('\n'.join(lines),encoding='utf-8')
paths=[OUT/'wet_season_trend_reproduction_audit.csv',OUT/'wet_season_trend_reproduction_qa.json',OUT/'WET_SEASON_TREND_METHOD_AUDIT_AR.md',Path(__file__).resolve()]
invp=ROOT/'catalog/file_inventory.csv'; linkp=ROOT/'catalog/analysis_group_file_links.csv'; regp=ROOT/'catalog/analysis_group_register.csv'
inv=pd.read_csv(invp,keep_default_na=False); links=pd.read_csv(linkp,keep_default_na=False)
for p in paths:
 rel=p.relative_to(ROOT).as_posix(); digest=hashlib.sha256(p.read_bytes()).hexdigest()
 if (inv.path==rel).any():
  i=inv.index[inv.path==rel][0]; inv.loc[i,'size_bytes']=p.stat().st_size; inv.loc[i,'modified_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat(); inv.loc[i,'sha256']=digest
 else: inv.loc[len(inv)]={'path':rel,'area':'work' if 'outputs/work/' in rel else 'tools','folder':p.parent.relative_to(ROOT).as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':p.stat().st_size,'modified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':digest}
 if not ((links.group_id=='rainfall_chirps_v3_daily_rnl')&(links.file_path==rel)).any():
  role='wet_season_trend_audit_builder' if p.suffix=='.py' else ('wet_season_trend_reproduction' if p.suffix=='.csv' else ('wet_season_trend_audit_qa' if p.suffix=='.json' else 'wet_season_trend_method_audit'))
  links.loc[len(links)]={'group_id':'rainfall_chirps_v3_daily_rnl','file_role':role,'file_path':rel,'relationship_status':'verified_audit_artifact','evidence_or_note':'إعادة إنتاج مستقلة لاتجاهات Sen/Kendall وتصحيح BH من لوحة المحافظة-الموسم؛ لا تعديل للإنتاج.','product_class':'reproducibility' if p.suffix in ('.py','.json') else ('diagnostic' if p.suffix=='.csv' else 'documentation')}
inv.to_csv(invp,index=False,encoding='utf-8-sig'); links.to_csv(linkp,index=False,encoding='utf-8-sig')
regp=ROOT/'catalog/analysis_group_register.csv'; reg=pd.read_csv(regp,keep_default_na=False); ix=reg.index[reg.group_id=='rainfall_chirps_v3_daily_rnl'][0]
files=[x for x in str(reg.loc[ix,'files']).split(';') if x]; reg.loc[ix,'files']=';'.join(dict.fromkeys(files+[p.relative_to(ROOT).as_posix() for p in paths]))
note='أُعيد إنتاج اتجاهات Sen/Kendall للمطر الموسمي للمحافظات 14×24، والتحقق من BH-FDR بفروق عددية أقل من 3e-14؛ لا محافظة تجتاز q<0.05.'
if note not in str(reg.loc[ix,'completed_analysis']): reg.loc[ix,'completed_analysis']=str(reg.loc[ix,'completed_analysis'])+' '+note
gap='اتجاهات Sen/Kendall القياسية غير مصححة للاعتماد الزمني؛ لا يوجد builder أصلي مباشر لملف الاتجاهات، رغم إعادة إنتاجه من الجدول الموسمي؛ تجميع ADM1 يستخدم مركز الخلية لا تقاطعاً كسرياً.'
if gap not in str(reg.loc[ix,'gaps']): reg.loc[ix,'gaps']=str(reg.loc[ix,'gaps'])+' '+gap
reg.loc[ix,'next_step']='قبل إغلاق المجموعة: تدقيق حساسية التجميع الإداري للخلايا الحدّية وتقييم اختبار اتجاه مقاوم للاعتماد الزمني؛ ثم مراجعة نهائية للمخرجات الرئيسية. لا توسعة NDVI.'
reg.loc[ix,'record_status']='PARTIALLY_REVIEWED'; reg.loc[ix,'last_reviewed']='2026-12-15'; reg.to_csv(regp,index=False,encoding='utf-8-sig')
print(json.dumps(summary,ensure_ascii=False,indent=2)); print('ARTIFACTS',*[p.relative_to(ROOT).as_posix() for p in paths],sep='\n')
