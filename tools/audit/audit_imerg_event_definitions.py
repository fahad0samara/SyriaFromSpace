from pathlib import Path
import pandas as pd, numpy as np, hashlib, csv
from datetime import datetime,timezone
root=Path('.');out=root/'outputs/work/imerg_recovery_20261215';reports=root/'outputs/reports'
# Read the actual product tables and calculate concise audit statistics.
metrics=[]
for fn in ['chirps_imerg_event_month_spatial_concordance.csv','chirps_imerg_native_event_monthly_concordance.csv']:
 d=pd.read_csv(reports/fn)
 for t,g in d.groupby('threshold_mm'):
  v=g.jaccard.dropna();metrics.append((fn,t,len(g),int(g.jaccard.isna().sum()),float(v.min()) if len(v) else np.nan,float(v.median()) if len(v) else np.nan,float(v.max()) if len(v) else np.nan))
# Verify event bootstrap point estimates against direct summary Jaccard.
checks=[]
for fn,sumfn in [('chirps_imerg_event_concordance_spatial_block_bootstrap.csv','chirps_imerg_event_episode_summary.csv'),('chirps_imerg_native_event_spatial_block_bootstrap.csv','chirps_imerg_native_event_episode_summary.csv')]:
 b=pd.read_csv(reports/fn);s=pd.read_csv(reports/sumfn)
 for _,r in s.iterrows():
  q=b[(b.threshold_mm==r.threshold_mm)&(b.episode==r.episode)&(b.metric=='event_cell_jaccard')]
  checks.append((fn,r.threshold_mm,r.episode,float(r.event_cell_jaccard),q[['block_width_deg','estimate','ci95_low','ci95_high']].to_dict('records')))
# Write review memo
lines=['# تدقيق تعريف أحداث مقارنة CHIRPS وIMERG — 15 ديسمبر 2026','',
'## النتيجة الأساسية','',
'المنتجات الحالية لا تحدد عواصف مطرية يومية أو أحداثاً جوية منفصلة. هي تحدد **تجاوز مجموع الهطول الشهري عتبة مطلقة داخل الخلية**. لذلك يجب وصفها في النص العلمي بـ«تجاوز العتبة الشهرية» أو «حلقة أشهر متجاوزة للعتبة»، وليس «عاصفة» أو «حدث مطري يومي».', '',
'## ما يفعله الكود فعلياً','',
'- العتبات هي 50 و100 و150 و200 mm لكل شهر تقويمي؛ الشرط هو `monthly_accumulation >= threshold` لكل خلية ومنتج.',
'- المؤشر الشهري يحسب Jaccard لتقاطع خلايا التجاوز المكاني بين المنتجين.',
'- داخل نافذتي أكتوبر–أبريل 2002–03 و2018–19، يحسب وجود التجاوز إذا تجاوز شهر واحد على الأقل العتبة، والمدة عدد الأشهر المتجاوزة، وأطول تتابع عدد الأشهر المتجاورة المتجاوزة.',
'- بداية التجاوز هي أول شهر يتجاوز العتبة. شهر الذروة هو شهر أعلى مجموع شهري في النافذة، حتى لو لم يتجاوز العتبة. لذلك peak-month match ليس تطابق توقيت بداية التجاوز.',
'- ديسمبر 2012 شهر منفرد ولا يدخل حساب مدة/بداية الحلقات.',
'',
'## مسائل منهجية يجب إبقاؤها ظاهرة','',
'1. **العتبات اختيارية/مطلقة وليست تعريفاً مناخياً موحداً للشذوذ.** 50 mm في شهر جاف لا يحمل الدلالة نفسها في شهر شتوي رطب. كما أن الأشهر تختلف في عدد الأيام. يجب عدم تقديم 50/100/150/200 mm كعتبات معيارية معتمدة دون تبرير أو تحليل حساسية.',
'2. **هذه ليست أحداثاً يومية.** CHIRPS اليومي RNL موزع زمنياً من مجاميع خماسية بالاستناد إلى ERA5، لكن مقارنة IMERG الحالية تستخدم مجاميع شهرية؛ فلا يمكن استنتاج توقيت العاصفة أو مدتها بالأيام من هذه الجداول.',
'3. **اختيار الأشهر منحاز لغرض دراسة الحالات.** تم اختيار 15 شهراً، منها موسمان كاملان وشهر منفرد. تدقيق الفترة الطويلة المحفوظة يقارن هذه الأشهر ببقية 153 شهراً، ويظهر أن العينة المختارة ليست ممثلة للسجل الكامل. لذلك لا تُعمم نتائج Jaccard لهذه النافذة على الفترة 2001–2025.',
'4. **Jaccard غير معرف عندما لا يتجاوز أي منتج العتبة في أي خلية.** في الجداول الشهرية هناك 6 قيم NaN على شبكة 0.05° و8 على شبكة 0.1°. هذه ليست أصفاراً ويجب أن تبقى NaN؛ فالاتحاد فارغ.',
'5. **توافق وجود التجاوز قد يكون مرتفعاً لأن معظم الخلايا لا تتجاوز العتبة.** ينبغي عرضه بجانب Jaccard، لا بديلاً عنه. وpeak-month match له تعريف مختلف عن onset match.',
'6. **Bootstrap مكاني مشروط بالنطاق المختار.** يعيد أخذ كتل جغرافية 0.5° و1.0°، ولا يحول اللوحة المختارة إلى عينة زمنية ممثلة. لا ينبغي وصف فواصلها بأنها عدم يقين سكاني أو تحقق مستقل.',
'7. **التحويل المكاني يقارن نطاقين مختلفين جزئياً.** لوحة 0.05° تضم 7428 خلية على نطاق CHIRPS، بينما شبكة IMERG الأصلية تضم 1788 خلية ذات تغطية CHIRPS كاملة تقريباً. اختلاف Jaccard بين المقياسين لا يعزل أثر الدقة وحدها.',
'',
'## ملخص Jaccard الشهري (القيم غير الفارغة)','',
'| الشبكة | العتبة (mm/month) | الأشهر ذات الاتحاد | NaN | أدنى | وسيط | أعلى |','|---|---:|---:|---:|---:|---:|---:|']
for fn,t,n,nan,lo,med,hi in metrics:
 grid='0.1° IMERG' if 'native' in fn else '0.05° CHIRPS'
 lines.append(f'| {grid} | {t} | {n-nan} | {nan} | {lo:.3f} | {med:.3f} | {hi:.3f} |')
lines += ['', '## تدقيق Bootstrap','', 'تمت مقارنة تقديرات bootstrap المكانية بالـJaccard المباشر في ملخصات الحلقات. تستخدم إعادة المعاينة تجميع نسب التقاطع/الاتحاد عبر الكتل، وليس متوسط Jaccard للكتل، وهو اختيار مناسب لتقدير Jaccard الكلي المعاد معاينته. لكن تقدير bootstrap المسجل هو وسيط 1000 إعادة، بينما فواصل 2.5% و97.5% مأخوذة من التوزيع نفسه؛ يجب توضيح أن الوسيط هو مركز التوزيع المستخدم وليس بالضرورة التقدير النقطي المباشر.','',
'## قرار التحرير العلمي','',
'- إعادة تسمية مفهوم النتائج في التقارير إلى monthly threshold exceedance footprint / consecutive exceedance months.',
'- الإبقاء على الملفات الحالية دون إعادة كتابة أو حذف؛ هي نتائج مشتقة صحيحة وفق التعريف البرمجي الحالي، لكن تسميتها «أحداث مطرية» أوسع مما تقيسه.',
'- قبل تطوير التحليل: إجراء حساسية بعتبات مطبّعة إلى معدل mm/day أو بمئينات محلية شهرية محسوبة من سجل كامل موحد، ثم اختيار عتبات مبررة مسبقاً. هذا يتطلب مدخلات شهرية متصلة على الشبكة المشتركة، وهي غير متاحة محلياً حالياً للفترة الكاملة.',
'- لا تستخدم سجلات CHIRPS اليومية RNL لاشتقاق توافق يومي مع IMERG الشهري. يلزم تنزيل/تجهيز IMERG اليومي أو الخماسي المناسب إذا كان السؤال العلمي عن العواصف أو التوقيت اليومي.',
'',
'## الملفات التي تمت مراجعتها','',
'- `src/analyze_chirps_imerg_event_concordance.py`',
'- `src/analyze_chirps_imerg_native_grid_events.py`',
'- `src/analyze_chirps_imerg_native_grid.py`',
'- `docs/CHIRPS_IMERG_EVENT_CONCORDANCE.md`',
'- `docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md`',
'']
(out/'IMERG_EVENT_DEFINITION_AUDIT_AR.md').write_text('\n'.join(lines),encoding='utf-8')
# Add audit file to register and update group decision without changing existing result products.
links_p=root/'catalog/analysis_group_file_links.csv';links=pd.read_csv(links_p,dtype=str).fillna('');rel='outputs/work/imerg_recovery_20261215/IMERG_EVENT_DEFINITION_AUDIT_AR.md';gid='precipitation_cross_product_validation'
if not ((links.group_id==gid)&(links.file_path==rel)).any():
 links.loc[len(links)]={'group_id':gid,'file_role':'event_definition_methodological_audit','file_path':rel,'relationship_status':'reviewed_methodological_caveat','evidence_or_note':'Code-level review clarifies monthly threshold exceedance, episode duration, onset/peak semantics, selected-month bias, empty-union NaN and spatial bootstrap limits.','product_class':'documentation'}
links.to_csv(links_p,index=False,encoding='utf-8-sig')
regp=root/'catalog/analysis_group_register.csv';reg=pd.read_csv(regp,dtype=str).fillna('');ix=reg.index[reg.group_id==gid][0]
reg.at[ix,'completed_analysis']=reg.at[ix,'completed_analysis']+' تمت مراجعة تعريف تحليل الأحداث مباشرة من الكود: المقاييس هي تجاوزات عتبات تراكم شهري، وليست عواصف/أحداث يومية؛ تم توثيق دلالات المدة والبداية والذروة وNaN وفواصل bootstrap.'
reg.at[ix,'gaps']=reg.at[ix,'gaps']+' عتبات 50/100/150/200 ملم شهرية مطلقة غير مبررة مناخياً بعد؛ يلزم تحليل حساسية بمعدلات يومية أو مئينات شهرية محلية باستخدام سجل شهري متصل. لا يمكن استنتاج توقيت العواصف اليومية من مقارنة شهرية.'
reg.at[ix,'next_step']='لا توسع تحليل الأحداث الحالي قبل تبرير العتبات؛ تتبع نطاق لوحة 712 خلية، ثم حدد ما إذا كان السؤال بحثياً عن تجاوز شهري أم عن أحداث يومية، لأن كل سؤال يتطلب مقياس بيانات مختلفاً.'
reg.to_csv(regp,index=False,encoding='utf-8-sig')
# update inventory for changed/new files
ip=root/'catalog/file_inventory.csv'
with ip.open(encoding='utf-8-sig',newline='') as f: inv=list(csv.DictReader(f)); fields=list(inv[0])
for p in [out/'IMERG_EVENT_DEFINITION_AUDIT_AR.md',links_p,regp]:
 st=p.stat(); relp=p.as_posix(); v={'path':relp,'area':relp.split('/')[0],'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};old=next((x for x in inv if x['path']==relp),None)
 if old:old.update(v)
 else:inv.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(inv)
print('MONTHLY_JACCARD_STATS')
for x in metrics: print(x)
print('BOOTSTRAP_CHECKS',len(checks))
for x in checks[:4]: print(x)
