from pathlib import Path
import pandas as pd, hashlib, json, datetime
ROOT=Path('.'); GROUP='rainfall_chirps_v3_daily_rnl'
PRODUCT_DIR=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
OUT=ROOT/'outputs/work/chirps_v3_rnl_rebuild_20261215/product_value_review_20261215'; OUT.mkdir(parents=True,exist_ok=True)
links_path=ROOT/'catalog/analysis_group_file_links.csv'; inv_path=ROOT/'catalog/file_inventory.csv'; reg_path=ROOT/'catalog/analysis_group_register.csv'
links=pd.read_csv(links_path,keep_default_na=False); inv=pd.read_csv(inv_path,keep_default_na=False)
classes={
'core':('MAIN_CANDIDATE','مؤشر مطري أساسي؛ صالح للنتائج الوصفية بعد تدقيق التعريف والوحدات.'),
'core_summary':('MAIN_OR_FIGURE_CANDIDATE','ملخص أو اتجاه مكاني مفيد للنتائج/الأشكال؛ لا يساوي اختباراً سببياً.'),
'diagnostic':('SUPPLEMENT_OR_QA','تشخيص أو تصنيف مشتق؛ الأفضل عرضه في الملحق أو استخدامه لفحص الاتساق.'),
'sensitivity':('SUPPLEMENT','اختبار حساسية؛ يدعم متانة الوصف ولا يمثل عينة مستقلة.'),
'association':('EXPLORATORY_ONLY','ارتباط المطر–NDVI؛ استكشافي بسبب الاعتماد المكاني/الزمني ومحدودية التحقق.'),
'association_input':('INPUT_NOT_RESULT','لوحة وسيطة لإنتاج الارتباط؛ لا تُعرض كنتيجة مستقلة.'),
'uncertainty':('EXPLORATORY_ONLY','تقدير عدم يقين استكشافي؛ لا يزيل كل الاعتماد المكاني/الزمني.'),
'adjusted_analysis':('MAIN_CANDIDATE','???????/?????? ????? ??????? ?????? ???? ??????? ?? ??? ??????? ???????.'),
'diagnostic_qa':('METHODS_SUPPORT','??? ?????/???? ????????? ?????? ?????? ?????? ???????? ?? ?????? ??????.'),
'sensitivity_input':('INPUT_NOT_RESULT','???? ???? ???? ????????? ????????? ?? ???? ????? ?????.'),
'sensitivity_summary':('SUPPLEMENT','???? ?????? ??????? ????? ??????? ?????? ???? ?????? ?? ??? ????????.'),
'metadata':('METHODS_SUPPORT','تعريف المصدر والفترة والقيود؛ يستخدم في المنهجية لا كمنتج نتيجة.'),
'legacy_untraced':('HOLD_UNTRACED','لا يُستخدم في الورقة قبل إثبات كاتب البناء وإعادة إنتاجه.'),
'presentation':('FIGURE_ONLY','عنصر عرض مشتق؛ يجب أن يرتبط بالبيانات والنتيجة المصدرية.')}
rows=[]
for f in sorted(PRODUCT_DIR.iterdir()):
 if not f.is_file() or f.suffix.lower() not in ('.csv','.json'): continue
 rel=f.as_posix(); l=links[(links.group_id==GROUP)&(links.file_path==rel)]
 pc=l.iloc[0]['product_class'] if len(l) else 'unclassified'; status=l.iloc[0]['relationship_status'] if len(l) else 'unlinked'; note=l.iloc[0]['evidence_or_note'] if len(l) else ''
 decision,reason=classes.get(pc,('HOLD_REVIEW','تصنيف غير موجود في سجل روابط المجموعة؛ يلزم تدقيق يدوي.'))
 if f.suffix.lower()=='.csv':
  df=pd.read_csv(f); n=len(df); cols=len(df.columns); schema=';'.join(df.columns)
 else:
  obj=json.loads(f.read_text(encoding='utf-8')); n=''; cols=''; schema='JSON keys: '+','.join(obj.keys())
 rows.append({'file_path':rel,'file_name':f.name,'rows':n,'columns':cols,'schema_or_keys':schema,'product_class':pc,'relationship_status':status,'editorial_decision':decision,'review_reason_ar':reason,'lineage_evidence':note})
review=pd.DataFrame(rows); regfile=OUT/'chirps_daily_event_product_value_register.csv'; review.to_csv(regfile,index=False,encoding='utf-8-sig')
checks=[]
for _,r in review.iterrows():
 p=ROOT/r.file_path; digest=hashlib.sha256(p.read_bytes()).hexdigest(); old=inv[inv.path==r.file_path]
 checks.append({'file_path':r.file_path,'exists':p.exists(),'inventory_rows':len(old),'sha256_matches':bool(len(old)==1 and old.iloc[0]['sha256']==digest),'sha256':digest,'size_bytes':p.stat().st_size})
checks=pd.DataFrame(checks); checks.to_csv(OUT/'product_inventory_hash_reconciliation.csv',index=False,encoding='utf-8-sig')
counts=review.editorial_decision.value_counts().to_dict()
report=f'''# مراجعة قيمة منتجات CHIRPS v3 Daily RNL — 15 ديسمبر 2026

## نطاق المراجعة
تمت مراجعة جميع الملفات المباشرة ذات الامتداد CSV/JSON في `outputs/reports/chirps_v3_rnl_daily_events/` وربط كل ملف بتصنيفه وسجل lineage المتاح. هذه مراجعة تحريرية/تتبعية وليست إعادة تحقق علمي كاملة لكل خوارزمية.

- عدد المنتجات: **{len(review)}** ({int(review.file_name.str.endswith('.csv').sum())} CSV و{int(review.file_name.str.endswith('.json').sum())} JSON).
- عدد المنتجات المرتبطة بسجل المجموعة: **{int((review.relationship_status!='unlinked').sum())}/{len(review)}**.
- عدد المنتجات المطابقة لبصمات الجرد: **{int(checks.sha256_matches.sum())}/{len(checks)}**.

## قرارات الاستخدام
'''
for k,v in counts.items(): report+=f'- **{k}: {v}**\n'
report+='''
## القرار التحريري
### المرشح للنتائج الرئيسية
مؤشرات المطر اليومي/الموسمي الوطنية والمحافظاتية واتجاهاتها عبر 24 موسماً، والاتجاهات المكانية للمحافظات والمناطق الكبرى. تعرض كأنماط وصفية مستندة إلى شبكة CHIRPS، لا كقياسات محطات.

### الملحق واختبارات الحساسية
تعريفات الحدث المختلفة، استبعاد موسم/محافظة، ومصفوفات التشخيص والتصنيف. هذه تدعم تفسير المتانة ولا تمثل عينات مستقلة.

### استكشافي فقط
علاقة المطر بـNDVI والغطاء الأرضي. نتائجها حساسة للاعتماد المكاني والزمني، وبيانات المطر اليومية مشتقة زمنياً من تفكيك ERA5 لمجاميع خماسية، وWorldCover 2021 ثابت تاريخياً. لا تعرض كعلاقة سببية أو استدلال تأكيدي.

### تعليق بسبب lineage
أي منتج مصنف `HOLD_UNTRACED` يبقى خارج نتائج الورقة حتى إثبات كاتب البناء وإعادة إنتاجه أو تفسيره. لا يُحذف الملف ولا يُستبدل.

## حدود المراجعة
- وجود سكربت مرشح لا يثبت وحده أنه أنشأ النسخة الحالية؛ لذلك لم تُرفع حالات lineage تلقائياً.
- هذه المراجعة لا تعيد تنفيذ جميع الخوارزميات ولا تصادق على كل قيمة في كل صف.
- لا تغيير في بيانات المصدر أو نتائج الإنتاج، ولا حذف أو استبدال لأي منتج.
- تبقى حالة المجموعة `PARTIALLY_REVIEWED`.

## الخطوة التالية
تدقيق منهجي مستقل لمؤشرات المطر اليومية/الموسمية الأساسية: تعريف العتبات، حدود المواسم، الأوزان المساحية، تفسير Sen/FDR، وحساسية المحافظات/المناطق الكبرى. لا حاجة إلى توسعة تحليل NDVI حالياً.
'''
reportfile=OUT/'CHIRPS_DAILY_PRODUCT_VALUE_REVIEW_AR.md'; reportfile.write_text(report,encoding='utf-8')
qa={'group_id':GROUP,'reviewed_products':len(review),'csv_products':int(review.file_name.str.endswith('.csv').sum()),'json_products':int(review.file_name.str.endswith('.json').sum()),'linked_products':int((review.relationship_status!='unlinked').sum()),'unlinked_products':int((review.relationship_status=='unlinked').sum()),'inventory_hash_matches':int(checks.sha256_matches.sum()),'inventory_hash_total':len(checks),'all_hashes_match':bool(checks.sha256_matches.all()),'editorial_decisions':counts,'production_files_modified':False,'source_data_modified':False,'group_status_retained':'PARTIALLY_REVIEWED'}
qafile=OUT/'product_value_review_qa.json'; qafile.write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
script=ROOT/'tools/audit/review_chirps_daily_event_products.py'
# Reproducibility script is the running source file; register all artifacts including itself.
new_paths=[regfile,reportfile,OUT/'product_inventory_hash_reconciliation.csv',qafile,script]
for p in new_paths:
 rel=p.as_posix(); digest=hashlib.sha256(p.read_bytes()).hexdigest()
 if not (inv.path==rel).any(): inv.loc[len(inv)]={'path':rel,'area':'work' if 'outputs/work/' in rel else 'tools','folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':p.stat().st_size,'modified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':digest}
 else:
  j=inv.index[inv.path==rel][0]; inv.loc[j,'size_bytes']=p.stat().st_size; inv.loc[j,'modified_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat(); inv.loc[j,'sha256']=digest
 if not ((links.group_id==GROUP)&(links.file_path==rel)).any():
  role='product_value_review_builder' if p.suffix=='.py' else ('product_value_register' if 'register' in p.name else ('product_value_hash_qa' if 'hash_reconciliation' in p.name else ('product_value_review_qa' if p.suffix=='.json' else 'product_value_review_report')))
  pc='reproducibility' if p.suffix in ('.py','.json') else 'documentation'
  links.loc[len(links)]={'group_id':GROUP,'file_role':role,'file_path':rel,'relationship_status':'verified_review_artifact','evidence_or_note':'مراجعة قيمة المنتجات الـ39 وربط القرار التحريري بسجل lineage؛ لا تعديل للمنتجات الإنتاجية.','product_class':pc}
inv.to_csv(inv_path,index=False,encoding='utf-8-sig'); links.to_csv(links_path,index=False,encoding='utf-8-sig')
reg=pd.read_csv(reg_path,keep_default_na=False); ix=reg.index[reg.group_id==GROUP][0]
existing=[x for x in str(reg.loc[ix,'files']).split(';') if x]
reg.loc[ix,'files']=';'.join(dict.fromkeys(existing+[p.as_posix() for p in new_paths]))
reg.loc[ix,'completed_analysis']=str(reg.loc[ix,'completed_analysis'])+' مراجعة تحريرية/تتبعية لجميع منتجات daily_events المباشرة: سجل قيمة 39 منتجاً، قرار إدراج/ملحق/استكشاف/تعليق للمنتجات غير المتتبعة، ومصالحة SHA-256 مع الجرد.'
reg.loc[ix,'gaps']=str(reg.loc[ix,'gaps'])+' مراجعة قيمة المنتجات لا تعادل إعادة تنفيذ جميع الخوارزميات؛ يلزم تدقيق منهجي مستقل لمؤشرات المطر الأساسية قبل صياغة نهائية للنشر. المنتجين legacy_untraced يظلان خارج نتائج الورقة حتى إثبات lineage.'
reg.loc[ix,'next_step']='تدقيق منهجي لمؤشرات المطر اليومية/الموسمية الأساسية واتجاهات Sen/FDR (تعريف العتبات، حدود المواسم، الأوزان المساحية، تعدد الاختبارات، وحساسية المحافظات/المناطق الكبرى). لا توسعة NDVI حالياً؛ إبقاء المجموعة PARTIALLY_REVIEWED.'
reg.loc[ix,'confidence']='تم جرد المنتجات المباشرة وتصنيفها تحريرياً؛ لا تزال مراجعة الخوارزميات الأساسية مطلوبة. المطر–NDVI استكشافي فقط؛ منتجان legacy بلا builder مؤكد.'
reg.loc[ix,'record_status']='PARTIALLY_REVIEWED'; reg.loc[ix,'last_reviewed']='2026-12-15'; reg.to_csv(reg_path,index=False,encoding='utf-8-sig')
print(json.dumps(qa,ensure_ascii=False,indent=2)); print('OUT',OUT.as_posix()); print('DECISIONS',review.groupby(['product_class','editorial_decision']).size().to_string())
