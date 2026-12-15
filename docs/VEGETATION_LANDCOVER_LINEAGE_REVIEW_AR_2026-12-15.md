# مراجعة منتجات الغطاء النباتي واستخدامات الأراضي — 15 ديسمبر 2026

**النطاق:** 74 منتجاً في `vegetation_and_landcover`.

## مصادر البيانات الأساسية

- 48 رستر MOD13Q1 NDVI شتوياً (24 موسماً × بلاطتين h20v5/h21v5)، شبكة MODIS sinusoidal بدقة 231.656 م. جميع الملفات موجودة ومطابقة SHA-256 للجرد التاريخي.
- 48 رستر `VALID_COUNT` مرافقة، جميعها موجودة ومطابقة SHA-256؛ استعادة 47 منها تمت في 2026-12-14 وواحد كان موجوداً مسبقاً. manifest الحالي يصنف 96/96 NDVI/count كـ`present_verified`.
- ESA WorldCover 2021 v200 مصدر 10 م؛ جُمّع فئوياً بطريقة modal إلى شبكة MODIS. هذه طبقة مرجعية لسنة 2021 فقط، وليست سلسلة تغيرات غطاء أرضي 2001–2025.
- البيانات الإدارية COD-AB ADM0/ADM1 v02 تستخدم كأقنعة/وحدات تجميع ثابتة، وليست حدوداً قانونية أو مساحية.

## المنتجات والتحليلات

- ملخص stratified NDVI: 154 صفاً (14 محافظة ×11 فئة)، وملخص موسمي حسب المحافظة: 3,696 صفاً (24×14×11)، وملخص وطني للفئات السبع المفسرة: 168 صفاً.
- WorldCover class summary: سبع فئات وطنية، بينما الفئات الصغيرة جداً مثل herbaceous wetland (427 بكسلاً trend-valid) لا يصح تعميم نتائجها أو ترتيبها.
- الخرائط: اتجاه NDVI pixel-wise لكل عقد، late-five مقابل early-five، الاتجاهات حسب المحافظة، NDVI حسب الفئة، وخريطة WorldCover على شبكة MODIS.
- `syria_green_pulse_2001_2025.gif`: 24 إطاراً، 900ms لكل إطار، 904×836، مدة 21.6 ثانية، loop مستمر؛ نسخة web مطابقة تماماً SHA-256.
- التفسير العلمي: NDVI مؤشر اخضرار/استجابة طيفية وليس غلة أو كتلة حيوية أو إنتاجية. اتجاهات OLS وصفية بلا دلالة إحصائية أو استدلال سببي. WorldCover 2021 لا يسمح باستنتاج انتقالات الغطاء الأرضي التاريخية.

## عنصر يحتاج حسم lineage

- `outputs/reports/chirps_v3_rnl_daily_events/governorate_specific_event_ndvi_correlations.csv` (70 صفاً، 14 محافظة ×5 مقاييس، n=24) تقرؤه اختبارات قديمة، لكن لا يوجد writer مطابق له في سكربتات المصدر الحالية؛ السكربت الحالي يكتب `rainfall_event_ndvi_associations.csv` و`rainfall_event_ndvi_governorate_bootstrap.csv`. لذلك بقي `review_lineage_before_use` ولا يُستخدم في نشر/ادعاء جديد قبل تتبع مصدر إنشائه.

## حالة الفرز

- 13 منتجاً حُسمت كـ`retain_current_analysis_output` أو `retain_supporting_data` في هذه الجولة؛ بقي عنصر lineage واحد للمراجعة.
- لا حذف أو نقل أو إعادة تشغيل لسكربتات كتابة على المخرجات الأصلية.
- تم تصحيح توثيق count rasters المتقادم في `docs/GOVERNORATE_ANALYSIS.md` و`docs/MODIS_NDVI_WINTER_MIGRATION_READINESS.md` بعد التحقق من وجود 48/48 ومطابقة SHA-256.


## متابعة lineage — 15 ديسمبر 2026

أعيد اشتقاق `governorate_specific_event_ndvi_correlations.csv` من `governorate_rainfall_event_ndvi_panel.csv` (336 صفاً، 14 محافظة ×24 موسماً، إعداد `t1_consecutive`). طابقت النتائج السبعون القيم المخزنة، وأقصى فرق مطلق في Spearman rho بلغ 9.71e-17. لذلك يصنف الجدول كـ`validation_evidence` مشتق قابل لإعادة الإنتاج من اللوحة، وليس كمنتج مستقل أو writer حالي منفصل. لا يتغير القيد العلمي: الارتباطات وصفية بين مجاميع المحافظات/المواسم وليست قياسات pixel-matched أو علاقة سببية.
