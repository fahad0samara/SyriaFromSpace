# مراجعة منتجات MODIS LST — 15 ديسمبر 2026

**النطاق:** سجلات `land_surface_temperature` وعددها 29 في `catalog/product_retention_triage.csv`. هذه المراجعة لا تشمل بعد مجموعة `integrated_climate_vegetation_lst` ذات 35 منتجاً.

## ما تم التحقق منه

- المصدر هو Terra MODIS MOD11A2 Collection 6.1 (8-day, 1 km)، DOI: `10.5067/MODIS/MOD11A2.061`، عبر NASA LAADS DAAC.
- سجل الجرد يضم 1,296 سجل tile-granule؛ 1,294 متاحاً واثنين مفقودين، ويغطي 648 تاريخاً و24 موسماً شتوياً. السجل يحدد تاريخ 2022-10-16 ضمن التواريخ الناقصة؛ لا توجد إضافة/استيفاء لتاريخ بديل.
- جدول القياسات يحتوي 9,072 سجل محافظة-تاريخ؛ 9,058 COMPLETE و14 MISSING_BOTH_TILES، عبر 14 محافظة و648 تاريخاً. الملخص الموسمي 336 صفاً (14×24)، والاتجاهات 84 صفاً (14 محافظة×6 مؤشرات).
- ملف `modis_lst_8day_governorate_metrics.csv` هو الجدول التحليلي الأساسي، ويُقرأ في سكربت `src/analyze_lst_governorate_series.py` لإنتاج ملخص الشتاء والاتجاهات والشذوذات والارتباطات.
- `modis_lst_8day_governorate_metrics_cache.csv` مطابق تماماً للملف النهائي في الحجم (3,296,114 bytes) وSHA-256؛ احتُفظ به كأثر cache ولم يُحذف.
- ملفات الملخص الموسمي والاتجاهات والشذوذات تُستهلك لاحقاً في التصوير وبناء ملفات المحافظات والربط مع المطر/NDVI. الارتباطات موصوفة صراحةً بأنها descriptive association فقط، دون استدلال سببي أو قيم p.
- فحوص QA لشتاءي 2002–03 و2017–18 تغطي سجلات يومية/ملخصات لـ14 محافظة؛ سكربت `src/build_lst_qa_two_winter_report.py` يقرأ الملفات الأربعة ويكتب مقارنة 14 محافظة وتقرير Markdown. هذه أدلة تحقق وليست سلسلة زمنية مستقلة.
- لقطة الهجرة تؤكد أن ملفات HDF الخام غير محفوظة محلياً؛ المعالجة كانت تنزّل مؤقتاً ثم تحذف الملفات الخام. لذلك inventory/metrics/QA لا تعادل أرشيف HDF الأصلي.
- ملفات MOD13Q1 NDVI الـ48 في `data/processed/modis_codab_winter` منتج منفصل، ولا يجوز اعتبارها مدخلات LST أو خلطها مع MOD11A2.

## فرز أولي محدّث

تم تحديث التصنيف المقترح لسجلات LST الـ29 فقط في triage، وفقاً لدليل الاستخدام/الكتابة المتاح:
- `validation_evidence`: 14
- `review_scientific_value`: 11
- `retain_current_analysis_output`: 3
- `retain_supporting_data`: 1

## مراجعة الملفات المتبقية في مجموعة LST

- تجربة 2024–25 ذات 14 محافظة هي تحقق pipeline مستقل (27 تاريخاً، 54 granule) وليست نتيجة اتجاه/مناخ؛ لذلك صُنفت كدليل تحقق.
- ملفات حساسية الارتباط والاتجاه (24 موسماً مقابل 23) مرتبطة بصفحة `web/lst-analysis.html`، وكل نسخة web تطابق أصل `outputs/reports/` في SHA-256.
- Pilot الانحراف الأولي ذو 10 سجلات لموسمين وخمس محافظات superseded by v2 بعد تصحيح QA؛ احتُفظ بالأصل كمرشح أرشفة فقط، ولم يُنقل. v2 يبقى دليل تحقق استكشافياً غير منشور.
- ملف التغاير الجغرافي 126 صفاً (84 أساسياً +42 حساسية NDVI)، وملخص الأقاليم 27 صفاً؛ كلاهما مستخدم في التقرير والاختبارات ونسخة web مطابقة تماماً.
- `unified_lst_linkage_qa.json/png` أدلة اختبار واجهة المستكشف الموحد، لا مخرجات تحليل حراري جديدة.

## قيود وملاحظات

- لا توجد قرارات حذف أو أرشفة. جميع الملفات الأصلية باقية كما هي.
- ملفات الحساسية والتجارب والـpilot تبقى `review_scientific_value` إلى أن تتم مراجعة قيمتها العلمية وربطها بمخرجات/ادعاءات محددة.
- بعض خرائط LST المنشورة في `web/assets/lst` تظهر في manifest كمخرجات تسليم دون ربط مصدر واضح؛ كما أن مولّد الأطلس يتوقع بعض الصور في مسار `outputs/figures/modis_lst` غير الموجود حالياً. لا تُنقل أو تُعاد توليد الصور قبل إصلاح lineage.
- الفحص الحالي static؛ لم تُشغّل سكربتات التحليل أو المعالجة التي قد تكتب فوق مخرجات المشروع.

## حالة الفرز النهائية لمجموعة LST

- `validation_evidence`: 19
- `retain_current_analysis_output`: 5
- `retain_current_validation`: 3
- `retain_supporting_data`: 1
- `archive_candidate_keep_original`: 1

## أدلة الفحص

- `catalog/modis_lst_product_manifest.csv`
- `catalog/modis_lst_migration_snapshot.json`
- `catalog/lst_integrated_source_code_evidence_20261215.csv`
- `catalog/lst_integrated_read_write_evidence_20261215.csv`
- سكربتات المصدر المشار إليها داخل التقرير، وبخاصة `src/process_lst_8day_governorate_series.py`, `src/analyze_lst_governorate_series.py`, `src/build_lst_qa_two_winter_report.py`.
