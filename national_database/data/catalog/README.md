# catalog

> هذا الملف يعرّف دور المجلد حتى يستطيع المطوّر أو AI Agent فهمه دون تخمين.

## الدور

Compact metadata and inventory exports for the companion WaPOR/PostGIS database; not the raster archive or PostgreSQL data directory.

## الجرد الحالي

- المسار: `national_database/data/catalog/`
- الملفات المباشرة المدرجة في الجرد: 16
- الحجم الإجمالي للملفات المباشرة: 5,100,360 bytes
- Recursive size: 5,100,360 bytes
- Immediate subfolders: none
- Recursive files (including subfolders): 17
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
