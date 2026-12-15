# نشر بوابة Syria From Space على Hugging Face

- **Space:** https://huggingface.co/spaces/samara12s/syria-from-space
- **رابط التطبيق الثابت:** https://samara12s-syria-from-space.static.hf.space/index.html
- **المستودع البرمجي:** https://github.com/fahad0samara/SyriaFromSpace
- **SDK:** Static HTML (`sdk: static`)
- **مصدر النشر المحلي:** محتويات `web/` فقط، بعد استبعاد النسخ الاحتياطية وملفات فحص الواجهة المؤقتة.
- **حجم الإصدار المنشور:** 531 ملفاً، نحو 160.08 MB.
- **حالة التحقق:** Space runtime `RUNNING`، واستجابة `index.html` كانت HTTP 200.

## حدود ما تم رفعه

هذا Space يعرض بوابة الخرائط والمنتجات الثابتة. لم تُرفع قاعدة PostgreSQL/PostGIS، أو أرشيفات WaPOR الخام، أو بيانات `data/external` الأصلية الكبيرة، أو ملفات الاعتماد. تبقى تراخيص المصادر والاشتراطات الخاصة بكل منتج كما هي في `docs/DATA_SOURCES.md`.

## تحديث النشر

يُعاد تجهيز مجلد النشر من محتويات `web/` ثم يُرفع إلى مستودع Space نفسه. لا تستخدم رفع جذر المشروع كاملاً إلى Hugging Face؛ يجب الحفاظ على الفصل بين واجهة العرض والبيانات الخام وقاعدة البيانات.

## GitHub release

The companion GitHub release was pushed to `main` at commit `a09faaf8e91b239cbadaa40706c9119d7f4838cc`. The curated release manifest is `catalog/github_release_manifest.csv`.
