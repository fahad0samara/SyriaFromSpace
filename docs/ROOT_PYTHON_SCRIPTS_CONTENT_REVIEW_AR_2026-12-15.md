# مراجعة محتوى سكربتات Python غير المتتبعة — 15 ديسمبر 2026

## النتيجة

اكتملت مراجعة ساكنة لمحتوى **92/92 سكربتاً** في جذر المشروع. جميع الملفات الـ92 اجتازت التحليل النحوي AST، وبصمات SHA-256 الحالية تطابق البصمات المسجلة في triage السابق. لم نشغّل أي سكربت، ولم نعدّل السكربتات أو المنتجات الأصلية.

| التصنيف المستند إلى المحتوى | العدد | القرار |
|---|---:|---|
| فحص/QA وقراءة فقط | 52 | الاحتفاظ كأدلة فحص |
| تعديلات لمرة واحدة/صيانة HTML أو JS أو Markdown أو سكربتات | 16 | سجل تاريخي؛ لا يعاد تشغيله |
| بناء منتجات تحليلية/خرائط قابلة لإعادة الإنتاج | 18 | مرشحة للاحتفاظ وإعادة الإنتاج بعد عزل المخرجات |
| مولّد ملف QA مؤقت | 1 | يحتفظ كدليل، ويشغّل على نسخة مؤقتة فقط |
| Sentinel-2: اتصال STAC/HTTP وتحليل | 1 | تشغيل يدوي فقط في sandbox وبمسارات إخراج معزولة |
| تنزيل Copernicus DEM | 2 | لا يعاد تشغيله إلا عند حاجة مثبتة |
| اختبار HTTP محلي مع تعديل index | 1 | نسخة مؤقتة وخادم محلي فقط |
| QA يستخدم subprocess لفحص Node | 1 | مراجعة يدوية ونسخة مؤقتة فقط |
| **المجموع** | **92** | |

## فحوص السلامة

- لا يوجد `eval` أو `exec` أو `compile` ديناميكي في الملفات الـ92 وفق فحص AST.
- لم يُعثر على استدعاءات حذف ملفات/مجلدات أو عمليات نقل/إزالة تدميرية وفق قائمة API المستهدفة في الفحص.
- 3 سكربتات تتصل بخدمات خارجية: بناء تحقق Sentinel-2 عبر Microsoft Planetary Computer، وسكربتا تنزيل Copernicus DEM من S3 العام.
- سكربت رابع يجري HTTP على `127.0.0.1:8765` لاختبار خادم محلي، ويعدّل `web/index.html` قبل الاختبار.
- سكربت واحد يشغّل `node --check` بعد كتابة `web/dashboard_inline_check.js`؛ لم يُشغّل.
- 16 سكربت patch/maintenance تكتب مباشرة في ملفات مشروع، وبعضها يعدّل ملفات HTML/JS أو سكربتات مصدر. لا ينبغي إعادة تشغيلها على النسخة الحية.
- 18 سكربت بناء تكتب نتائج إلى `outputs/` أو `web/` وقد تستبدل ملفات موجودة بالاسم نفسه.

## قائمة سكربتات التعديل لمرة واحدة

- `_patch_fixed_grid.py`
- `_patch_fullpoly.py`
- `_patch_fullpoly_30m.py`
- `add_core_maps.py`
- `add_hotspot_nav.py`
- `add_lst_maps_publication.py`
- `add_lst_spatial_test.py`
- `append_matched_report.py`
- `fix_assert.py`
- `fix_doc.py`
- `integrate_region_figure.py`
- `patch_bilingual_map.py`
- `patch_cropland_dashboard.py`
- `patch_monthly.py`
- `repair_layer_labels.py`
- `update_terrain_doc.py`

## قائمة بناة المنتجات

- `analyze_relative_bias.py`
- `bootstrap_relative_bias.py`
- `build_lst_core_maps.py`
- `build_lst_histogram.py`
- `build_lst_maps.py`
- `build_lst_spatial_publication.py`
- `build_region_strata.py`
- `build_s2_comparison.py`
- `cluster_lst_patterns.py`
- `moran_lst_fields.py`
- `plot_chirps_imerg_spatial.py`
- `plot_terrain_context.py`
- `publish_governorate_comparison.py`
- `publish_moran_lst.py`
- `publish_national_grid_evolution.py`
- `publish_temporal_animation_web.py`
- `summarize_chirps_imerg_months.py`
- `summarize_lst_clusters.py`

## قيود المراجعة

هذه مراجعة ساكنة AST وليست اختباراً تنفيذياً. جرى رصد استدعاءات القراءة والكتابة والشبكة وsubprocess والمسارات النصية؛ لكن المسارات الديناميكية، والكتابة عبر دوال مستوردة أو wrappers، وأثر runtime لا يمكن ضمان حسمها بالكامل دون تشغيل معزول. لذلك لا تعني عبارة «قراءة فقط» ضماناً مطلقاً خارج السلوك الظاهر في الملف. لم نشغّل أي سكربت من المجموعة.

## الأدلة

- `catalog/root_script_content_audit_20261215.csv` — سجل تفصيلي لكل سكربت: imports، استدعاءات القراءة والكتابة، الشبكة، subprocess، المخاطر، والبصمة.
- `catalog/root_script_content_audit_20261215.json` — سجل AST تفصيلي.
- `catalog/root_script_content_audit_summary_20261215.json` — الملخص العددي.
