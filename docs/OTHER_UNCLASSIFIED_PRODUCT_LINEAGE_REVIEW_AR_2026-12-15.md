# مراجعة مجموعة المنتجات غير المصنفة — 15 ديسمبر 2026

**النطاق:** 174 منتجاً في `other_or_unclassified`. المراجعة ستتم على مجموعات مترابطة حسب المصدر والوظيفة، دون حذف أو نقل.

## الدفعة الأولى: ملفات الإطارات وبيانات MODIS valid-count

- 48 ملف PNG موزعة على سلسلتين (24 إطاراً لكل GIF) طابقت تسلسل GIFs النهائي. جميع الإطارات 1154×694، وتوقيت GIF 520ms للإطار؛ متوسط فرق البكسل بين PNG وإطار GIF بعد palette quantization منخفض (1.24/255 و1.89/255).
- الإطارات ناتجة مباشرة من `src/build_syria_hotspot_temporal_animation.py` و`src/build_syria_national_grid_temporal_animation.py`؛ تصنيفها `retain_supporting_data` لأنها أصول الإطارات التي تُبنى منها GIFs.
- الأدلة التفصيلية: `catalog/other_unclassified_animation_frame_audit_20261215.csv` (الحجم، SHA-256، frame index، dimensions، GIF SHA-256، فرق البكسل).
- 48 ملف `VALID_COUNT_*.tif` في `data/processed/modis_codab_winter` كانت مصنفة مسبقاً `retain_supporting_data` بدرجة ثقة عالية؛ لم يتغير تصنيفها.

## الرصيد بعد الدفعة الأولى

سيُستكمل ربط بقية المنتجات، وبخاصة تقارير Green Watch، جرد المشاهد والرستر، ومخرجات QA للمستكشف الموحد. لا توجد قرارات حذف أو أرشفة.
