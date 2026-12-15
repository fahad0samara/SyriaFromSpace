# مراجعة محتوى سكربتات جذر المشروع — 2026-12-15

## النتيجة

- تمت مراجعة 92 سكربتاً من جذر المشروع عبر قراءة المحتوى، وتحليل AST، واستخراج الاستيرادات وتعريفات الدوال وعمليات القراءة/الكتابة ومسارات الملفات الظاهرة.
- اجتازت جميع السكربتات التحليل النحوي: 92/92.
- هذه مراجعة ساكنة للمحتوى وليست إثباتاً بأن كل سكربت يعمل بنجاح أو أن مخرجاته العلمية صحيحة.
- لم يُشغّل أي من سكربتات الجذر خلال هذه المرحلة، ولم تُحذف أو تُنقل أو تُعدّل السكربتات الأصلية.

## التصنيف الأولي المبني على المحتوى

| الفئة | العدد | التعامل المقترح |
|---|---:|---|
| فحص واستكشاف | 36 | الاحتفاظ مؤقتاً كأدلة تدقيق؛ دمج الفحوص المفيدة فقط في QA موحد |
| اختبار وضمان جودة | 15 | مراجعة التغطية والتكرار ثم نقل الاختبارات المهمة إلى QA الرسمي |
| تعديل وصيانة لمرة واحدة | 18 | أرشفة بعد التحقق من أثر التعديل وعدم الحاجة لإعادة تشغيله |
| تحليل وإنتاج مخرجات | 21 | مرشح لإعادة الإنتاج بعد ربط المدخلات والمخرجات والنتائج |
| تنزيل بيانات | 2 | إبقاء مع manifest وchecksum وفحص استكمال التنزيل |

## سكربتات التعديل لمرة واحدة
هذه المجموعة تتضمن تعديلات مباشرة على صفحات HTML أو ملفات Markdown أو سكربتات ضمن `src` أو سجلات الجرد. لا ينبغي إعادة تشغيلها آلياً دون فحص الفرق المتوقع:

- `_fix_register_paths.py`
- `_patch_fixed_grid.py`
- `_patch_fullpoly.py`
- `_patch_fullpoly_30m.py`
- `_refresh_one_inventory_hash.py`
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

## مرشحو إعادة إنتاج التحليلات

- `_build_syria_top10_sentinel2_seasonal_corrected.py`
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
- `summarize_hotspot_temporal.py`
- `summarize_lst_clusters.py`
- `summarize_regions.py`

## أدوات الجودة

- `final_qa_locality.py`
- `qa_bilingual_map.py`
- `qa_cropland_dashboard.py`
- `qa_footprint_coords.py`
- `qa_governorate_comparison.py`
- `qa_governorate_temporal.py`
- `qa_hotgeom.py`
- `qa_hotosm.py`
- `qa_hotosm_final.py`
- `qa_hotspot_temporal.py`
- `qa_locality.py`
- `qa_locality_release.py`
- `qa_national_grid.py`
- `test_grid_clip.py`
- `test_modis_sampling.py`

## أدوات الفحص والاستكشاف

- `_inspect_full_polygon.py`
- `_inspect_gpkg.py`
- `_inspect_ndvi_method.py`
- `_inspect_register.py`
- `_peek_change_map.py`
- `_peek_timeslider.py`
- `_preflight_inspect.py`
- `_top_clusters.py`
- `inspect3.py`
- `inspect_admin.py`
- `inspect_animation_inputs.py`
- `inspect_boot.py`
- `inspect_cell_associations.py`
- `inspect_dashboard_js.py`
- `inspect_dashboard_lines.py`
- `inspect_footprint.py`
- `inspect_hdx_places.py`
- `inspect_hotosm.py`
- `inspect_hotosm_points.py`
- `inspect_html.py`
- `inspect_layers.py`
- `inspect_lst_fields.py`
- `inspect_lst_patterns.py`
- `inspect_lst_stats.py`
- `inspect_map.py`
- `inspect_national_grid.py`
- `inspect_panel.py`
- `inspect_s2.py`
- `inspect_script.py`
- `inspect_temporal.py`
- `inspect_temporal2.py`
- `inspect_temporal_inputs.py`
- `inspect_temporal_inputs2.py`
- `inspect_temporal_inventory.py`
- `inspect_temporal_schema.py`
- `inspect_tiles.py`

## أدوات تنزيل البيانات

- `download_dem_tiles.py`
- `download_more_dem.py`

## نتائج الفحص التقني

- 40 سكربتاً تتضمن عمليات كتابة/تصدير بحسب تحليل AST؛ وهذا يشمل المخرجات الاعتيادية مثل CSV وPNG، وليس بالضرورة تعديلاً لملفات المصدر.
- 7 سكربتات ظهر فيها استدعاء شبكي محتمل بحسب أسماء الدوال؛ قد تتضمن هذه الإشارة استخداماً غير شبكي لدالة عامة مثل `get`، لذا يلزم التحقق من السياق قبل الاستنتاج.
- تم تسجيل SHA-256 والحجم وعدد الأسطر لكل سكربت في `outputs/work/root_script_content_audit_20261215/root_script_content_review.csv`، مع تفاصيل AST المختصرة في مجلد التدقيق نفسه.

## قرارات لم تُتخذ بعد

1. لا حذف لأي سكربت، حتى أدوات الفحص القصيرة.
2. لا رفع للسكربتات الـ92 إلى GitHub أو Hugging Face في هذه المرحلة.
3. لا نقل إلى `src` قبل ربط كل سكربت بتحليل محدد ومدخلاته ومخرجاته ونتائج قابلة لإعادة الإنتاج.
4. الأولوية التالية هي مراجعة عائلة تحليلات MODIS LST/CHIRPS/NDVI وسكربتات المقارنة Sentinel-2، ثم ربط كل واحد بمنتجاته المسجلة في الجرد.
5. تُراجع سكربتات التنزيل Copernicus DEM على حدة للتأكد من استكمال التنزيل والتحقق من checksum قبل اعتمادها.

## ملفات هذه المراجعة

- سجل تفصيلي: `catalog/root_script_content_review_20261215.csv`
- ملخص المراجعة: `docs/ROOT_SCRIPT_CONTENT_REVIEW_AR_2026-12-15.md`
- مخرجات AST المؤقتة: `outputs/work/root_script_content_audit_20261215/`


## المرحلة الثانية — تتبّع قابلية إعادة الإنتاج

اكتملت مراجعة تشغيلية معزولة للمرشحين التحليليين الـ21، واستُعيدت حزمة MODIS LST المفقودة من Hugging Face مع التحقق من البصمات. راجع `docs/ROOT_SCRIPT_REPRODUCIBILITY_AUDIT_AR_2026-12-15.md` والجدول `catalog/root_script_reproducibility_review_20261215.csv`. لا تزال مراجعة سكربتات patch وQA والاستكشاف مفتوحة.


## المرحلة الثالثة — مراجعة patch scripts

تمت مراجعة أهداف سكربتات التعديل الـ18 والتحقق من علامات التغيير الحالية. راجع `docs/ROOT_PATCH_SCRIPT_REVIEW_AR_2026-12-15.md` والسجل `catalog/root_patch_script_target_review_20261215.csv`.


## المرحلة الرابعة — QA scripts

شُغّلت سكربتات QA/الاختبار الـ15 كلها قراءة فقط أو في بيئات معزولة؛ راجع `docs/ROOT_QA_SCRIPT_REVIEW_AR_2026-12-15.md` والسجل `catalog/root_qa_script_execution_review_20261215.csv`.


## المرحلة الخامسة — سكربتات التحليل والبناء

تمت مراجعة السكربتات الـ23 المتبقية وفحص 42 مخرجاً متوقعاً؛ شُغّلت سكربتات القراءة فقط في بيئة معزولة. راجع `docs/ROOT_ANALYSIS_SCRIPT_REVIEW_AR_2026-12-15.md` وسجلي `catalog/root_analysis_script_review_20261215.csv` و`catalog/root_analysis_script_output_verification_20261215.csv`.


## المرحلة السادسة — سكربتات الاستكشاف

تم فحص وتشغيل 36 سكربتاً: 34 نجحت أولياً، و`inspect_panel.py` نجح بعد عزل مساره، وسكربت واحد بقي محجوباً بملف إدخال غير موجود. راجع `docs/ROOT_INSPECTION_SCRIPT_REVIEW_AR_2026-12-15.md` والسجل `catalog/root_inspection_script_review_20261215.csv`.
