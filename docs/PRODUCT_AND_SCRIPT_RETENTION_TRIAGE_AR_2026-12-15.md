# سجل فرز المنتجات والسكربتات المحلية — 15 ديسمبر 2026

## نطاق المراجعة

هذه مراجعة تصنيفية مبنية على فهرس المنتجات `catalog/products.csv` وسجل lineage والـhash وسجل أدوار السكربتات. لا تمثل تدقيقاً بصرياً/علمياً لكل ملف، ولا تفويضاً بالحذف أو النقل. لم يُحذف أو يُنقل أو يُعدّل أي منتج أو سكربت.

## المنتجات

- إجمالي المنتجات المفهرسة: **835**.
- مجموعات SHA-256 المكررة على مستوى الجرد: **95** صف منتج ضمن hash له أكثر من نسخة؛ هذا مؤشر مراجعة وليس دليلاً على إمكان حذف نسخة.
- قرارات الفرز المقترحة:
- `review_scientific_value`: **550**
- `retain_supporting_data`: **98**
- `retain_current_validation`: **88**
- `review_animation_sequence`: **50**
- `retain_current_analysis_output`: **37**
- `archive_candidate_keep_original`: **8**
- `retain_publication_output`: **2**
- `review_lineage_before_use`: **2**

المنتجات `deprecated_do_not_use` تبقى محفوظة كدليل تاريخي ولا تدخل التحليل الجاري. ملفات NDVI/WorldCover الحالية ومخرجات Sentinel-2 المصنفة للتحقق ومخرجات أطلس النشر مرشحة للاحتفاظ. منتجات التقارير والأشكال والحركات التي لم تُراجع قيمتها واحدةً واحدة تبقى قيد المراجعة.

## سكربتات الجذر غير المتتبعة

- إجمالي السكربتات: **{len(script_tri)}** (مستخرج من Git untracked ومطابق لسجل أدوار السكربتات).
- قرارات الفرز المقترحة:
- `archive_as_audit_evidence`: **49**
- `retain_as_reproducibility_candidate`: **25**
- `archive_patch_history`: **17**
- `manual_review`: **1**

هذه الملفات لم تُرفع ولم تُحذف. أُجري تصنيف ثانٍ أولي باستخدام أنماط الأسماء: 49 فحصاً/QA، 25 مرشحاً لإعادة الإنتاج، 17 سكربت تعديل لمرة واحدة، وواحد غير محسوم. **43 من هذه التصنيفات منخفضة الثقة لأنها مستنتجة من الاسم وسجل المراجع فقط، وليست مراجعة كود كاملة**؛ لذلك لا تنفذ الأرشفة قبل فحص المحتوى. سكربتات البناء والتحليل تحتاج مراجعة مدخلاتها ومخرجاتها قبل نقلها إلى بنية الإنتاج.

## توزيع المنتجات التي تحتاج مراجعة القيمة العلمية (550)

- الهطول والمناخ: 299
- أخرى/غير مصنفة: 65
- الجغرافيا الإدارية: 48
- الزراعة والبؤر والتحقق: 36
- حرارة سطح الأرض: 29
- مناخ/غطاء نباتي/LST متكامل: 28
- الجفاف والشذوذات: 17
- الغطاء النباتي: 15
- التضاريس: 13

تقع هذه الـ550 في 465 تقريراً، و83 شكلاً، وخريطتين؛ لا يعني هذا أنها جميعاً غير مهمة، بل لم يُحسم ربط كل واحد منها بمصدره والادعاء العلمي الذي يدعمه.

## الملفات المتطابقة تماماً

- عدد مجموعات SHA-256 المتطابقة: **111**، تضم **222** ملفاً.
- الحجم النظري القابل للاسترداد إذا احتفظنا بنسخة واحدة من كل مجموعة: **64.26 MB**؛ هذا ليس توفيراً منفذاً ولا توصية بحذف النسخ.
- التصنيف: `manual_duplicate_review`: 4؛ `review_source_layout_copy`: 15؛ `review_working_copy`: 4؛ `intentional_web_deployment_copy`: 88
- معظم نسخ `outputs/` مع `web/assets/` تبدو نسخ نشر مقصودة ويجب إبقاؤها ما دامت الواجهة تعتمد عليها. نسخ `outputs/work/` ونسخ `full_series` تحتاج مراجعة المستهلكين.
- التفاصيل في `catalog/duplicate_file_triage.csv`.

## ما لا يزال غير محسوم

1. لا يكفي وجود مرجع مجلد لإثبات أن السكربت أنتج ملفاً بعينه؛ 662 منتجاً ما زالت روابطها directory-only.
2. 79 سكربتاً في سجل السكربتات لا تحتوي مراجع مسارات ثابتة؛ يلزم فحص محتواها/استعمالها.
3. التطابق ببصمة SHA-256 يثبت التطابق الثنائي فقط، ولا يثبت أن النسخة زائدة أو غير مستخدمة.
4. لم تتم مراجعة جميع الأشكال والخرائط بصرياً ولم تتم مطابقة كل منتج مع مسودة المخطوطة.
5. يلزم أخذ نسخة احتياطية مستقلة واختبار استعادتها قبل أي تنظيف فعلي.

## الملفات التفصيلية

- `catalog/product_retention_triage.csv`: قرار مقترح لكل منتج من المنتجات الـ835.
- `catalog/root_script_retention_triage.csv`: قرار مقترح لكل سكربت جذر غير متتبع.

## القرار التشغيلي

لا حذف ولا نقل في هذه المرحلة. الخطوة التالية هي مراجعة مجموعات المخرجات حسب الموضوع (CHIRPS/IMERG، NDVI/MODIS، Sentinel-2 الزراعي، LST، الخرائط/الحركات) وربط كل منتج بمصدره ومخرجه المعتمد، ثم بعد النسخ الاحتياطي اعتماد قائمة أرشفة.

## ???? ????? ????? ? ??? ??????? CHIRPS/IMERG? 15 ?????? 2026

- ????? ??????: **3,004 ?????** ??????? **5,388,639,056 bytes**. ????? ???????? `data/` ??? 810 ????? ???? 3.846 GB? ????? ??? ??????? 168 CHIRPS ?168 IMERG.
- ??????? ??????? SHA-256: **119 ?????? / 241 ????**. ????? ?????? ?????? ?????? ????????? ?? ????? ???? ????? ?? ?? ??????: **65,214,234 bytes (~65.21 MB)**. ??? ??? ????? ??? ???? ????? ??????? ?? ????? ????? ?? ?????.
- ???????? ??????? ??? ???????? ?? Git: **103**? ???? 92 ????? Python ?? ?????? ????? QA ?? web ???? backend.txt ????. ????? ??????? ????? ?? ???? 49 QA/???? ?25 ????? ?????? ?17 ????? ???? ?????? ????? ?????? ?????? ?? ????? ?? ?????? ??? ?????? ?????.
- ???? 8 ??????? ??? ?????? ?????? ??????? ????/?????? ????? ?? ??? `catalog/untracked_writer_script_review_20261215.csv`? ??????? `UNREVIEWED_CONTENT`? ?? ?????? ?????? ????? ???.
- ????? ??? ????? ??????? ???????? ??? ?????? ???? ???? ??????? ??????? ?? 111 ??? 119. ?? ???? ??? ???? ????? ???? ?? ????? ????????? ????? ??? ???? ??????.


## Precipitation/climate product lineage refinement — 2026-12-15
- تمت مراجعة 299 منتجاً من مجموعة المطر/المناخ. يوجد 143 منتجاً لها استدعاء كتابة مباشر، و124 لها مراجع كود فقط. فحص أنماط f-string أضاف 24 مخرجاً مرتبطاً بكُتّاب ديناميكيين، كما وُثّق مصدر CHC لمنتجي montage وتصدير المتصفح لملف governorate ranking. بقيت خمسة ملفات فقط بلا مصدر إنشاء حاسم.
- تم تحليل 41 سكربتاً مرتبطاً بالكتابة؛ صياغة Python سليمة في 41/41، وسُجلت 161 إحالة/سطر دليل كتابة مباشر عبر 143 منتجاً. ثلاثة سكربتات تتضمن اتصالات HTTP (اثنان STAC POST وواحد CHC GET)، ولم تُشغّل أي منها خلال هذه المراجعة.
- التفاصيل: `docs/PRECIP_CLIMATE_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`، `catalog/precip_climate_dynamic_writer_evidence_20261215.csv`، و`catalog/precip_climate_script_io_audit_20261215.csv`.


## Reference-only precipitation products — 2026-12-15
The remaining 124 reference-only precipitation/climate products have 239 reference-only citations across 92 named scripts; 42 products still lack a clear script name in the reference field. Many references are audit/test consumers, so this is not yet proof of a production dependency. They remain preserved and pending input-vs-test-vs-documentation classification; no archive/delete action was taken. See `docs/PRECIP_CLIMATE_PRODUCT_LINEAGE_REVIEW_AR_2026-12-15.md`.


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


## تحديث حاسم لنتيجة الفرز — 15 ديسمبر 2026 (يحل محل أعداد اللقطات السابقة)

أُنجزت مراجعة القيمة العلمية لجميع مجموعات المنتجات الـ835. التوزيع الحالي النهائي في `catalog/product_retention_triage.csv` هو:

| القرار | العدد |
|---|---:|
| `retain_supporting_data` | 257 |
| `retain_current_analysis_output` | 221 |
| `retain_current_validation` | 181 |
| `validation_evidence` | 156 |
| `archive_candidate_keep_original` | 10 |
| `review_lineage_before_use` | 7 |
| `retain_publication_output` | 3 |
| **المجموع** | **835** |

لا يوجد أي منتج باقٍ تحت `review_scientific_value`. بقيت سبعة عناصر فقط تحتاج حسم lineage قبل الاستخدام: خمسة من المطر/المناخ، وواحد من الجغرافيا الإدارية، وواحد من الغطاء النباتي. هذه العناصر لا تُستخدم في النشر ولا تُؤرشف قبل تتبع مصدرها.

مجموعة الهطول/المناخ وحدها تضم 299 منتجاً: 294 حُسمت أدوارها، وخمسة `review_lineage_before_use`. التفاصيل في تقارير المراجعة التخصصية وسجلات الأدلة داخل `catalog/`.

## حالة سكربتات الجذر

ما زالت 92 سكربت Python غير متتبعة في الجذر: 49 مرشحاً لأدلة QA، و25 مرشحاً لإعادة الإنتاج، و17 patch تاريخياً، وواحد للمراجعة اليدوية. 43 تصنيفاً منخفض الثقة لأنه مبني على الاسم والمراجع لا على قراءة الكود كاملة. لم تُرفع هذه السكربتات ولم تُحذف أو تُنقل.

لم يُحذف أو يُنقل أي منتج في هذه المراجعة. `archive_candidate_keep_original` توصية فرز فقط، وليست عملية أرشفة منفذة.


## تحديث متابعة lineage — 15 ديسمبر 2026

حُسمت ستة من العناصر السبعة التي كانت `review_lineage_before_use`: أربعة من المطر/المناخ واثنان من الغطاء النباتي/الجغرافيا الإدارية. التوزيع المحدّث للمنتجات الـ835: 258 بيانات مساندة، 221 مخرج تحليل حالي، 182 تحققاً حالياً، 160 دليل QA/تحقق تاريخي، 10 مرشحات أرشفة مع إبقاء الأصل، عنصر lineage واحد معلق، و3 مخرجات نشر. بقيت `_rain_qa_preview.jpg` وحدها دون writer/سجل تصدير حاسم. لم يُحذف أو يُنقل أو يُؤرشف أي ملف.

## مراجعة محتوى السكربتات الجذرية الـ92 — 15 ديسمبر 2026

اكتملت مراجعة AST لكل السكربتات الـ92 غير المتتبعة. جميعها سليمة نحوياً، وبصماتها SHA-256 تطابق سجل الجرد السابق. التصنيف المستند إلى المحتوى: 52 سكربت فحص/قراءة فقط؛ 16 تعديل لمرة واحدة/صيانة؛ 18 منشئ مخرجات تحليلية/خرائط؛ سكربت QA واحد يكتب JavaScript مؤقتاً؛ سكربت Sentinel-2 واحد يتصل بـ Microsoft Planetary Computer ويكتب نتائج؛ سكربتا تنزيل Copernicus DEM؛ سكربت اختبار HTTP محلي يعدّل `web/index.html`؛ وسكربت QA واحد يكتب JS ويشغّل `node --check`.

لم يُعثر على `eval/exec/compile` أو استدعاءات حذف/نقل تدميرية ضمن APIs التي فُحصت. لا يعني ذلك ضمان السلامة التنفيذية؛ التحليل ساكن فقط. لم نشغّل أي سكربت ولم نعدّل أو نحذف أو ننقل أي سكربت من المجموعة. تفاصيل كل استدعاء ومسار في `catalog/root_script_content_audit_20261215.csv`، والشرح في `docs/ROOT_PYTHON_SCRIPTS_CONTENT_REVIEW_AR_2026-12-15.md`.
