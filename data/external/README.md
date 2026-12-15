# external

> هذا الملف يعرّف دور المجلد حتى يستطيع المطوّر أو AI Agent فهمه دون تخمين.

## الدور

External source inputs; consult each dataset README and catalog record. Never mix source data with processed products.

## الجرد الحالي

- المسار: `data/external/`
- الملفات المباشرة المدرجة في الجرد: 1
- الحجم الإجمالي للملفات المباشرة: 20,253 bytes
- Recursive size: 471,402,468 bytes
- Immediate subfolders: chirps_v3_daily_rnl_syria, chirps_v3_daily_rnl_syria_pilot, chirps_v3_diagnostics, copernicus_dem_glo30_extremes, gpm_imerg_final_v07b, hdx_cod_ab_syr, hdx_syria_populated_places, hotosm_syria_populated_places_2026, nasa_power_merra2_monthly_syria
- Recursive files (including subfolders): 360
- تاريخ إنشاء الجرد: 2026-12-14T14:16:45.506334+00:00

## قواعد التعامل

1. لا تحذف أو تستبدل أي ملف قبل التحقق من المصدر والاعتماديات والنسخ الاحتياطية.
2. لا تنشئ نسخة ثانية من البيانات لمجرد استخدامها في صفحة؛ اربط المنتج بالمرجع الأصلي.
3. وثّق لكل مجموعة بيانات: الجهة المنتجة، اسم المنتج وإصداره، رابط المصدر، الترخيص والإسناد، تاريخ الوصول، الفترة، التغطية، الدقة/التواتر، المعالجة، والقيود.
4. سجّل سكربتات البناء والمنتجات التابعة في `catalog/`، ولا تعتبر وجود الملف دليلاً على صحة علمية.
5. راجع README الأعلى و`docs/PROJECT_IDENTITY_AR.md` قبل توسيع نطاق هذا المجلد.

## الفهرس المركزي

- `catalog/datasets.csv` — سجل مجموعات البيانات ومصدرها ودورها.
- `catalog/file_inventory.csv` — جرد الملفات وبصمات SHA-256.
- `catalog/exact_duplicate_groups.json` — مجموعات الملفات المتطابقة تماماً؛ لا يعني ذلك جواز حذفها.
- `catalog/web_page_data_links.csv` — مراجع البيانات المحلية المستخرجة من صفحات الويب.
