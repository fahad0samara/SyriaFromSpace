from pathlib import Path
import csv, json, hashlib, datetime
root=Path('.')
# One pilot group establishes the schema; it does not pretend the full project is catalogued.
group={
 'group_id':'rainfall_chirps_v3_daily_rnl',
 'group_name_ar':'الهطول المطري — CHIRPS v3 Daily RNL',
 'group_name_en':'Rainfall — CHIRPS v3 Daily RNL',
 'scope':'Core rainfall source and its directly related daily/seasonal products; cross-product IMERG/MERRA-2 validation remains a separate group.',
 'files':'data/external/chirps_v3_daily_rnl_syria/;data/external/chirps_v3_daily_rnl_syria_pilot/;outputs/reports/chirps_v3_rnl_daily_events/;outputs/reports/chirps_v3_rnl_daily_seasonal_concentration_2026-12-14.csv;outputs/reports/chirps_v3_rnl_daily_seasonal_concentration_2026-12-14_summary.json;outputs/reports/chirps_v3_rnl_governorate_wetseason_anomaly_2024_25_vs_23season_median.csv;outputs/reports/chirps_v3_rnl_governorate_wetseason_sen_trends_2001_2025.csv;outputs/reports/chirps_v3_rnl_governorate_wetseason_sen_trends_2001_2025_fdr.csv;web/assets/unified/rasters/manifest.json;web/assets/unified/governorate_raster_statistics.json;web/assets/unified/extended_indicators.json',
 'entity':'سوريا: شبكة CHIRPS الوطنية (7,428 خلية، 0.05°، EPSG:4326)؛ ملخصات إدارية على مستوى المحافظات الـ14 عند توفر المنتج. لا تُعامل خلايا الشبكة والمحافظات ككيان مكاني واحد.',
 'available_data':'المصدر الإنتاجي: 5,094 شريحة يومية كاملة من 2001-10-01 إلى 2025-04-30، موزعة على 24 موسم أمطار من أكتوبر إلى أبريل؛ مصفوفة float32 بحجم 5094×7428؛ لا توجد أيام ناقصة داخل نوافذ المواسم؛ ترخيص CC BY 4.0 وDOI 10.15780/G2JQ0P. حزمة pilot منفصلة للاختبار: 3 أيام صالحة فقط و209 صفوف NoData ضمن فهرس 212 يوماً؛ الشرائح الثلاث تطابق المصدر الإنتاجي.',
 'completed_analysis':'تحليل بنية أحداث المطر اليومية ومؤشراتها المكانية/الزمنية؛ تركّز الهطول الموسمي؛ اتجاهات Sen للمحافظات مع ملف FDR؛ ملخصات شذوذ موسمي للمحافظات؛ إحصاءات مطر شهرية/موسمية من قيم الشبكة الأصلية؛ 168 طبقة شهرية و24 طبقة موسمية للعرض؛ دمج ملخصات المطر في المستكشف الموحد. مجلد daily_events يضم 39 ملفاً مباشراً وفق README الخاص به.',
 'gaps':'لا توجد سلسلة محطات مطر حديثة داخل سوريا للتحقق المستقل اليومي/الموسمي؛ التوقيت اليومي في CHIRPS v3 Daily RNL ناتج عن تفكيك مجاميع خماسية باستخدام ERA5 وليس رصداً يومياً مستقلاً؛ التغطية محصورة بأشهر أكتوبر–أبريل؛ خط أساس مناخي ثابت مستقل للشذوذات ليس مسجلاً كتعريف موحد لكل المنتجات؛ يلزم تدقيق علاقة كل مخرج بسكربت البناء الفعلي لأن بعض روابط الكتالوج مرشحة ساكنة فقط.',
 'next_step':'لا تنقل أو تعِد تنزيل المصدر الإنتاجي ولا تعِد إنتاج خرائط العرض الحالية. الخطوة التالية: مراجعة منتجات مجلد daily_events الـ39 وربط كل منتج بسكربت البناء ومعلمات التشغيل ودوره (أساسي/تشخيصي/حساسية/قديم)، ثم حسم تعريف خط الأساس المطري قبل أي توسع في تحليل الشذوذ. تبقى pilot للاختبار فقط.',
 'record_status':'PARTIALLY_REVIEWED',
 'confidence':'المصدر والبيانات عالية الثقة؛ اكتمال lineage على مستوى كل منتج ما زال جزئياً.',
 'last_reviewed':'2026-12-15'
}
fields=list(group)
p=Path('catalog/analysis_group_register.csv')
with p.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerow(group)
links=[
('canonical_source','data/external/chirps_v3_daily_rnl_syria/','verified_canonical','المصدر الإنتاجي المعتمد؛ لا تستبدله بحزمة pilot.'),
('source_metadata','data/external/chirps_v3_daily_rnl_syria/metadata.json','verified','بيانات المنتج والتغطية والإصدار.'),
('source_manifest','data/external/chirps_v3_daily_rnl_syria/daily_manifest.csv','verified','5,094 تاريخاً كاملاً.'),
('source_time_index','data/external/chirps_v3_daily_rnl_syria/daily_dates.csv','verified','فهرس التواريخ اليومية.'),
('source_values','data/external/chirps_v3_daily_rnl_syria/daily_precipitation_mm.npy','verified','مصفوفة القيم اليومية الأصلية.'),
('source_grid','data/external/chirps_v3_daily_rnl_syria/grid_cells.csv','verified','تعريف 7,428 خلية.'),
('test_only','data/external/chirps_v3_daily_rnl_syria_pilot/','verified_test_only','لا يستخدم للإنتاج؛ يحفظ حالياً للتاريخ والاختبار.'),
('analysis_collection','outputs/reports/chirps_v3_rnl_daily_events/','verified_folder_inventory;product_lineage_partial','39 ملفاً مباشراً؛ يلزم تعيين builder لكل منتج.'),
('analysis_summary','outputs/reports/chirps_v3_rnl_daily_seasonal_concentration_2026-12-14_summary.json','verified_product','ملخص التركز الموسمي اليومي.'),
('analysis_table','outputs/reports/chirps_v3_rnl_daily_seasonal_concentration_2026-12-14.csv','verified_product','جدول التركز الموسمي.'),
('governorate_anomaly','outputs/reports/chirps_v3_rnl_governorate_wetseason_anomaly_2024_25_vs_23season_median.csv','catalogued_product;method_review_needed','شذوذ موسم 2024–2025 مقابل وسيط 23 موسماً.'),
('governorate_trend','outputs/reports/chirps_v3_rnl_governorate_wetseason_sen_trends_2001_2025.csv','catalogued_product;method_review_needed','اتجاهات Sen للمحافظات.'),
('governorate_trend_fdr','outputs/reports/chirps_v3_rnl_governorate_wetseason_sen_trends_2001_2025_fdr.csv','catalogued_product;method_review_needed','نسخة تصحيح FDR.'),
('web_display_manifest','web/assets/unified/rasters/manifest.json','delivery_asset_not_source','فهرس صور عرض مشتقة؛ ليست مصدراً علمياً.'),
('web_derived_statistics','web/assets/unified/governorate_raster_statistics.json','derived_web_data;source_builder_linked_elsewhere','إحصاءات مشتقة من الشبكة؛ يجب ربطها بمصدرها وسكربت بنائها.'),
('web_integrated_metrics','web/assets/unified/extended_indicators.json','derived_web_data;multi_source','بيانات مدمجة للواجهة؛ ليست ملف المصدر.'),
('builder_candidate','src/analyze_chirps_v3_rnl_daily_events.py','script_candidate','اسم السكربت يطابق عائلة التحليل؛ يلزم التحقق من مخرجاته المحددة.'),
('builder_candidate','src/analyze_chirps_v3_rnl_event_precipitation_concentration.py','script_candidate','مرشح لتحليل تركّز المطر؛ يلزم إثبات مخرجاته.'),
('builder_candidate','src/analyze_chirps_v3_rnl_seasonal_concentration_summary.py','script_candidate','مرشح لملخص التركز الموسمي؛ يلزم إثبات مخرجاته.'),
('builder_candidate','src/analyze_chirps_v3_rnl_governorate_temporal_trends.py','script_candidate','مرشح لاتجاهات المحافظات؛ يلزم إثبات مخرجاته.'),
('builder_candidate','tools/audit/build_governorate_raster_statistics.py','script_candidate','مرشح لبناء الإحصاءات من قيم الرستر الأصلية.'),
('builder_candidate','tools/audit/build_unified_raster_overlays.py','script_candidate','مرشح لبناء طبقات العرض المشتقة.'),
]
with Path('catalog/analysis_group_file_links.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['group_id','file_role','file_path','relationship_status','evidence_or_note'])
 for role,path,status,note in links:w.writerow([group['group_id'],role,path,status,note])
# Schema/operating rules in Arabic.
doc='''# سجل المجموعات التحليلية — Syria From Space\n\n## الغرض\nهذا السجل هو بوابة القرار قبل أي تحليل جديد أو إصلاح أو نقل ملف. لا يكفي أن يكون الملف موجوداً أو أن يظهر اسم سكربت في فهرس ساكن؛ يجب توثيق علاقته بالكيان والبيانات والتحليل والنواقص والخطوة التالية.\n\n## السلسلة الإلزامية لكل مجموعة\n\n`الملف ← الكيان ← البيانات المتوفرة ← التحليل المنجز ← النواقص ← الخطوة التالية`\n\n## الملفات\n- `analysis_group_register.csv`: سجل رئيسي؛ صف واحد لكل مجموعة تحليلية متماسكة، ويحمل الحقول الستة المطلوبة صراحةً.\n- `analysis_group_file_links.csv`: تفصيل الملفات المرتبطة بالمجموعة ودور كل ملف ودرجة ثبوت علاقته.\n- `datasets.csv` و`data_file_provenance.csv`: مصدر البيانات وملفاتها وبصماتها.\n- `products.csv` و`dataset_processing_graph.csv`: المنتجات وروابط المعالجة المرشحة؛ لا تعتبر الإحالة الساكنة دليلاً على التنفيذ الفعلي.\n\n## قواعد التسجيل\n1. المجموعة ليست مجلداً بالضرورة؛ هي موضوع/سؤال تحليلي له كيان مكاني وزمني ومصادر ومخرجات مترابطة.\n2. سجّل المسارات الفعلية للملفات، لا أسماء عامة أو تخمينات. افصل المصدر الأصلي عن المنتج المشتق وعن نسخة العرض في الويب.\n3. ميّز `verified` عن `candidate` وعن `unknown`. لا تحوّل الارتباط المرشح إلى lineage مؤكد دون فحص السكربت ومخرجاته/manifest أو إعادة بناء قابلة للتحقق.\n4. في `entity` اذكر المستوى المكاني الفعلي (شبكة، محافظة، موقع، مضلع)، ولا تخلط بين ملخصات المحافظات والبيانات الشبكية.\n5. في `available_data` سجّل التغطية الزمنية والمكانية والوحدات والدقة والقيود الجوهرية.\n6. في `completed_analysis` لا تسجل إلا التحليلات التي لها مخرجات قابلة للتعيين.\n7. في `gaps` اذكر النواقص العلمية والتقنية ونواقص lineage كلٌّ على حدة عندما يلزم.\n8. `next_step` يجب أن يكون قراراً واحداً عملياً: إصلاح، تحليل، توثيق، أو ترك كما هو. تجنب عبارات عامة مثل «المزيد من التحليل».\n9. لا تحذف أو تنقل أو تستبدل ملفاً بناءً على هذا السجل وحده. أي تغيير يتطلب مراجعة الاعتماديات والنسخ الاحتياطي وموافقة مستقلة.\n10. تبقى `national_database/` خارج نطاق هذا السجل التشغيلي ولا تدمج معها بياناتها أو مخازنها.\n\n## حالات السجل\n- `NOT_REVIEWED`: لم تراجع المجموعة بعد.\n- `PARTIALLY_REVIEWED`: ثبتت بعض العناصر وبقيت روابط/مخرجات أو نواقص غير محسومة.\n- `REVIEWED`: اكتملت مراجعة الأدلة المحددة، مع بقاء القيود العلمية معلنة.\n- `ACTION_REQUIRED`: توجد مشكلة محددة تمنع الاستخدام أو المقارنة.\n- `LEAVE_AS_IS`: لا يوجد مبرر لتغيير المجموعة حالياً.\n\n## المجموعة التجريبية الأولى\nبدأنا بمجموعة `rainfall_chirps_v3_daily_rnl` لأنها تملك مصدراً إنتاجياً موثقاً، وحزمة اختبار منفصلة، وتحليلات يومية وموسمية متعددة. سجلها الحالي `PARTIALLY_REVIEWED`: بيانات المصدر موثقة، لكن ربط كل منتج من مخرجات الأحداث اليومية بسكربت البناء ومعلمات التشغيل لم يكتمل. لذلك لا نبدأ تحليلاً مطرياً مكرراً قبل إغلاق هذه الفجوة.\n'''
Path('catalog/ANALYSIS_GROUP_REGISTER_AR.md').write_text(doc,encoding='utf-8')
# Basic validation: CSV schema, nonempty six required fields, all listed file paths exist (directory paths allowed).
with p.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
assert len(rows)==1
required=['files','entity','available_data','completed_analysis','gaps','next_step']
assert all(rows[0][k].strip() for k in required)
missing=[]
for row in csv.DictReader(Path('catalog/analysis_group_file_links.csv').open(encoding='utf-8-sig',newline='')):
 if not (root/row['file_path']).exists(): missing.append(row['file_path'])
print(json.dumps({'group_rows':len(rows),'file_links':len(links),'required_fields_complete':True,'missing_link_paths':missing,'register':str(p)},ensure_ascii=False))
