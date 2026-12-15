from pathlib import Path
import pandas as pd, hashlib, json, os
from datetime import datetime, timezone
root=Path('.')
out=Path('outputs/work/imerg_recovery_20261215')
out.mkdir(parents=True,exist_ok=True)
# Product-level decision register: deliberately limited to distinct, relevant outputs.
rows=[]
def add(path, family, role, value, decision, limitation, confidence='medium'):
 p=Path(path); exists=p.exists(); rows.append({'family':family,'path':path,'exists':exists,'bytes':p.stat().st_size if exists else None,'sha256':hashlib.sha256(p.read_bytes()).hexdigest() if exists and p.is_file() else '', 'role':role,'scientific_value':value,'decision':decision,'limitation':limitation,'confidence':confidence})
# Full-Syria terrain screen
for f,role,val,dec,lim in [
('outputs/reports/chirps_imerg_fullgrid_terrain_cell_metrics.csv','core_cell_panel','ربط تضاريس كامل شبكة سوريا 7,428 خلية مع مقاييس CHIRPS/IMERG للفترة المختارة.','KEEP_AS_PRIMARY_SUPPORT','15 شهراً منتقاة وليست عينة مناخية عشوائية؛ maxima قد تكون في أشهر مختلفة بين المنتجين.'),
('outputs/reports/chirps_imerg_fullgrid_terrain_associations.csv','main_diagnostic','النتيجة المركزية: ارتباط الميل مع فرق أقصى المطر -0.0159 ومع النسبة -0.0155؛ بعد الضبط المكاني/الارتفاع +0.0082 و-0.0069.','KEEP_AS_NEGATIVE_RESULT','ارتباطات ضعيفة جداً؛ لا تدعم تفسيراً تضاريسياً وطنياً قوياً.'),
('outputs/reports/chirps_imerg_fullgrid_terrain_spatial_block_bootstrap.csv','spatial_sensitivity','فواصل الكتل 0.25/0.5/1 درجة تشمل الصفر في كل حالات الميل والنتيجة.','KEEP_AS_ROBUSTNESS','250 تكراراً؛ حساسية لا تثبت الاستقلال المكاني.'),
('outputs/reports/chirps_imerg_fullgrid_terrain_quintile_summary.csv','descriptive_summary','فحص الفروق عبر أخماس الارتفاع والميل.','SUPPORTING_ONLY','لا يظهر تدرجاً رتيباً متماسكاً.'),
('outputs/reports/chirps_imerg_fullgrid_terrain_threshold_overlap.csv','threshold_diagnostic','تداخل خلايا تجاوز عتبات maxima؛ Jaccard 0.796 عند 250mm و0.178 عند 400mm و0 عند 500mm.','KEEP_AS_THRESHOLD_DIAGNOSTIC','العتبات على maxima خلال 15 شهراً منتقاة؛ ليست حدّاً فيزيائياً عاماً.'),
('outputs/reports/chirps_imerg_fullgrid_terrain_quintile_edges.csv','method_intermediate','حدود أخماس التضاريس.','RETAIN_AS_INTERMEDIATE','لا يعرض كمنتج علمي مستقل.')]: add(f,'full_syria_terrain_7428',role,val,dec,lim,'high')
# Extreme pixel recurrence / terrain / product discrepancy
for f,role,val,dec,lim in [
('outputs/reports/chirps_extreme_pixel_recurrence_thresholds.csv','recurrence_summary','168 شهراً؛ 206 خلايا تجاوزت 500mm مرة على الأقل، و48 تجاوزتها في خمسة أشهر على الأقل، وست خلايا في عشرة أشهر أو أكثر.','KEEP_AS_DIAGNOSTIC_FINDING','العتبات screening فقط وليست return periods أو تحققاً.'),
('outputs/reports/chirps_extreme_pixel_recurrence_top30.csv','hotspot_list','قائمة أعلى 30 خلية وتكرار تجاوز 500/700mm.','SUPPORTING_ONLY','قائمة انتقائية وليست تمثيلاً وطنياً.'),
('outputs/reports/chirps_extreme_pixel_spatial_records.csv','spatial_detail','إحداثيات خلايا تجاوز 500mm وتكرارها.','RETAIN_AS_SPATIAL_DETAIL','تعتمد على CHIRPS وحده ولا تثبت صحة المطر.'),
('outputs/reports/chirps_extreme_pixel_dem_samples.csv','terrain_subset','206 خلية تجاوزت 500mm مرتبطة بـCopernicus DSM؛ الارتباط الوصفي للتكرار مع الارتفاع 0.566 ومع الميل 0.379.','KEEP_WITH_STRONG_QUALIFICATION','العينة منتقاة بالعتبة ومحدودة بتغطية أربعة بلاطات غربية؛ DSM وميل محسوب على شبكة 30m.'),
('outputs/reports/chirps_terrain_all_grid_cells.csv','local_control_context','712 خلية ضمن نافذة البلاطات الأربع: 206 حدث و506 دون حدث؛ median slope 12.7 مقابل 2.1 درجة.','SUPPORTING_LOCAL_CONTEXT_ONLY','ليس تغطية سوريا؛ لا تعميم وطني، والاعتماد المكاني لم يُحل بالكامل.'),
('outputs/reports/chirps_extreme_pixel_cross_product_comparison.csv','cross_product_case_study','فروق كبيرة في حالة ديسمبر 2012؛ CHIRPS 1,027.5mm مقابل CERRA 323.9 وERA5 185.5 وPOWER/MERRA-2 287.7 عند نقاط/شبكات غير متطابقة.','KEEP_AS_CASE_STUDY_ONLY','مقارنة مواقع قريبة بدعم مكاني مختلف؛ ليست validation أو دليلاً على خطأ منتج.'),
('outputs/reports/imerg_chirps_extreme_pixel_comparison.csv','satellite_cross_product_case_study','ثلاث حالات: CHIRPS/IMERG نحو 2.80 في ديسمبر 2012 و2.91 و2.66 لموسمين منتقين.','KEEP_AS_CASE_STUDY_ONLY','ثلاث حالات فقط؛ أقرب خلية IMERG 0.1°، ليست مقارنة pixel-equivalent ولا gauge validation.'),
('outputs/reports/chirps_extreme_spatial_matched_controls.csv','matched_sensitivity','59 زوجاً محلياً matched؛ فرق الميل أصغر من مقارنة كل الخلايا.','SUPPORTING_SENSITIVITY_ONLY','مطابقة greedy، 59/206 فقط، وما زال الاعتماد المكاني قائماً.'),
('outputs/reports/chirps_extreme_nearest_controls_with_replacement.csv','matched_sensitivity','حساسية nearest controls مع إعادة استخدام control.','DO_NOT_TREAT_AS_INDEPENDENT_CONFIRMATION','controls متكررة؛ ليست عينة مستقلة.'),
('outputs/reports/chirps_threshold_terrain_summary.csv','threshold_sensitivity','فرق الميل بين خلايا الحدث وغير الحدث يتزايد مع العتبة؛ نحو 5.7° عند 300mm إلى 13.6° عند 700mm.','KEEP_AS_EXPLORATORY','المجموعات محددة من CHIRPS threshold events، ولا تمثل اختباراً سببياً.'),
('outputs/reports/chirps_threshold_terrain_spatial_block_sensitivity.csv','threshold_spatial_sensitivity','فواصل الميل المكانية موجبة عبر العتبات 300–700mm في إعدادات الكتل المختبرة.','KEEP_WITH_QUALIFICATION','نوافذ مكانية محدودة (أربعة بلاطات) وعدد كتل قليل عند 1°؛ ليس تعميماً وطنياً.')]: add(f,'chirps_extreme_recurrence_terrain',role,val,dec,lim,'medium')
# Existing products covered by prior reviews: record no new endorsement.
for f,role,val,dec,lim in [
('outputs/reports/chirps_merra2_terrain_association_summary.csv','prior_reviewed_76point_terrain','تحليل التضاريس مع 76 نقطة POWER/MERRA-2؛ سبق تقييمه وفواصل الكتل شملت الصفر.','NO_FURTHER_DEVELOPMENT','76 نقطة API وليست شبكة MERRA-2 كاملة ولا محطات.'),
('outputs/reports/chirps_merra2_terrain_seasonal_association_summary.csv','prior_reviewed_76point_terrain','ارتباطات موسمية للتضاريس مع نسب/فروق المنتجات.','NO_FURTHER_DEVELOPMENT','نتائج استكشافية ضعيفة؛ سبق إدراجها في سجل قيمة POWER/MERRA-2.'),
('outputs/reports/chirps_merra2_terrain_spatial_block_bootstrap.csv','prior_reviewed_76point_terrain','حساسية bootstrap مكاني لتحليل نقاط POWER/MERRA-2.','NO_FURTHER_DEVELOPMENT','الفواصل لا تدعم علاقة تضاريسية مستقرة؛ لا تكرر التحليل.')]: add(f,'previously_reviewed_power_merra2',role,val,dec,lim,'high')
reg=pd.DataFrame(rows)
reg.to_csv(out/'remaining_spatial_terrain_product_value_register.csv',index=False,encoding='utf-8-sig')
# Verify file integrity against inventory where available.
inv=pd.read_csv('catalog/file_inventory.csv'); invmap=dict(zip(inv.path,inv.sha256))
checks=[]
for r in rows:
 if r['exists'] and r['path'] in invmap: checks.append((r['path'],r['sha256']==invmap[r['path']]))
# Add report and QA later, then inventory all newly generated artifacts.
report='''# مراجعة منتجات المقارنة المكانية والتضاريس المتبقية\n\n**تاريخ المراجعة:** 2026-12-15  \n**المجموعة:** `precipitation_cross_product_validation`  \n**القرار:** المراجعة التحليلية لهذه الحزمة اكتملت مبدئياً؛ حالة المجموعة العامة تبقى `PARTIALLY_REVIEWED` بسبب فجوة 168 شهراً (153 ملف IMERG مفقوداً وغياب CHIRPS monthly rasters من المسار المعتمد).\n\n## 1. النتيجة الوطنية الأوضح: لا يوجد تفسير تضاريسي قوي لفروق CHIRPS–IMERG\n\nتم ربط شبكة سوريا كاملة (7,428 خلية CHIRPS بدقة 0.05°) بتضاريس Copernicus GLO-30، مع مقارنة CHIRPS وIMERG خلال 15 شهراً منتقاة من ثلاث حالات مطرية. ارتباط Spearman للميل مع فرق أقصى المنتجين `-0.0159`، ومع نسبة أقصى المنتجين `-0.0155`. بعد ضبط الرتب للارتفاع وخطي الطول والعرض أصبحا `+0.0082` و`-0.0069`. فواصل bootstrap المكانية عند أحجام كتل 0.25° و0.5° و1° شملت الصفر في كل الحالات.\n\n**القرار:** احتفظ بهذا كـ **نتيجة سلبية مهمة**: لا تدعم البيانات تفسيراً تضاريسياً وطنياً بسيطاً لفروق المنتجين في هذه العينة. لا داعي لتوسيع هذا المسار أو إضافة مؤشرات تضاريس أخرى الآن.\n\n## 2. بؤر CHIRPS الشهرية الشديدة: نتيجة تشخيصية مستقلة ولكنها ليست تحققاً\n\nفي 168 شهراً (أكتوبر 2001–أبريل 2025)، تجاوزت 206 خلايا عتبة 500mm مرة واحدة على الأقل؛ 48 خلية تجاوزتها في خمسة أشهر أو أكثر، وست خلايا في عشرة أشهر أو أكثر. في عينة الخلايا الـ206 المرتبطة بتغطية Copernicus DSM، كان ارتباط تكرار تجاوز 500mm بالارتفاع `rho=0.566` وبالميل `rho=0.379`. وفي مقارنة محلية ضمن 712 خلية من أربعة بلاطات غربية، كان وسيط الميل 12.7° للخلايا التي تجاوزت العتبة مقابل 2.1° لغيرها.\n\nهذه النتائج **مشروطة باختيار الخلايا من تجاوز CHIRPS نفسه**، وبنطاق مكاني غربي محدود. كما أن DEM هو DSM، والميل مشتق من جوار صغير. لا تثبت النتائج أن المطر صحيح أو خاطئ، ولا أن التضاريس سببت القيم العالية. تبقى فحوصات التكرار مفيدة لتحديد خلايا تستحق مراقبة خاصة، لا لتصحيح البيانات أو معايرتها.\n\n## 3. حالة المقارنة المستقلة عند أقصى القيم\n\nعند خلية CHIRPS القصوى في ديسمبر 2012، قيمة CHIRPS `1,027.5mm` مقابل نحو `323.9mm` في CERRA، `185.5mm` في ERA5، و`287.7mm` في POWER/MERRA-2. كما أن حالات IMERG الثلاث المنتقاة أعطت نسب CHIRPS/IMERG قرابة `2.80` و`2.91` و`2.66`. هذه **فروق منتجية كبيرة تستحق الإبقاء كدراسة حالة**، لكن الشبكات والدعم المكاني مختلفان، وIMERG/ERA5/CERRA/MERRA-2 ليست قياسات أرضية متزامنة عند نفس البكسل. لا توجد محطة محلية مستقلة تحسم أي منتج أقرب للحقيقة.\n\n## 4. ما لا يستحق مزيداً من التطوير حالياً\n\n- لا توسعة جديدة لتحليل ارتفاع/ميل 76 نقطة POWER/MERRA-2؛ تمت مراجعته سابقاً، وفواصل bootstrap المكانية لا تدعم علاقة مستقرة.\n- لا نعامل ملف 712 خلية كتحليل وطني؛ إنه سياق محلي ضمن أربعة بلاطات DEM فقط.\n- لا نستخدم controls مع إعادة الاستخدام كدليل مستقل، ولا نضخم قيمة المطابقة greedy ذات 59 زوجاً.\n- لا نعيد حساب full-period CHIRPS–IMERG ولا نزعم إعادة إنتاجه: 153 من 168 ملف IMERG مفقود، ومسار CHIRPS الشهري القياسي خالٍ.\n- لا نقصّ أو نصحّح أو نستبعد القيم القصوى من CHIRPS لمجرد اختلافها عن منتجات أخرى.\n\n## 5. قائمة النتائج التي تستحق العرض\n\n1. **النتيجة الرئيسية السلبية:** تضاريس سوريا لا تفسر بصورة رتيبة فروق CHIRPS–IMERG في لوحة 15 شهراً؛ الارتباطات قريبة من الصفر وفواصل الكتل تشمل الصفر.\n2. **لوحة مراقبة استكشافية:** خلايا CHIRPS التي تجاوزت 500mm وتكرار التجاوز عبر 168 شهراً، مع تنبيه أنها ليست return levels ولا تحققاً.\n3. **دراسة حالة موثقة:** التباين الكبير بين CHIRPS وCERRA/ERA5/IMERG عند أقصى الخلايا الغربية، مع إظهار اختلاف الشبكات وغياب gauge validation.\n\n## 6. سجل الملفات\n\nالتفاصيل على مستوى كل منتج وقرار الاحتفاظ به أو تركه موجودة في `remaining_spatial_terrain_product_value_register.csv`. لا تمثل هذه المراجعة إعادة بناء للمنتجات؛ إنها تقييم للقيمة والحدود اعتماداً على الجداول والتقارير الموجودة.\n'''
(out/'REMAINING_SPATIAL_TERRAIN_PRODUCT_REVIEW_AR.md').write_text(report,encoding='utf-8')
# Verify register and inventory hashes
qa={'products':len(reg),'missing_products':reg.loc[~reg.exists,'path'].tolist(),'inventory_hash_checks':len(checks),'inventory_hash_mismatches':[p for p,ok in checks if not ok],'all_inventory_hashes_match':all(ok for _,ok in checks),'review_report_exists':(out/'REMAINING_SPATIAL_TERRAIN_PRODUCT_REVIEW_AR.md').exists()}
(out/'remaining_spatial_terrain_product_review_qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
# Add all review artifacts to inventory.
inv=pd.read_csv('catalog/file_inventory.csv'); known=set(inv.path)
new=[]
for p in [out/'remaining_spatial_terrain_product_value_register.csv',out/'REMAINING_SPATIAL_TERRAIN_PRODUCT_REVIEW_AR.md',out/'remaining_spatial_terrain_product_review_qa.json']:
 rel=p.as_posix()
 if rel not in known:
  b=p.read_bytes(); new.append({'path':rel,'area':'outputs','folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix.lower().lstrip('.'),'size_bytes':len(b),'modified_utc':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(b).hexdigest()})
if new: inv=pd.concat([inv,pd.DataFrame(new)],ignore_index=True); inv.to_csv('catalog/file_inventory.csv',index=False,encoding='utf-8-sig')
# Register review outputs and reviewed source/product paths in group links.
links=pd.read_csv('catalog/analysis_group_file_links.csv'); gid='precipitation_cross_product_validation'; existing=set(links.loc[links.group_id==gid,'file_path'])
addlinks=[]
def link(path,role,status,cls,note):
 if path not in existing: addlinks.append({'group_id':gid,'file_role':role,'file_path':path,'relationship_status':status,'evidence_or_note':note,'product_class':cls}); existing.add(path)
for r in rows:
 p=r['path'];
 if p.startswith('outputs/reports/'):
  cls='core_summary' if r['role'] in ['core_cell_panel','recurrence_summary','cross_product_case_study','satellite_cross_product_case_study'] else ('sensitivity' if 'sensitivity' in r['role'] else 'diagnostic')
  link(p,'reviewed_analysis_product','reviewed_value_assessment',cls,r['decision']+'; '+r['limitation'])
for p,role,cls,note in [
('outputs/reports/chirps_extreme_pixel_recurrence_thresholds.csv','summary_or_manifest','core_summary','ملخص تكرار العتبات على 168 شهراً.'),
('outputs/reports/chirps_extreme_pixel_recurrence_top30.csv','diagnostic_product','diagnostic','قائمة أعلى الخلايا، دعم عرضي فقط.'),
('outputs/reports/chirps_extreme_pixel_spatial_records.csv','diagnostic_product','diagnostic','تفاصيل مكانية لخلايا العتبة.'),
('outputs/reports/chirps_extreme_pixel_dem_samples.csv','analysis_product','core','206 خلايا threshold-selected مرتبطة بتضاريس Copernicus DSM.'),
('outputs/reports/chirps_terrain_all_grid_cells.csv','analysis_product','diagnostic','سياق محلي 712 خلية وليس تغطية وطنية.'),
('outputs/reports/chirps_extreme_pixel_cross_product_comparison.csv','analysis_product','core_summary','دراسة حالة مقارنة منتجات عند خلايا قصوى.'),
('outputs/reports/imerg_chirps_extreme_pixel_comparison.csv','analysis_product','core_summary','ثلاث حالات CHIRPS–IMERG؛ ليست تحققاً.'),
('outputs/reports/chirps_extreme_spatial_matched_controls.csv','sensitivity_or_uncertainty','sensitivity','59 زوجاً greedy؛ حساسية فقط.'),
('outputs/reports/chirps_extreme_nearest_controls_with_replacement.csv','sensitivity_or_uncertainty','sensitivity','controls مع إعادة استخدام؛ ليس تأكيداً مستقلاً.'),
('outputs/reports/chirps_threshold_terrain_summary.csv','diagnostic_product','diagnostic','حساسية عتبات المطر والتضاريس.'),
('outputs/reports/chirps_threshold_terrain_spatial_block_sensitivity.csv','sensitivity_or_uncertainty','sensitivity','حساسية كتل مكانية ضمن نطاق محدود.'),
('docs/CHIRPS_EXTREME_PIXEL_RECURRENCE.md','method_or_provenance_document','documentation','تعريف العتبات والفترة والقيود.'),
('docs/CHIRPS_EXTREME_PIXEL_TERRAIN_ASSOCIATION.md','method_or_provenance_document','documentation','منهج ربط الخلايا الشديدة بالتضاريس وحدود الاستدلال.'),
('docs/CHIRPS_IMERG_FULLGRID_TERRAIN.md','method_or_provenance_document','documentation','تصميم ونتائج فحص التضاريس على 7,428 خلية.'),
('src/analyze_chirps_extreme_pixel_recurrence.py','analysis_script_candidate','builder_reference','مرشح كاتب تحليل تكرار القيم القصوى.'),
('src/analyze_chirps_extreme_pixel_dem.py','analysis_script_candidate','builder_reference','مرشح كاتب ربط DEM بالخلايا القصوى.'),
('src/analyze_chirps_terrain_grid_context.py','analysis_script_candidate','builder_reference','مرشح كاتب سياق 712 خلية.'),
('src/analyze_chirps_threshold_terrain_sensitivity.py','analysis_script_candidate','builder_reference','مرشح كاتب حساسية عتبات التضاريس.'),
('src/bootstrap_chirps_threshold_terrain_sensitivity.py','analysis_script_candidate','builder_reference','مرشح كاتب bootstrap لحساسية العتبات.'),
('src/analyze_chirps_imerg_fullgrid_terrain.py','analysis_script_candidate','builder_reference','كاتب مرشح لتحليل التضاريس الوطني الكامل.'),
('docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md','method_or_provenance_document','documentation','تحقيق مصدر القيم القصوى ومقارنة CERRA/ERA5/IMERG/MERRA-2.')]: link(p,role,'reviewed_value_assessment' if p.startswith('outputs/') else 'candidate_builder_or_verified_document','builder_reference' if p.startswith('src/') else cls,note)
if addlinks: links=pd.concat([links,pd.DataFrame(addlinks)],ignore_index=True); links.to_csv('catalog/analysis_group_file_links.csv',index=False,encoding='utf-8-sig')
# Update only group narrative fields, keep status PARTIALLY_REVIEWED.
r=pd.read_csv('catalog/analysis_group_register.csv'); i=r.index[r.group_id==gid][0]
r.at[i,'files']=str(r.at[i,'files'])+';outputs/work/imerg_recovery_20261215/remaining_spatial_terrain_product_value_register.csv;outputs/work/imerg_recovery_20261215/REMAINING_SPATIAL_TERRAIN_PRODUCT_REVIEW_AR.md;outputs/work/imerg_recovery_20261215/remaining_spatial_terrain_product_review_qa.json'
r.at[i,'completed_analysis']=str(r.at[i,'completed_analysis'])+' تمت مراجعة الحزمة المكانية/التضاريس المتبقية: ربط تضاريس شبكة سوريا الكاملة 7,428 خلية مع CHIRPS–IMERG في 15 شهراً منتقاة؛ معاملات الميل للفرق/النسبة -0.0159/-0.0155 وبعد الضبط +0.0082/-0.0069، وجميع فواصل الكتل المكانية تشمل الصفر. كما تمت مراجعة سجل تكرار CHIRPS الشهري لـ168 شهراً (206 خلايا تجاوزت 500mm مرة على الأقل)، وعينة 206 خلية مرتبطة بتضاريس DSM، وسياق محلي 712 خلية، وحالات المقارنة القصوى مع CERRA/ERA5/IMERG. سُجلت هذه النتائج كتشخيصات ودراسات حالة لا كتحقق أرضي.'
r.at[i,'gaps']=str(r.at[i,'gaps'])+' لا يوجد تحقق بمحطات محلية للقيم القصوى؛ عينة التضاريس المحلية 712 خلية ضمن أربعة بلاطات غربية فقط؛ تحليل الخلايا الـ206 مشروط بعتبة CHIRPS؛ مقارنة أقصى القيم مع منتجات أخرى ليست pixel-equivalent. تحليل التضاريس الوطني الكامل يستند إلى 15 شهراً منتقاة فقط، ولا يجوز تعميمه على الفترة المناخية الكاملة. '
r.at[i,'next_step']='إقفال عرض النتائج الأساسية الثلاث فقط (مقارنة 15 شهراً على الشبكة الأصلية، النتيجة السلبية للتضاريس على 7,428 خلية، ودراسة حالة القيم القصوى) مع إبقاء قيد عدم إعادة إنتاج 168 شهراً واضحاً؛ لا توسعة تضاريس أو إعادة بناء طويلة قبل استعادة المدخلات المفقودة.'
r.at[i,'last_reviewed']='2026-12-15'; r.at[i,'record_status']='PARTIALLY_REVIEWED'
r.to_csv('catalog/analysis_group_register.csv',index=False,encoding='utf-8-sig')
# Rebuild inventory for modified catalogs and audit script itself.
inv=pd.read_csv('catalog/file_inventory.csv'); known=set(inv.path); new=[]
for rel in ['catalog/analysis_group_register.csv','catalog/analysis_group_file_links.csv','catalog/file_inventory.csv']:
 p=Path(rel); b=p.read_bytes(); row={'path':rel,'area':'catalog','folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix.lower().lstrip('.'),'size_bytes':len(b),'modified_utc':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(b).hexdigest()}
 if rel in set(inv.path): inv.loc[inv.path==rel,list(row.keys())]=list(row.values())
 else: new.append(row)
if new: inv=pd.concat([inv,pd.DataFrame(new)],ignore_index=True)
inv.to_csv('catalog/file_inventory.csv',index=False,encoding='utf-8-sig')
print('PRODUCTS',len(reg),'MISSING',int((~reg.exists).sum()),'INVENTORY_HASH_CHECKS',len(checks),'MISMATCHES',sum(not ok for _,ok in checks),'NEW_LINKS',len(addlinks))
print('FILES',len(inv),'LINKS',len(links),'GROUP_STATUS',r.loc[i,'record_status'])
