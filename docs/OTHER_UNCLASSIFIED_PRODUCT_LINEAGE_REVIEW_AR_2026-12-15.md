# مراجعة مجموعة المنتجات غير المصنفة — 15 ديسمبر 2026

**النطاق:** 174 منتجاً في `other_or_unclassified`. المراجعة ستتم على مجموعات مترابطة حسب المصدر والوظيفة، دون حذف أو نقل.

## الدفعة الأولى: ملفات الإطارات وبيانات MODIS valid-count

- 48 ملف PNG موزعة على سلسلتين (24 إطاراً لكل GIF) طابقت تسلسل GIFs النهائي. جميع الإطارات 1154×694، وتوقيت GIF 520ms للإطار؛ متوسط فرق البكسل بين PNG وإطار GIF بعد palette quantization منخفض (1.24/255 و1.89/255).
- الإطارات ناتجة مباشرة من `src/build_syria_hotspot_temporal_animation.py` و`src/build_syria_national_grid_temporal_animation.py`؛ تصنيفها `retain_supporting_data` لأنها أصول الإطارات التي تُبنى منها GIFs.
- الأدلة التفصيلية: `catalog/other_unclassified_animation_frame_audit_20261215.csv` (الحجم، SHA-256، frame index، dimensions، GIF SHA-256، فرق البكسل).
- 48 ملف `VALID_COUNT_*.tif` في `data/processed/modis_codab_winter` كانت مصنفة مسبقاً `retain_supporting_data` بدرجة ثقة عالية؛ لم يتغير تصنيفها.

## الرصيد بعد الدفعة الأولى

سيُستكمل ربط بقية المنتجات، وبخاصة تقارير Green Watch، جرد المشاهد والرستر، ومخرجات QA للمستكشف الموحد. لا توجد قرارات حذف أو أرشفة.


## الدفعة الثانية: 65 ملفاً متبقياً

- تمت مراجعة 65 ملفاً بحسب محتواها ووثائقها ومساراتها المصدرية، لا وفق أسماء الملفات فقط. صُنفت ملفات Green Watch (التقرير والأطلس)، المقارنة الموسمية، اتجاهات حلب، ومخرجات الشبكة الوطنية كمخرجات حالية أو بيانات مساندة.
- سجل LAADS لـMOD11A2 (1,296 صفاً) وملفات manifest/cache محفوظة كبيانات مساندة لتتبع المصدر وإعادة المعالجة.
- تدقيق MODIS temporal weights يغطي 336 رستراً شهرياً؛ الحد الأقصى 31 يوماً، وصفر قيم تتجاوز الشهر، وصفر أزواج شهر/بلاطة مفقودة. صُنّف كتحقق حالي.
- فحص raster metadata شمل 1,546 GeoTIFF وفتحها جميعاً بنجاح؛ فحص pixel values هو screening تاريخي قبل تصحيح الأوزان، وليس شهادة دقة جيوفيزيائية.
- كتالوج مشاهد الشتاء يحوي 19,184 سجل STAC (10 مواسم، 2015–16 إلى 2024–25؛ 15,354 Sentinel-2 L2A و3,830 Landsat C2 L2). هذه سجلات مشاهد مرشحة؛ cloud metadata لا يعادل pixel-level QA ولا تمثل تغطية فريدة.
- مخرجات Unified Explorer (HTML/JSON/PNG) صُنفت أدلة تحقق لعمليات المتصفح والتفاعل، وليست منتجات استشعار عن بعد مستقلة.
- تقرير Green Watch يعرض 24 موسماً؛ NDVI مؤشر خضرة وليس غلة، وLST حرارة سطح لا حرارة هواء. خريطة HOT/OSM توضح أن أقرب تجمع مرجع جغرافي فقط وليس دليلاً على ضرر محلي.
- ملف `master_data_inventory.csv` لقطة تاريخية بتاريخ 2026-11-29 لكنه لا يزال مرجعاً لأداة استعادة valid-count؛ لا يُستبدل بالجرد الأحدث ولا يُحذف.

### التصنيف المحدث

تم تحديث 65 سجلاً.

- الأدلة التفصيلية: `catalog/other_unclassified_product_lineage_evidence_20261215.csv`.
- سجل الفرز الشامل: `catalog/product_retention_triage.csv`.


## تصحيح توثيقي: MODIS VALID_COUNT

- تحقق مستقل من 48/48 ملف `VALID_COUNT_*.tif` و48/48 ملف NDVI في `data/processed/modis_codab_winter/`: كل الملفات موجودة، أحجامها وSHA-256 تطابق جرد 2026-11-28.
- manifest الحالي `catalog/modis_ndvi_winter_product_manifest.csv` يضع 96/96 سجلاً في حالة `present_verified`.
- عُثر على نص قديم في `docs/GOVERNORATE_ANALYSIS.md` وافتتاحية `docs/MODIS_NDVI_WINTER_MIGRATION_READINESS.md` ما زال يصف الملفات بأنها مفقودة رغم اكتمال الاستعادة في 2026-12-14؛ تم تصحيح النصوص وتوضيح أن مراحل 16/48 كانت نقاط تقدم تاريخية.
