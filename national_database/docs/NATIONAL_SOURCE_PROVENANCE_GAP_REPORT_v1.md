# تقرير فجوات المصدرية والأصول — قاعدة البيانات البيئية والجغرافية الوطنية لسوريا
**الإصدار:** 1.0  
**تاريخ الفحص:** 2026-12-11  
**النطاق:** سجل الأصول المحلي المسجل في `syria_national_dev` ومخزون الملفات `source_asset_inventory_v1.json`.

## 1. الخلاصة التنفيذية

يحتوي سجل المخزون على **35 ملفاً**: 27 ملفاً مصنفاً أصلياً، و5 ملفات وسيطة مشتقة، و3 ملفات بيانات وصفية. جميع الملفات الـ35 لها بصمة SHA-256 محلية. هذه البصمات تثبت سلامة النسخ المحلية عند الفحص، لكنها **ليست** بصمات ناشر رسمية ولا تثبت أن الملف مطابق تماماً لإصدار المنتج المنشور.

المخزون غير متوازن: توجد 24 سنة من ملفات TerraClimate بصيغة NetCDF، بينما تعتمد عدة مجموعات أخرى على جداول استخراج CSV بدلاً من الأصول النقطية/الشبكية الأصلية. كما أن ملفي MOD16 الأصليين يمثلان بلاطتين لمركب زمني واحد في 2018، ولا يثبتان اكتمال الأرشيف الزمني أو المكاني. ملفات WaPOR الأصلية العشرية/العشرية اليومية (dekadal) وراستر WorldCover الأصلي غير موجودة في هذا المخزون.

**الحكم العام:** القاعدة صالحة حالياً كنموذج وطني تجريبي متعدد المنتجات، مع سجل رصد ومؤشرات وخرائط واستعلامات. لكنها ليست بعد أرشيفاً وطنياً مكتملاً للأصول، ولا ينبغي وصفها بأنها مستودع بيانات خام مكتمل أو بنية تشغيل حكومية إنتاجية.

## 2. جرد الأصول حسب مجموعة البيانات

| مجموعة البيانات | الملفات المسجلة | ما هو موجود فعلياً | الفجوة الأساسية | التقييم |
|---|---:|---|---|---|
| TerraClimate v1.1 | 24 | 24 ملف NetCDF سنوي، 2001–2024، PET بحسب أسماء الملفات | توثيق صفحة الإصدار/الترخيص وبصمة الناشر؛ مراجعة اتساق تسمية PET مع رمز المجموعة ET0 | تغطية ملفات محلية جيدة، توثيق ناقص |
| MOD16A2GF C061 | 3 | بلاطا HDF أصليان `h20v05` و`h21v05` للمركب A2018001، وملف CSV شهري وسيط | أرشيف HDF الكامل للفترة المطلوبة والتحقق من البلاطات/الفجوات المكانية والزمنية | غير مكتمل |
| CHIRPS v3 | 2 | CSV شهري مستخرج لـ108 خلايا، وملف JSON وصفي | أصول CHIRPS الأصلية/القصاصات الشبكية، ومرجع الإصدار والترخيص وبيانات التنزيل | وسيط فقط |
| ESA CCI Soil Moisture v09.2 | 2 | لوحة شهرية ACTIVE/PASSIVE/COMBINED وسجل استخراج | ملفات المنتج الأصلية ومعلومات إصدار الناشر/الترخيص وسجل المعالجة الكامل | وسيط فقط |
| WaPOR v3 L2 | 1 | CSV شهري لمكونات AETI المستخرجة من البيانات العشرية | ملفات WaPOR الأصلية العشرية (dekadal) وسجل تنزيلها وبياناتها الوصفية | وسيط فقط |
| ESA WorldCover 2021 | 2 | CSV لنسب المساحات حسب الفئة وملف JSON وصفي | ملف الراستر الأصلي وإصدار/ترخيص/صفحة المنتج الرسمية | وسيط فقط |
| OCHA COD-AB Syria | 1 | حزمة ZIP مصنفة أصلاً | توثيق الإصدار وتاريخ الوصول والترخيص، والتحقق المستقل من مرجعية الحدود وصلاحيتها | أصل محلي واحد؛ اعتماد الحدود غير محسوم |

### ملاحظات تفسيرية
- كلمة «أصلي» في هذا التقرير تعني أن الملف المحلي مصنف كأصل في المخزون (مثل NetCDF/HDF/ZIP)، ولا تعني أنه الملف الكامل الذي نشره المزود أو أنه يغطي كل سوريا والفترة الزمنية.
- ملفات CSV الشهرية/المكانية تمثل مخرجات معالجة أو استخراج وليست بديلاً عن الأصول الشبكية الأصلية.
- ملفا MOD16 هما البلاطان `h20v05` و`h21v05` لنفس تاريخ المركب `A2018001`. لا يجوز الاستنتاج منهما أن سلسلة 2018–2024 كاملة.
- TerraClimate: أسماء الملفات المحلية تشير إلى متغير PET، بينما رمز المجموعة المسجل هو `TERRACLIMATE_V1_1_ET0`. يجب حسم تعريف المتغير ومطابقته للمصدر قبل اعتماد تسمية ET0 في الكتالوج أو التقارير.
- WorldCover fractions لا ينبغي إعادة تطبيعها قسراً إلى مجموع 1؛ يحتفظ النظام بالقيم المستخرجة كما هي.

## 3. فجوات البيانات الوصفية والحوكمة

يجب استكمال الحقول التالية لكل إصدار، بالرجوع إلى صفحة المزود الرسمية لا إلى التخمين:
1. رابط صفحة المنتج/التنزيل الرسمية.
2. رابط الوثائق الفنية أو دليل المنتج.
3. نص الترخيص أو رمز الترخيص وشروط إعادة الاستخدام.
4. تاريخ إصدار النسخة ورقم/معرّف الإصدار الدقيق.
5. تاريخ الوصول والتنزيل الفعلي.
6. الاستشهاد الببليوغرافي الكامل.
7. بصمة الناشر الرسمية إن توفرت، منفصلة عن SHA-256 المحلي.
8. نظام الإحداثيات، الدقة، النطاق المكاني، الوحدات، NoData، عوامل التحجيم، وإصدار خوارزمية المعالجة حيث تنطبق.

لا ينبغي ملء الحقول بقيم عامة مثل «مفتوح» أو «مجاني» من دون نص ترخيص موثق. كما لا ينبغي اعتبار رابط الصفحة الرئيسية للمؤسسة بديلاً عن صفحة المنتج أو الوثائق.

## 4. أولويات الاستكمال

### أولوية حرجة — قبل توسيع الاستخدام المؤسسي
- استعادة/تنزيل أصول CHIRPS وESA CCI الأصلية أو تسجيل مصدرها ومسارها وإصدارها بصورة قابلة للتحقق.
- استكمال ملفات WaPOR الأصلية العشرية وربط كل ملف بفترة ومكوّن ونسخة المنتج.
- استعادة راستر ESA WorldCover 2021 الأصلي مع بياناته الوصفية.
- استكمال أرشيف MOD16A2GF Collection 6.1 للفترة والمكان المستخدمين، أو تقييد نطاق المنتج صراحةً بالملفات المتاحة.
- التحقق من حزمة OCHA وحدودها: المصدر، الإصدار، تاريخ النفاذ، مستويات الإدارة، CRS، وإجراء مراجعة مستقلة قبل وصفها بالحدود الرسمية المعتمدة.

### أولوية عالية — قبل إصدار كتالوج عام
- استكمال التراخيص والاقتباسات وروابط الوثائق وتواريخ الإصدارات/الوصول لكل Dataset Version.
- توحيد أسماء المتغيرات والوحدات؛ وبشكل خاص مراجعة PET مقابل ET0 في TerraClimate.
- حفظ manifest لكل عملية تنزيل ومعالجة يربط المدخلات والمخرجات ببصمات الملفات وإصدارات البرامج والمعاملات.
- إضافة بصمة للنسخة المنشورة من المزود عند توفرها، وعدم الخلط بينها وبين بصمة الملف المحلي.

### أولوية تشغيلية — عند كل تحديث
- استخدام `register_processing_run.py` لتسجيل عمليات المعالجة الجديدة فقط بعد اختبارها على مهمة فعلية.
- عدم إنشاء سجلات تاريخية مصطنعة للعمليات التي لا تتوفر لها سجلات أو أدلة.
- حفظ سجل QA مستقل يتضمن التغطية المكانية والزمنية، عدد القيم الصالحة والمفقودة، الوحدات، وسبب الفشل أو الاستبعاد.

## 5. ضوابط تمنع الادعاءات غير المدعومة

- لا توصف البيانات بأنها «خام» إذا كانت CSV مشتقة من استخراج شبكي.
- لا توصف التغطية بأنها كاملة لمجرد وجود ملفات في سجل الأصول.
- لا تعتبر بصمة SHA-256 المحلية إثباتاً لصحة المصدر أو لسلامة التنزيل من المزود.
- لا تعتبر الحدود الإدارية مرجعية/رسمية لمجرد وجود ملف ZIP؛ يلزم تحقق المصدر والإصدار والاعتماد.
- لا تُحوّل القيم المفقودة إلى صفر، ولا تُطبّع نسب الفئات أو الأوزان مكانياً دون مبرر علمي موثق.
- لا تسجل عملية ترحيل قاعدة البيانات على أنها عملية تنزيل أو معالجة للمنتج الأصلي.

## 6. تعريف الجاهزية المقترح

| المستوى | التعريف | ما يسمح به |
|---|---|---|
| R0 — غير موثق | لا يوجد أصل أو سجل مصدر كافٍ | لا يستخدم للنشر أو الاستدلال |
| R1 — وسيط قابل للتتبع | ملف استخراج/معالجة مع بصمة محلية ووصف | تحليل تجريبي مع الإفصاح عن القيود |
| R2 — أصل محلي موثق جزئياً | ملف مصدر محلي، مع فجوات في الترخيص/الإصدار/التغطية | تحليل مضبوط النطاق، لا ادعاء اكتمال |
| R3 — موثق وقابل لإعادة الإنتاج | أصل/إصدار/ترخيص/تواريخ/وثائق/manifest وسلسلة معالجة كاملة | نشر ومشاركة مؤسسية وفق الترخيص |
| R4 — معتمد تشغيلياً | R3 مع تحقق QA مستقل واعتماد الحدود/المعايير المؤسسية | تشغيل رسمي بعد الموافقات المطلوبة |

**التصنيف الأولي من المخزون المحلي فقط:** TerraClimate = R2؛ MOD16 = R2 جزئي/غير مكتمل تغطياً؛ OCHA = R2 مشروط بمراجعة الحدود؛ CHIRPS وESA CCI وWaPOR وWorldCover = R1. هذه تصنيفات جاهزية المصدرية وليست حكماً على الجودة العلمية للمنتجات نفسها.

## 7. الملفات المرجعية
- `source_asset_inventory_v1.json` — جرد 35 ملفاً وبصماتها المحلية.
- `register_source_assets_v1.sql` — تسجيل الأصول في قاعدة البيانات.
- `register_processing_run.py` — أداة مستقبلية لتسجيل عمليات المعالجة الجديدة.
- واجهات API: `/api/provenance`, `/api/governance`, `/api/lineage`.

## 8. النتيجة

المشكلة الأساسية لم تعد في غياب قاعدة بيانات مركزية؛ فقد أصبح لدينا مخطط PostGIS، وسجل مؤشرات ورصد، وواجهة خرائط واستعلامات، وسجل أولي للأصول والعمليات. الفجوة الأهم الآن هي **اكتمال الأصول الأصلية وتوثيقها وربطها بسلسلة معالجة قابلة لإعادة الإنتاج**. ينبغي أن تكون هذه هي المرحلة التالية قبل إضافة مؤشرات كثيرة أو توسيع ادعاءات التغطية الوطنية.

## 9. مراجعة مراجع المزود الرسمية — استكمال مكتبي (2026-12-11)

هذه المراجعة تثبت وجود صفحات منتج/وثائق وشروط منشورة؛ لكنها لا تعني أن بيانات هذه الحقول قد سُجلت بعد في جداول الكتالوج أو أن ملفات الأصول الأصلية قد تم تنزيلها إلى الجهاز.

| المنتج | مرجع الوصول/التوثيق الرسمي | ما أمكن إثباته | ما يبقى مطلوباً |
|---|---|---|---|
| CHIRPS v3 | https://www.chc.ucsb.edu/data/chirps3 | المنتج النهائي/الأولي، الدقة 0.05°، الصيغ والخطوات الزمنية، المستودع، DOI 10.15780/G2JQ0P، واستشهاد علمي 2026؛ صفحة المزود تصف ترخيص CC BY 4.0/إتاحة الملكية العامة | تثبيت هل الملف المحلي مشتق من Final أم Preliminary، وتسجيل تاريخ التنزيل والـ DOI والاستشهاد والترخيص في نسخة الكتالوج |
| ESA CCI Soil Moisture v09.2 | https://climate.esa.int/en/projects/soil-moisture/data/ وhttps://climate.esa.int/en/projects/soil-moisture/soil-moisture-key-documents/ | الإصدار v09.2 يصل إلى 2024-12-31؛ يوجد PUG وPVIR؛ شروط الاستخدام المنشورة تشترط التسجيل في مسار المشروع، استخداماً علمياً، وتحظر إعادة توزيع البيانات الأصلية؛ هناك استشهادات إلزامية، منها مرجع إضافي عند استخدام COMBINED | التحقق من قناة التنزيل الفعلية وشروطها وقت الوصول، وتسجيل القيود القانونية صراحةً؛ لا ترفع الملفات الأصلية إلى مستودع عام ولا تعِد توزيعها |
| FAO WaPOR v3 L2 | https://www.fao.org/in-action/remote-sensing-for-water-productivity/wapor-data-access/en | قنوات رسمية تشمل البوابة وAPI وWaPOR-dl؛ صفحة FAO تقول إن API v3 لا يحتاج رمزاً/اعتماداً؛ مجموعات L2-AETI-D وL2-E-D وL2-I-D وL2-T-D موضحة، والبيانات dekadal | تنزيل ملفات/COG الأصلية المناسبة لسوريا، تسجيل استعلامات API ومعرّفات الطبقات والتواريخ، والتحقق من شروط إعادة الاستخدام في بيانات/كتالوج FAO قبل نشرها |
| ESA WorldCover 2021 | https://esa-worldcover.org/en/data-access | المنتج 2021 هو v200؛ الملفات COG على شبكة 1°؛ الإتاحة المجانية وCC BY 4.0؛ الاستشهاد المنشور يتضمن DOI 10.5281/zenodo.7254221 | تنزيل بلاطات سوريا الأصلية مع manifest، وتسجيل الإسناد المطلوب والترخيص وDOI في الكتالوج |
| MOD16A2GF C061 | https://catalog.data.gov/dataset/modis-terra-net-evapotranspiration-gap-filled-8-day-l4-global-500m-sin-grid-v061 | المنتج 8-day gap-filled بدقة 500m؛ يحتوي ET وPET وLE وPLE وQC؛ DOI 10.5067/MODIS/MOD16A2GF.061؛ صفحة Data.gov تربطه بترخيص أعمال الحكومة الأمريكية | استكمال جميع granules والبلاطات والفترات اللازمة؛ تسجيل طلبات LP DAAC/أرقام granule وتاريخ التنزيل والـ DOI ودليل المستخدم |
| TerraClimate v1.1 | https://www.climatologylab.org/terraclimate.html | صفحة المختبر تصف المتغير المشتق بأنه reference evapotranspiration (ASCE Penman–Monteith corrected for CO2)؛ وv1.1 يستخدم ERA5 anomalies مع climatology من CHELSA 2.1؛ كما تشير الصفحة إلى قيود التحقق في المناطق قليلة المحطات | ربط الملفات السنوية الـ24 بإصدار v1.1 الفعلي وmanifest التنزيل؛ تثبيت ما إذا كان متغير NetCDF هو PET، وتوثيق تعريفه كوصف reference ET وعدم الاكتفاء برمز ET0 |
| OCHA COD-AB Syria | https://ocha-dap.github.io/cod-site/tools/docs/6-packaging/metadata/ | معيار COD-AB يحدد حقول metadata والإصدار ومستويات الإدارة؛ معيار COD-AB يذكر CC BY-IGO | استخراج نسخة الإصدار/جدول metadata من ZIP نفسه، وفحص تاريخ المصدر ومستويات الإدارة وP-codes؛ الترخيص العام للمعيار لا يغني عن التحقق من سجل الإصدار المحلي |

### 9.1 توضيح مهم بشأن TerraClimate PET وET0
المراجعة الأولية لاحظت اختلافاً بين اسم الملف الذي يتضمن `pet` ورمز المجموعة `TERRACLIMATE_V1_1_ET0`. صفحة Climatology Lab الرسمية تصف TerraClimate reference evapotranspiration على أنه متغير مشتق بطريقة ASCE Penman–Monteith مع تصحيح CO2. لذلك لا يوجد ما يبرر اعتبار الاسم تناقضاً علمياً تلقائياً؛ المطلوب هو توثيق تعريف المتغير وإصداره ووحداته من ملف NetCDF ودليل v1.1، وتوحيد تسمية الكتالوج على هذا الأساس.

### 9.2 أثر شروط ESA CCI على تصميم المنصة
يجب الفصل بين: (أ) حفظ بيانات المصدر في بيئة وصول مصرح بها، (ب) حفظ المؤشرات والمخرجات المشتقة المسموح بمشاركتها، و(ج) مشاركة البيانات الوصفية والاستشهادات. شروط ESA CCI المنشورة تحظر إعادة توزيع الملفات الأصلية؛ لذلك لا يجوز تصميم تنزيل عام أو تصدير جماعي لأصول CCI دون تحقق قانوني محدد. يجب تسجيل قيد إعادة التوزيع على مستوى نسخة المنتج/الأصل، لا كملاحظة عامة مخفية.

### 9.3 مراجع الويب
- CHIRPS v3: https://www.chc.ucsb.edu/data/chirps3
- ESA CCI data: https://climate.esa.int/en/projects/soil-moisture/data/
- ESA CCI key documents: https://climate.esa.int/en/projects/soil-moisture/soil-moisture-key-documents/
- ESA CCI terms: https://climate.esa.int/en/projects/soil-moisture/data/terms-and-conditions/
- FAO WaPOR access: https://www.fao.org/in-action/remote-sensing-for-water-productivity/wapor-data-access/en
- ESA WorldCover data access: https://esa-worldcover.org/en/data-access
- MOD16A2GF C061 Data.gov record: https://catalog.data.gov/dataset/modis-terra-net-evapotranspiration-gap-filled-8-day-l4-global-500m-sin-grid-v061
- TerraClimate official lab page: https://www.climatologylab.org/terraclimate.html
- OCHA COD-AB metadata standard: https://ocha-dap.github.io/cod-site/tools/docs/6-packaging/metadata/

## 10. تحديث كتالوج قاعدة البيانات والتحقق من API (2026-12-11)

بعد مراجعة مخطط قاعدة البيانات الفعلي، تبيّن أن الربط الصحيح هو `dataset.dataset_id → dataset_version.dataset_id → source_asset.version_id`. تم تحديث سجلات الكتالوج مباشرةً ضمن معاملة SQL واحدة، من دون تعديل ملفات الرصد أو الأصول نفسها.

### 10.1 ما تم تسجيله
- إضافة صفحات المنتجات الرسمية إلى `platform.dataset.landing_page_url` لست مجموعات: CHIRPS v3 وESA CCI وWorldCover وWaPOR وMOD16 وTerraClimate.
- إضافة روابط الوثائق إلى `platform.dataset_version.documentation_url` للإصدارات السبعة، بما فيها معيار metadata الخاص بـ OCHA COD-AB.
- تسجيل `CC-BY-4.0` لـ CHIRPS v3 وWorldCover 2021، استناداً إلى صفحات المنتج الرسمية.
- تسجيل `ESA_CCI_TERMS_APPLY` كعلامة داخلية تستدعي تطبيق شروط ESA CCI، وليس كاسم ترخيص Creative Commons.
- تحديث استشهاد CHIRPS v3 ليشمل مستودع بيانات 2025 DOI 10.15780/G2JQ0P، ومقال Funk et al. (2026), Scientific Data 13, 718, DOI 10.1038/s41597-026-07096-4. هذا يصحح الاستشهاد القديم بـ Funk et al. (2015) الذي لا يمثل الاستشهاد الكامل لإصدار v3.
- لم تُملأ تواريخ الإصدار أو الوصول عند غياب دليل موثوق على تاريخ تنزيل الملفات. ولم تُخترع تراخيص لـ WaPOR أو MOD16 أو TerraClimate أو OCHA.

### 10.2 التحقق التشغيلي
- تحديثات SQL: اكتملت جميعها داخل معاملة واحدة مع `ON_ERROR_STOP=1`.
- `GET /api/governance`: أعاد 7 سجلات.
- `GET /api/provenance`: أعاد 7 سجلات.
- صفحات المنتجات أصبحت ظاهرة في استجابة governance بعد التحديث.
- لم تتم إعادة تشغيل API لأن المسارات تقرأ البيانات مباشرةً من قاعدة البيانات.
- لم تُنزّل أصول مصدر جديدة في هذه المرحلة.

### 10.3 حدود ما تم
- وجود رابط رسمي في الكتالوج لا يعني أن الأصول الأصلية قد تم تنزيلها.
- حقول `release_date` و`access_date` ما زالت فارغة حيث لم يتوفر تاريخ موثق.
- استشهادات ESA CCI وWorldCover وWaPOR وMOD16 وOCHA تحتاج استكمالاً ببليوغرافياً/إصدارياً محدداً قبل نشر كتالوج عام.
- رابط OCHA للصفحة الخاصة بالمورد لم يُثبت بعد؛ أضيف رابط معيار metadata فقط.


## 11. استعادة أول أصل شبكي WaPOR v3 — تجربة ناجحة (2026-12-11)

### 11.1 اكتشاف الكتالوج الرسمي
باستخدام واجهة FAO WaPOR v3 API الرسمية `/gismgr/api/v2/catalog/workspaces/WAPOR-3/mapsets`، تم جرد مجموعات Level 2 dekadal للفترة 2018–2024. أعادت كل مجموعة 252 مشهداً، أي 36 dekad × 7 سنوات:
- `L2-AETI-D`: Actual EvapoTranspiration and Interception.
- `L2-E-D`: Evaporation.
- `L2-I-D`: Interception.
- `L2-T-D`: Transpiration.

المجموع الأولي 1,008 سجلات مشهد لهذه المجموعات الأربع. هذه أعداد فهارس API وليست أعداد ملفات تم تنزيلها محلياً. الأصول المنشورة COG عالمية كبيرة (تقريباً 0.3–2.1 GB للمشهد في الأمثلة التي فُحصت)، لذلك لا ننزّل الراستر العالمي كاملاً؛ نقرأ نافذة سوريا من COG عبر HTTP range requests.

### 11.2 تجربة القص المكاني
نجح فتح أول مشهد AETI للفترة 2018-01-01 إلى 2018-01-10 من رابط التخزين الرسمي، وقراءة نافذة سوريا المحددة بالمستطيل WGS84 `[35.5, 32.0, 42.5, 37.5]` دون تنزيل كامل الراستر العالمي.

- كود المشهد: `WAPOR-3.L2-AETI-D.2018-01-D1`.
- CRS المصدر: EPSG:4326؛ شبكة المصدر 368,640 × 122,880؛ الدقة الزاوية 0.0009765625°.
- أبعاد القص المحلي: 7,168 × 5,632.
- حجم القص: 4,371,695 bytes.
- SHA-256 المحلي: `d4f319247eb72dd61fce21647d2697e4a2db576cab263654a03e99a9ff4db1f2`.
- عدد الخلايا غير NoData: 35,149,454.
- القيم المخزنة الخام: 0–35؛ عامل التحجيم الرسمي 0.1؛ الوحدة mm/day. لم تُحوّل القيم داخل ملف المصدر المقصوص، ويجب تطبيق عامل التحجيم عند التحليل.
- NoData المصدر: -9999.

**مهم:** الملف الناتج قصّ مكاني مشتق من COG عالمي، وليس نسخة كاملة من أصل المزود. لذلك سُجل في القاعدة بدور `intermediate`، مع حفظ رابط الأصل العالمي في metadata وprocessing lineage. لم ندّعِ وجود بصمة SHA-256 رسمية للراستر العالمي.

### 11.3 التسجيل في قاعدة البيانات
- أُنشئت عملية معالجة ناجحة `run_id=5` باسم `WAPOR_V3_SYRIA_SOURCE_PILOT_201801D1_V1`.
- سُجلت 3 عناصر I/O: COG المصدر البعيد، سكربت الاستخراج، وملف القص الناتج.
- أُضيف أصل محلي واحد إلى `platform.source_asset` مرتبط بإصدار WaPOR v3 L2.
- واجهة `/api/provenance` ما زالت تعيد 7 مجموعات بيانات؛ و`/api/lineage` أصبحت تعيد 7 عناصر I/O (مقابل 4 قبل هذه العملية).

### 11.4 الملفات المحلية
- `reports/wapor_v3_syria_source_pilot.py` — سكربت التجربة القابل لإعادة التشغيل.
- `reports/wapor_v3_source_pilot/WAPOR-3_L2-AETI-D_2018-01-D1_syria_bbox.tif` — قص GeoTIFF.
- `reports/wapor_v3_source_pilot/WAPOR-3_L2-AETI-D_2018-01-D1_syria_bbox.json` — manifest يحفظ المصدر والوقت والنطاق وعامل التحجيم والبصمة.

### 11.5 قرار المرحلة التالية
التجربة أثبتت إمكان الوصول إلى COG العالمي وقصّ سوريا دون تنزيل الملفات الضخمة كاملة. قبل تشغيل 1,008 عملية قص، يجب اعتماد استراتيجية التخزين: قصّ حدود سوريا الفعلية بدلاً من المستطيل الكامل، أو قصّ نطاق الخلايا المرجعية الـ294 فقط إذا كان الهدف هو إعادة إنتاج لوحة الرصد الحالية. لا تُشغّل المعالجة الكاملة قبل تقدير حجم التخزين ووقت النقل ومراجعة حدود سوريا المكانية.

## 12. قصّ WaPOR وفق حدود سوريا الفعلية وتقدير التخزين (2026-12-11)

### 12.1 مصدر الحدود وطريقة القص
تم استبدال القص بالمستطيل المحيط بقصّ متعدد الأضلاع وفق ملف Admin0:
`admin_boundaries/extracted/syr_admin0.geojson`.
- الخاصية: `adm0_pcode=SYR`، الاسم: Syrian Arab Republic، والهندسة MultiPolygon.
- CRS المعلن: OGC:CRS84 (إحداثيات جغرافية متوافقة مع EPSG:4326).
- المساحة المسجلة في خصائص ملف الحدود: 187,423.13 km²؛ هذه قيمة metadata للمصدر وليست قياساً جيوديسياً مستقلاً.
- SHA-256 لملف الحدود: `6ca86a38e2cd2574cdb3c3ebcae4b73f0bac18670e93d6cab2fd6cc57a6ef924`.
- امتداد الهندسة: W 35.613574605، S 32.311136، E 42.376309، N 37.320568906.

قرأ السكربت نافذة bounding window من COG العالمي باستخدام HTTP range requests، ثم طبق قناع polygon دقيقاً. بقيت قيم الراستر الخام دون تحجيم داخل الملف؛ عامل التحجيم 0.1 ووحدة القياس mm/day محفوظان في GeoTIFF tags وmanifest.

### 12.2 نتائج القص الوطني
- الفترة: 2018-01-01 إلى 2018-01-10.
- الأبعاد: 6,925 × 5,130.
- حجم الملف: 2,889,769 bytes (نحو 2.89 MB).
- الخلايا الصالحة داخل المضلع: 19,413,328.
- SHA-256: `d1bf80567ec6d3640fe270fdcd39d9e4791f4e5b6317f952356567ca7b51ec3d`.
- NoData: -9999؛ القيم الخام الصالحة في المشهد: 0–28.
- بالمقارنة مع قص المستطيل السابق (4,371,695 bytes)، خفّض القص الوطني حجم الملف بنحو 33.9% مع إخفاء المناطق خارج حدود Admin0.

### 12.3 تسجيل المصدرية
- عملية معالجة جديدة `run_id=6`: `WAPOR_V3_SYRIA_ADMIN0_CLIP_201801D1_V1`.
- أربعة عناصر processing I/O: رابط COG الأصلي، ملف الحدود، سكربت القص، والراستر الناتج.
- أصل وسيط جديد واحد مرتبط بإصدار WaPOR v3 L2.
- واجهة API: `/api/provenance` أعادت 7 مجموعات؛ `/api/lineage` أعادت 11 عنصراً.

### 12.4 تقدير حجم أرشيف AETI الكامل
أعاد كتالوج FAO عدد 252 مشهداً لـ `L2-AETI-D` ضمن 2018–2024. مجموع أحجام COG العالمية كما يعلنها الكتالوج يبلغ 521,275,858,957 bytes (نحو 521.28 GB عشرية)، وتتراوح أحجام المشاهد من نحو 1.84 إلى 2.23 GB.

نسبة حجم قصّ سوريا في مشهد الاختبار إلى حجم COG العالمي لذلك المشهد تساوي نحو 0.1476%. بتطبيق هذه النسبة على مجموع أحجام المشاهد الـ252، يبلغ تقدير التخزين المحلي **نحو 769 MB** لأرشيف AETI الديكادي كله.

هذا تقدير تخطيطي فقط، وليس قياساً لأرشيف مكتمل؛ تختلف القيم الصالحة والضغط والتغطية بين التواريخ، كما قد تختلف أحجام ملفات القص. لا يشمل التقدير منتجات E وI وT ولا الملفات الوصفية والنسخ الاحتياطية. لا يبدأ التنزيل الجماعي قبل تنفيذ عينة موزعة زمنياً للتحقق من التباين الفعلي.

### 12.5 قرار التنفيذ
اعتماد قص Admin0 polygon كأسلوب افتراضي لأصول WaPOR الوطنية. قبل التوسع:
1. تنفيذ عينات في مواسم وسنوات مختلفة وقياس الحجم الفعلي ونسبة NoData.
2. التحقق من صلاحية الحدود الإدارية ومصدرها وإصدارها؛ لا توصف بأنها حدود وطنية معتمدة قبل المراجعة.
3. تحديد هل المطلوب أرشيف AETI فقط أم AETI ومكوناته E/I/T.
4. بعد اجتياز QA، تنزيل الدفعات بحدود معدل مع استئناف آمن وتسجيل manifest لكل ملف.


## 13. تحقق متعدد التواريخ لقص WaPOR AETI على حدود سوريا (2026-12-11)

تم تنفيذ ثلاث عينات إضافية بنجاح، وأصبح لدينا أربع مشاهد موزعة على أربع سنوات/مواسم: 2018-01-01 و2019-07-01 و2021-01-01 و2023-10-01.

- جميع المشاهد الأربعة: EPSG:4326، Int16، NoData=-9999، scale=0.1، offset=0، والوحدة mm/day.
- شبكة القص متطابقة في جميعها: 6,925 × 5,130، وعدد الخلايا الصالحة 19,413,328 لكل مشهد.
- بقيت القيم الخام دون تحجيم؛ يطبق 0.1 عند التحليل.
- أحجام القص: 2.890، 6.246، 5.325، 4.127 MB على الترتيب. التباين يعكس اختلاف ضغط البيانات وتوزيع القيم، لذلك لا يصح استخدام نسبة مشهد واحد كتقدير ثابت.
- متوسط نسبة القص إلى COG العالمي عبر العينات الأربع 0.2301%. متوسط حجم القص 4.65 MB، والوسيط 4.73 MB.
- التقدير المركزي المحدّث لـ252 مشهداً AETI هو 1.17 GB عشرياً، مع سيناريو نطاق 0.75–1.55 GB باستخدام أصغر وأكبر نسبة مرصودة. هذا تقدير تخطيطي بأربع عينات وليس قياساً للأرشيف الكامل.

التقرير التفصيلي: `reports/WAPOR_AETI_SYRIA_MULTIDATE_CLIP_QA_v1.md`.
جدول القياسات: `reports/wapor_aeti_multidate_clip_metrics_v1.csv`.
ملفات GeoTIFF وmanifest لكل مشهد موجودة في `reports/wapor_v3_source_pilot/`.

**حالة المصدرية:** الملفات الثلاثة الإضافية محفوظة محلياً مع manifest وبصمة SHA-256، لكنها لم تُسجل بعد كـ source_asset أو كعمليات معالجة مستقلة في قاعدة البيانات. لا تُحسب ضمن أصول الكتالوج الـ35 ولا ضمن lineage المسجل. يجب تسجيلها قبل اعتبار مرحلة الحوكمة مكتملة.

**قرار:** اجتازت عينات القص الأربعة اختبارات الاتساق المكاني والبنيوي. الانتقال المناسب هو اقتناء AETI فقط على دفعات صغيرة قابلة للاستئناف، مع manifest وSHA-256 وفحوص QA لكل مشهد. لا يبدأ اقتناء E/I/T في هذه المرحلة.


## 14. تسجيل عينات WaPOR متعددة التواريخ في قاعدة البيانات — v1.26 (2026-12-11)

- سُجلت مشاهد AETI الثلاثة الإضافية كعمليات معالجة ناجحة: run_id 7 (2019-07-01)، run_id 8 (2021-01-01)، run_id 9 (2023-10-01).
- لكل عملية أربعة سجلات processing_run_io: مصدر COG الرسمي كرابط إدخال، ملف حدود OCHA، سكربت القص، وملف GeoTIFF الناتج؛ سُجلت SHA-256 والحجوم للملفات المحلية، ولم تُخترع بصمة للـ COG البعيد.
- أضيفت الملفات الثلاثة إلى `platform.source_asset` بالإصدار `FAO_WAPOR_V3_L2` (version_id=6)، الدور `intermediate`، مع الفترة الزمنية، CRS، الأبعاد، NoData، scale factor، ورمز المشهد وبيانات القص.
- تحقق PostgreSQL: العمليات 7–9 كلها `succeeded`؛ لكل عملية 4 سجلات I/O وأصل واحد. إجمالي أصول WaPOR في version_id=6 أصبح 6، وإجمالي سجلات I/O للعمليات 5–9 أصبح 19.
- تحقق API الفعلي `/api/provenance`: يعرض `asset_count=6` و`hashed_assets=6` للنسخة `FAO_WAPOR_V3_L2`.
- تصحيح حالة v1.25: كانت العبارة التي تفيد بأن العينات الثلاث لم تُسجل صحيحة وقت كتابة ذلك الإصدار فقط؛ وقد اكتمل التسجيل الآن في v1.26.
- تنبيه حوكمي: الأصول الستة كلها `intermediate`؛ لا يوجد حتى الآن ملف COG أصلي عالمي محفوظ محلياً ضمن سجل الأصول، لأن المصدر العالمي قُرئ عبر HTTP range requests. ملفات القص الوطنية مشتقات محلية وليست نسخاً كاملة من COG العالمي.
- أداة التسجيل: `reports/register_wapor_multidate_samples.py`؛ فُحصت بصياغة Python وشُغلت بنجاح على العينات الثلاث.

## 15. القرار التالي

الانتقال إلى دفعات AETI الوطنية فقط، مع استئناف آمن وتسجيل كل مشهد فور اكتماله. قبل تشغيل الدفعة الكاملة، يجب تثبيت QA على مستوى كل مشهد (CRS، transform، الأبعاد، NoData، scale/offset، الفترة، valid-pixel count، الحجم، SHA-256)، والتحقق من المشاهد المفقودة أو المكررة في فهرس FAO. لا تُوسّع إلى E/I/T قبل اجتياز دفعة AETI الأولى.

## 16. اكتمال الأرشيف الوطني WaPOR AETI-D — v1.27 (2026-12-11)

**الحالة: مكتمل — 252/252 مشهداً وطنياً مشتقاً ومُسجلاً في PostGIS.** هذا القسم يحل محل خطة الانتقال إلى الدفعات الواردة في القسم 15.

- جرى فهرسة واختيار 252 مشهداً فريداً من FAO WaPOR v3 L2-AETI-D للفترة 2018–2024، بواقع 36 فترة عشرية لكل سنة.
- الأرشيف النهائي: 252 GeoTIFF و252 manifest JSON، من 2018-01-01 إلى 2024-12-21، دون تواريخ مكررة.
- الحجم المحلي الإجمالي 1,343,090,118 bytes (1.343 GB عشرياً، نحو 1.251 GiB).
- كل الملفات 6,925 × 5,130، EPSG:4326، Int16، NoData=-9999، scale=0.1، offset=0، والوحدة المصدرية mm/day. القيم الخام محفوظة دون تحجيم.
- عدد الخلايا الصالحة 19,413,328 لكل مشهد وفق قناع الحدود الوطنية الثابت؛ مجموع العد عبر المشاهد 4,892,158,656 خلية-مشهد.
- تحقق مستقل من 252 بصمة SHA-256 وحجم الملف لكل GeoTIFF مقابل manifest: لا توجد حالات اختلاف؛ جميع البصمات فريدة.
- PostgreSQL: 252 عملية دفعة ناجحة، 252 أصل intermediate، و1,008 سجلات processing I/O (252 COG بعيداً + 252 حدود OCHA + 252 سكربت محلي + 252 ناتج GeoTIFF). سجلات COG البعيدة بلا SHA-256 محلي عن قصد؛ أما ملفات الإدخال المحلية والمخرجات الـ756 فلها بصمات.
- لا توجد تكرارات في تواريخ المشاهد أو مسارات المخرجات، وبصمة أصل source_asset تطابق بصمة مخرج العملية في كل الحالات.
- فحوص API بعد إعادة تشغيل الخدمات: /api/health و/api/provenance و/api/lineage و/api/governance جميعها HTTP 200. يعرض provenance إجمالي 258 أصل WaPOR، جميعها intermediate وممهورة ببصمة محلية؛ يتضمن الرقم أصول التجارب والمشتقات الشهرية السابقة إضافة إلى 252 مشهداً في هذا الأرشيف.
- **قيد مصدرية:** سُجلت بصمتا سكربت مختلفتان في سجل العمليات: 36 عملية مبكرة (2018) بالبصمة 7387afb5fe75cbc6c6fba4fbf7d41dc9937226df90a50f1478aff83ab0e2eaf5، و216 عملية لاحقة بالبصمة 8528140d4b989fbf5f02b9b1104c0b2256fc730176e729591b76f1537e549370 المطابقة للنسخة النهائية المحتفظ بها. جميع العمليات ناجحة، لكن نسخة السكربت المبكرة لم تُحفظ كملف مستقل؛ لذلك تبقى بصمتها موثقة دون أرشفة محتواها.
- لم تُحفظ ملفات COG العالمية الأصلية محلياً؛ جرى استخدام HTTP range requests لإنتاج مشتقات القص الوطنية. لذلك تصنيف الأصول الـ252 هو intermediate وليس original.
- تبقى حقول الترخيص وتاريخ الإصدار وتاريخ الوصول والاستشهاد الببليوغرافي الكامل لـWaPOR بحاجة إلى استكمال موثق.

**الملفات المرجعية:** WAPOR_AETI_SYRIA_ARCHIVE_COMPLETION_QA_v1.md، wapor_aeti_syria_archive_inventory_v1.json، wapor_aeti_syria_archive_inventory_v1.csv، وأداة إعادة بناء الجرد build_wapor_aeti_archive_inventory.py.

**الخطوة التالية:** إتاحة تغطية AETI الزمنية واستعلاماته على الخريطة عبر واجهة المنصة الوطنية، ثم فصل قرار اقتناء E/I/T كمرحلة مستقلة. لا يعني اكتمال الأرشيف وجود تحقق أرضي مستقل أو معايرة.


## 17. إتاحة أرشيف AETI على الخريطة الوطنية — v1.28 (2026-12-11)

- أضيفت ثلاث واجهات API مستقلة: /api/wapor/aeti/scenes لفهرس المشاهد الـ252، و/api/wapor/aeti/info?date=YYYY-MM-DD لبيانات المشهد وإحداثياته، و/api/wapor/aeti/image?date=YYYY-MM-DD لصورة PNG شفافة مشتقة من GeoTIFF.
- أضيفت إلى واجهة MapLibre لوحة «أرشيف WaPOR AETI الوطني»: اختيار التاريخ، عرض المشهد على الخريطة، وإخفاء الطبقة. التاريخ الافتراضي أحدث مشهد، 2024-12-21؛ الطبقة لا تُفعّل تلقائياً حتى لا تحجب خريطة المؤشر المعتادة.
- تُعرض الصور عند 1,800 × 1,333 بكسل، مع شفافية خارج حدود الدولة، وتدرج ثابت 0–6 mm/day للمقارنة الزمنية؛ القيم فوق 6 تتشبع بصرياً فقط. لا يُعدّل ملف GeoTIFF ولا القيم الخام.
- تحقق فعلي: scenes/info HTTP 200؛ image HTTP 200 ونوع image/png وتوقيع PNG سليم وأبعاد 1,800×1,333؛ تاريخ غير موجود يرجع HTTP 400؛ صفحة UI HTTP 200؛ فحص Python compile وJavaScript syntax ناجح.
- فحص ألفا للصورة التجريبية: 45.05% شفاف و54.95% صالح ضمن المستطيل المحيط، وهو متوافق مع قناع المضلع الوطني.
- **قبول بصري:** التُقطت صورة اختبار فعلية عبر Chrome headless للرابط http://127.0.0.1:8009/?aeti=2024-07-21. تظهر طبقة AETI على خريطة سوريا، مع إخفاء شبكة المؤشر الأخرى أثناء العرض، وإظهار التاريخ والمفتاح اللوني. الرابط المحلي ?aeti=1 يفتح أحدث مشهد. صورة الاختبار: reports/wapor_aeti_ui_v1_28_summer_clean.png.

المسارات: api_v1/server.py وapi_v1/index.html، مع نسخ ما قبل التعديل server.py.pre_wapor_aeti_map_v1_28 وindex.html.pre_wapor_aeti_map_v1_28.


## 17. Complete WaPOR v3 L2 national component archive — v1.29 (2026-12-11)

- AETI, E, I and T national polygon-clipped archives are complete for 2018-01-01 to 2024-12-21: 252 dekadal scenes per component; 1,008 outputs total.
- PostGIS batch lineage: 252 successful processing runs and 1,008 processing I/O records per component; 4,032 I/O records across the four components. Each run records three inputs (remote global COG URL, OCHA boundary, processing script) and one local output GeoTIFF.
- 1,008 output GeoTIFFs are registered as intermediate assets in WaPOR v3 L2 version_id=6. All have a local SHA-256; each output checksum matches its scene manifest.
- Output sizes total 2,786,672,444 bytes. The components preserve source dtype: AETI Int16; E/I/T UInt8. All share EPSG:4326, 6,925 × 5,130 grid, scale 0.1, offset 0 and mm/day units; NoData is -9999 for AETI and 255 for E/I/T.
- New API/UI exposes all four products using component-aware routes and a component selector. Legacy AETI endpoints remain available.
- Provenance caveat remains: these are national derivatives of remote FAO global COGs, not locally archived global originals. Remote COG checksums are not fabricated. Dataset-level license/citation/landing-page/release documentation gaps remain open.
- Detailed QA: WAPOR_COMPONENTS_SYRIA_ARCHIVE_COMPLETION_QA_v1_29.md; combined inventory JSON/CSV are stored in the same reports directory.

- Browser acceptance passed for the E deep link and all four component selections (E/I/T/AETI); each exposed 252 dates and rendered the 2024-07-21 map layer with no page errors. Screenshot: wapor_components_ui_v1_29_I.png.


## v1.30 — WaPOR national dekadal + monthly archive completed (2026-12-11)

- The complete 2018–2024 dekadal archive is now registered for AETI, E, I and T: 252 scenes and 252 succeeded runs per component, with 1,008 lineage I/O records per component.
- A derived monthly national archive was generated from the dekadal mean daily rates for all four components: 84 months/component, 336 monthly assets total, 336 unique local SHA-256 hashes. Monthly totals weight each dekad by its actual number of calendar days; all three dekads must be valid per pixel.
- Monthly derivatives are registered as intermediate, use product identifiers SFS-DERIVED-L2-{component}-M, and are explicitly not represented as official FAO monthly mapsets. Global source COGs remain remote inputs; no provider checksum is claimed for a remote URL.
- Monthly output raster total: 1,833,481,648 bytes. EPSG:4326, 6,925 × 5,130, Int16 raw values, scale 0.1, mm/month, NoData=-32768; 19,413,328 valid pixels per scene under the current national boundary mask.
- New monthly API endpoints: /api/wapor/monthly/scenes, /api/wapor/monthly/info, /api/wapor/monthly/image. The map UI supports both dekadal and monthly frequencies for AETI/E/I/T; legacy dekadal routes remain functional.
- Browser and API checks passed. The full QA report and machine-readable inventories are stored under national_database_v0_1/reports/.
- Scientific QA caveat: sampled AETI versus E+I+T comparison is close in mean absolute terms but not exactly equal in every sampled cell; isolated differences up to 3.20 mm were observed and remain a targeted QA item. No independent field validation is implied.
- All new work remains in the active TEMP workspace; no original project repository files were changed.


## v1.31 — Full-resolution national WaPOR monthly summary series (2026-12-11)

- Computed 336 full-resolution national summaries (84 months × AETI/E/I/T) from monthly rasters using WGS84 geodesic pixel areas; no sampled or cosine-latitude approximation was used for the reported national means.
- Each component/month has 19,413,328 valid pixels representing 187,422.958 km² under the current national mask.
- Added GET /api/wapor/monthly/series?component=AETI|E|I|T and a national monthly time-series chart in the map UI; chart is shown in monthly mode and hidden in dekadal mode.
- Browser acceptance: E monthly chart 84 points (2018-01–2024-12), map E 2024-07; T dekadal 252 scenes and map T 2024-07-21; no JavaScript page errors.
- Outputs and methodology are in reports/wapor_v3_syria_monthly_national_series_v1.csv, component CSVs, JSON metadata and WAPOR_V3_SYRIA_DEKADAL_MONTHLY_ARCHIVE_QA_v1_30.md.
- The summaries are descriptive raster-derived estimates and are not independently validated by in-situ observations.


## v1.32 — Monthly series CSV export (2026-12-11)

- Added an in-panel CSV export for the 84-point monthly national area-weighted WaPOR time series.
- Browser QA verified the actual UI export filename, MIME type, CSV fields and 84 monthly records; map/chart/dekadal regression checks passed with no browser errors.


## v1.33 — Final MapLibre raster overlay QA (2026-12-11)

- Explicitly waited for the monthly image source to finish loading; visually confirmed the Syria raster overlay and monthly chart in the browser. No failed requests or JavaScript page errors.
- Final acceptance screenshots are stored under reports/: wapor_monthly_chart_visible_v1_32.png and wapor_overlay_loaded_v1_32.png.

## v1.34 — WaPOR administrative derivatives registered (2026-12-13)

Added three hashed intermediate CSV assets for WaPOR v3 administrative zonal statistics at ADM1, ADM2, and ADM3. The current processing run is WAPOR_V3_SYRIA_ADMIN_ZONAL_2018_2024_V1 (status succeeded) with run_id=1354 and 352 processing_run_io records: 346 inputs (336 monthly raster assets, component inventory manifests, OCHA administrative boundaries, national series validation reference, and processing script) plus six outputs (three statistics CSVs, QA JSON, roll-up validation CSV, and hierarchy reconciliation CSV).

WaPOR version 6 now contains 1,353 registered assets, all with SHA-256. The derived table platform.wapor_admin_monthly_stats contains 116,928 rows and references WaPOR dataset version 6. These are intermediate administrative summaries derived from the previously registered national monthly WaPOR clips; they are not original FAO source products. The API now reads these results from PostGIS through the read-only application role. Full spatial method, QA, hashes, and the Arwad support limitation are documented in WAPOR_ADMIN_ZONAL_STATS_QA_v1.md.

## v1.35 — WaPOR administrative map service (2026-12-13)

Added a read-only GeoJSON API route for the monthly WaPOR administrative statistics, joining the three OCHA administrative geometry tables to platform.wapor_admin_monthly_stats for source version 6. This is a presentation/API derivative only; no source assets or processing lineage were changed. The endpoint and MapLibre choropleth passed matrix tests for 3 levels × 4 components and browser interaction tests. Five quantile classes are recalculated for each selected month and administrative level.

## v1.36 — Choropleth temporal reference (2026-12-13)

The WaPOR administrative GeoJSON endpoint now returns a fixed temporal classification reference derived from all 84 months of registered administrative statistics for the selected component and level. This is presentation metadata only; no new source data assets or database observations were created. Full threshold manifest is stored under reports.

## v1.38 — Derived anomaly analysis layer (2026-12-13)

The administrative anomaly API is a derived analytical view over registered WaPOR monthly zonal statistics. It does not create or imply additional upstream satellite assets. The baseline uses six other years for each calendar month (leave-one-year-out). See WAPOR_ADMIN_ANOMALY_QA_v1_38.md.
