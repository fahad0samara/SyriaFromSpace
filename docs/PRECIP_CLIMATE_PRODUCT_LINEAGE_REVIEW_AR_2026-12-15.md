# مراجعة منتجات الهطول والمناخ — استكمال ربط المخرجات بالكود

## نطاق المرحلة

من أصل 299 منتجاً في مجموعة الهطول/المناخ، كانت 143 منتجاً مرتبطة باستدعاء كتابة مباشر، و124 لها إشارات كود مرجعية فقط، و32 لم يظهر لها مرجع حرفي مباشر. فحصنا الآن أنماط أسماء الملفات الديناميكية (f-strings) ومراجع التقارير التي لا يلتقطها البحث الحرفي.

## نتيجة مراجعة الـ32

- **24 منتجاً** رُبطت بأنماط كتابة ديناميكية مؤكدة في أربعة سكربتات تحليل/رسم: `src/analyze_terrain_0p5deg_cell_precipitation.py`، `src/plot_terrain_0p5deg_cell_maps.py`، `src/build_terrain_scale_sensitivity.py`، و`src/analyze_terrain_scale_sensitivity.py`.
- **منتجان** موثقان في تقرير التحقيق كمجموعتي خرائط CHC الرسمية: montage لخرائط QC الشهرية وmontage لخرائط محطات سوريا. لا يوجد writer محلي مباشر مثبت؛ المصدر الخارجي موثق.
- **منتج واحد** هو CSV ranking موثق كتصدير من المتصفح/المستكشف الموحد، وليس ملفاً ينتجه سكربت Python.
- **5 منتجات** بقيت دون مصدر إنشاء حاسم: `_rain_qa_preview.jpg`، وملفا extreme-pixel/connectivity CSV، و`unified_monthly_rainfall_atlas.png`، و`unified_monthly_rainfall_qa.json`.

كل المنتجات الـ32 موجودة في الجرد مع SHA-256. الربط الديناميكي يثبت مسار الإنشاء، لكنه لا يثبت وحده صحة الاستنتاج العلمي أو اكتمال lineage للمدخلات.

## تفاصيل المخرجات الديناميكية

- association CSV لمصدري Copernicus وNASADEM: `analyze_terrain_0p5deg_cell_precipitation.py`، سطر 43.
- 10 جداول terrain-scale لكل سيناريو/DEM: `build_terrain_scale_sensitivity.py`، سطر 111.
- 3 رسوم slope/tri مقابل precipitation ratio: `analyze_terrain_0p5deg_cell_precipitation.py`، سطر 65.
- 6 خرائط DEM × metric: `plot_terrain_0p5deg_cell_maps.py`، سطر 29.
- 3 رسوم scale sensitivity: `analyze_terrain_scale_sensitivity.py`، سطر 67.

السجل التفصيلي `catalog/precip_climate_dynamic_writer_evidence_20261215.csv` يتضمن مسار كل منتج، وبصمته، ونمط writer أو الدليل الوثائقي، وبصمة سكربت الإنشاء حيث أمكن.

## القرار

لا تُؤرشف أو تُحذف أي من هذه الملفات حالياً. الـ22 المرتبطة بالأنماط الديناميكية مخرجات تحليل قابلة للتفسير مع سكربتاتها. مجموعتا CHC وملف التصدير تُحفظ كأدلة مصدر/واجهة. تبقى الخمسة الأخيرة للمراجعة اليدوية قبل أي قرار.


## مراجعة المخرجات المرجعية فقط

من الـ299 منتجاً، هناك **124 منتجاً** لا يملك استدعاء كتابة مباشراً لكنه يظهر في مراجع/استخدامات لاحقة. سجل التدقيق يحصي **239 إحالة مرجعية**، ويذكر 92 سكربتاً فريداً في خانة script references (من `src/` و`tools/` و`tests/` وبعض سكربتات الجذر). 42 منتجاً من هذه المجموعة لا يملك اسم سكربت واضحاً في حقل المرجع، رغم وجود عدّاد مرجع في سجل lineage.

وجود المنتج في اختبار أو أداة تدقيق لا يثبت أنه اعتماد إنتاجي؛ لذلك لا نغيّر هذه المجموعة تلقائياً إلى `retain_supporting_data` ولا نؤرشفها. تبقى للمراجعة حتى نميز بين المدخلات المستخدمة فعلياً، والاختبارات، ومراجع التوثيق.


## Reference-only use classification — 2026-12-15
The 124 reference-only products were further checked against AST read calls. **58** have an actual file-read call in at least one script: 20 are read by `src/` analysis scripts, 45 by tests, 7 by audit tools, and 2 by root visualization scripts (sets overlap). Within the 58, 33 are test-only reads and 2 are audit-tool-only reads; 21 products have source/root analysis readers and were classified as `retain_supporting_data`, while 35 test/audit-only products were classified as `validation_evidence`. The remaining 24 have named script references but no explicit read call found; 42 have no clear script name. No files were removed.

Current master triage dispositions (835 products):
- `review_scientific_value`: 492
- `retain_supporting_data`: 119
- `retain_current_validation`: 88
- `review_animation_sequence`: 50
- `validation_evidence`: 37
- `retain_current_analysis_output`: 37
- `archive_candidate_keep_original`: 8
- `retain_publication_output`: 2
- `review_lineage_before_use`: 2


## النتيجة النهائية لفرز مجموعة الهطول/المناخ — 15 ديسمبر 2026

من أصل 299 منتجاً في المجموعة، حُسمت أدوار 294 منتجاً بعد مراجعة lineage والاستخدام والنتائج العلمية. بقيت خمسة ملفات فقط `review_lineage_before_use`: `_rain_qa_preview.jpg`، و`chirps_monthly_extreme_pixel_records_ge500.csv`، و`chirps_spatial_connectivity_sensitivity.csv`، و`unified_monthly_rainfall_atlas.png`، و`unified_monthly_rainfall_qa.json`. لا تستخدم ولا تؤرشف هذه الملفات قبل حسم مصدرها.

تمت مراجعة 71 منتجاً من المقارنة الكاملة CHIRPS–IMERG، و55 منتج تضاريس، و14 منتج CHIRPS v3 RNL/دعم محطات، و22 منتج NASA POWER/MERRA-2، و74 منتج من مقارنة الأحداث القديمة والخلايا القصوى؛ إضافة إلى مراجعات سابقة لبقية عناصر المجموعة. راجع التقارير التخصصية المرتبطة في `docs/` وسجلات الأدلة في `catalog/`.

التوزيع النهائي للمجموعة: 95 `retain_current_analysis_output`، و80 `retain_current_validation`، و77 `retain_supporting_data`، و41 `validation_evidence`، و5 `review_lineage_before_use`، و1 `retain_publication_output`. لا توجد منتجات متبقية تحت `review_scientific_value`. لم يُحذف أو يُنقل أي ملف.


## متابعة lineage — 15 ديسمبر 2026

بعد إعادة إنتاج سجل الخلايا القصوى وجدول connectivity، وتحديد دور لقطة الواجهة وسجل QA، انخفض عدد العناصر الخمسة المعلقة في مجموعة الهطول/المناخ إلى عنصر واحد فقط: `outputs/figures/_rain_qa_preview.jpg`. بقي الكاتب المباشر غير مستعاد لبعض الملفات التاريخية، لكن المصدر/الاشتقاق أو دور QA أصبح مثبتاً بما يكفي لتحديد الاحتفاظ والاستخدام. تفاصيل المقارنات وحدودها في `docs/PRECIP_SELECTED_EXTREME_LEGACY_LINEAGE_REVIEW_AR_2026-12-15.md`.
