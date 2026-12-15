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
