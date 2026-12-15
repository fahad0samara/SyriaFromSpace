import os,sqlite3,geopandas as gpd
p='outputs/reports/syria_2024_25_cropland_hotspots_Sentinel2_HOT_OCHA.gpkg'
c=sqlite3.connect(p); layers=[r[0] for r in c.execute('select table_name from gpkg_contents')]; c.close()
for l in layers:
 g=gpd.read_file(p,layer=l)
 assert len(g)==107,(l,len(g))
 assert g.crs.to_epsg()==4326,(l,g.crs)
 assert g.geometry.is_valid.all(),l
poly=gpd.read_file(p,layer='hotspot_polygons')
assert int(poly.sentinel2_checked.sum())==3
assert set(poly.loc[poly.sentinel2_checked,'cluster_id'])=={'Al-Hasakeh_C017','Aleppo_C002','Hama_C003'}
report='''# الخريطة الوطنية المتكاملة للبؤر الزراعية — موسم 2024–2025

## ما الذي جُمِع؟

تم دمج 107 مضلعات للبؤر الزراعية المتصلة المستخلصة من عجز CHIRPS وانخفاض MODIS NDVI ضمن الأراضي المصنفة Cropland، مع نقاط التجمعات السكانية من HOT/OSM وبيانات المطابقة مع OCHA. ثم أضيفت نتائج التحقق المستقل من Sentinel-2 L2A لأكبر ثلاث بؤر كاملة المضلع.

## البؤر الثلاث التي خضعت للتحقق

| البؤرة | عدد خلايا البؤرة | أقرب تجمع HOT | نقطة التجمع داخل المضلع | وسيط فرق NDVI الموسمي | نسبة البكسلات أقل من −0.02 | وسيط الربيع | نسبة الربيع أقل من −0.02 |
|---|---:|---|---|---:|---:|---:|---:|
| الحسكة C017 | 423 | أم عظام | نعم | −0.093 | 83.4% | −0.374 | 90.5% |
| حلب C002 | 268 | دير قاق | نعم | −0.002 | 27.7% | −0.332 | 91.7% |
| حماة C003 | 73 | بويضة | نعم | −0.003 | 24.4% | −0.192 | 75.6% |

## تفسير النتائج

- الحسكة تظهر انخفاضاً واضحاً على مستوى الموسم كله، وتتركز الإشارة في الشتاء والربيع.
- حلب وحماة أقرب إلى الاستقرار عند تجميع المراحل، لكن انخفاض الربيع قوي في كلتيهما. يجب عدم إخفاء هذا التباين الموسمي خلف ملخص واحد.
- مقارنة Sentinel-2 بين 2023–2024 و2024–2025 فقط؛ لا تثبت خسارة الغلة أو سبب التغير. NDVI يقيس اخضرار الغطاء النباتي، لا إنتاجية المحصول.
- وجود نقطة قرية داخل مضلع لا يعني أن كامل القرية أو سكانها متأثرون. كما أن البؤر ناتجة عن اتصال 8 اتجاهات لخلايا شبكية، وليست حدود حقول أو أضرار ميدانية.
- بيانات HOT/OSM تخضع لترخيص ODbL ويجب الإبقاء على الإسناد وشروط الترخيص عند إعادة النشر.

## الملفات

- الخريطة الوطنية: `outputs/figures/syria_2024_25_national_cropland_hotspots_sentinel2_validated.png`
- GeoPackage المتكامل (6 طبقات، 107 سجلات لكل طبقة): `outputs/reports/syria_2024_25_cropland_hotspots_Sentinel2_HOT_OCHA.gpkg`
- خريطة المقارنة التفصيلية للبؤر الثلاث: `outputs/figures/syria_top3_sentinel2_NDVI_delta_comparison.png`
- تقرير التحقق التفصيلي: `outputs/reports/Syria_Top3_Sentinel2_Validation_AR.md`
- جدول إحصاءات Sentinel-2: `outputs/sentinel2_validation_2024_25/full_polygon_top3/syria_top3_full_polygon_pixelwise_summary.csv`

## فحوص الجودة

- ست طبقات GeoPackage؛ 107 سجلات في كل طبقة.
- CRS: EPSG:4326؛ جميع الأشكال الهندسية صالحة.
- ثلاث بؤر فقط موسومة `sentinel2_checked=true`، وباقي البؤر تظل دون ادعاء تحقق Sentinel-2.
- لم يتم تعديل الملف الأصلي؛ أُنشئ GeoPackage جديد منفصل.
- لا Git add/commit/push ولا رفع إلى Hugging Face.
'''
out='outputs/reports/Syria_2024_25_Integrated_Cropland_Hotspots_AR.md'
with open(out,'w',encoding='utf-8') as f:f.write(report)
print('QA_PASS layers',len(layers),'each_107 EPSG4326 valid; checked=3')
print('REPORT',os.path.abspath(out))
print('GPKG_BYTES',os.path.getsize(p),'MAP_BYTES',os.path.getsize('outputs/figures/syria_2024_25_national_cropland_hotspots_sentinel2_validated.png'))
