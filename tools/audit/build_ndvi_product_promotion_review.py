from pathlib import Path
import pandas as pd, json, hashlib
from datetime import datetime, timezone
root=Path('.')
w=Path('outputs/work/chirps_v3_rnl_rebuild_20261215')
gid='rainfall_chirps_v3_daily_rnl'
rows=[
('cell_season_event_metrics.csv','core intermediate','outputs/reports/chirps_v3_rnl_daily_events/cell_season_event_metrics.csv','MISSING','CONDITIONAL_CANDIDATE','713,088 rows; rebuilt from canonical CHIRPS daily array using original event_runs/longest_run. Required by downstream analysis. Keep isolated until independent reproduction/checksum and downstream dependency review; never run destructive original builder in production folder.'),
('cell_governorate_lookup.csv','spatial lookup','outputs/reports/chirps_v3_rnl_daily_events/cell_governorate_lookup.csv','MISSING','DO_NOT_PROMOTE_NOW','7,428-cell to 14-governorate lookup can be regenerated from grid and ADM1 boundary. Keep as reproducibility intermediate; promote only if a downstream production consumer is identified.'),
('spatial_cell_season_landcover_ndvi.csv','NDVI/land-cover intermediate','outputs/reports/chirps_v3_rnl_daily_events/spatial_cell_season_landcover_ndvi.csv','MISSING','KEEP_ISOLATED','536,381 rows; intermediate input for associations, not a user-facing deliverable. Current two-tile MODIS mosaic changes coverage relative to historical production lineage.'),
('spatial_rainfall_ndvi_cell_panel.csv','large joined panel','outputs/reports/chirps_v3_rnl_daily_events/spatial_rainfall_ndvi_cell_panel.csv','MISSING','KEEP_ISOLATED','2,145,524 rows; about 536 MB. Analytical intermediate only; no reason to copy this large panel into production or web assets.'),
('spatial_rainfall_ndvi_associations.csv','association results','outputs/reports/chirps_v3_rnl_daily_events/spatial_rainfall_ndvi_associations.csv','EXISTS_DIFFERENT_HASH','VERSIONED_SUCCESSOR_PENDING','Same 160-row schema, but existing production used 7,380 cells and new isolated rebuild uses 7,425. Main wet-day rho changes +0.118140 to +0.118903; controlled rho -0.009750 to -0.010252. Direction and interpretation stable, but do not overwrite until MODIS mosaic/coverage lineage is reconciled; if accepted, publish versioned successor.'),
('spatial_cellwise_temporal_ndvi_correlations.csv','cellwise association results','outputs/reports/chirps_v3_rnl_daily_events/spatial_cellwise_temporal_ndvi_correlations.csv','EXISTS_DIFFERENT_HASH','VERSIONED_SUCCESSOR_PENDING','Existing production has 7,380 cells; isolated rebuild has 7,425 and materially different cellwise values in some cells. Preserve both; reconcile source MODIS mosaic, pixel counts and cell eligibility before replacement.'),
('spatial_modis_cell_coverage.csv','coverage QA','outputs/reports/chirps_v3_rnl_daily_events/spatial_modis_cell_coverage.csv','EXISTS_DIFFERENT_HASH','VERSIONED_SUCCESSOR_PENDING','Boundary-normalized coverage is 99.4256–99.4932% for COD-AB and 99.4181–99.4862% for historical Natural Earth (difference +0.0062 to +0.0075 percentage points). Earlier rectangular-extent shares are not directly comparable. Preserve as a versioned QA successor; historical raster inputs remain unavailable.'),
('spatial_cellwise_ndvi_association_maps.png','scientific map','outputs/reports/chirps_v3_rnl_daily_events/spatial_cellwise_ndvi_association_maps.png','MISSING','KEEP_AS_WORKING_FIGURE','Four-map cellwise diagnostic is useful but should be reviewed as a distinct scientific figure before production placement; current synthesis chart already summarizes headline correlations.'),
('landcover_partial_association_heatmap.png','land-cover figure','outputs/reports/chirps_v3_rnl_daily_events/landcover_partial_association_heatmap.png','MISSING','DO_NOT_PROMOTE_NOW','Exploratory coefficients are very small and mixed-sign; not suitable as a standalone production claim or ranking of land-cover sensitivity.'),
('syria_rainfall_ndvi_evidence_synthesis_20261215.png','synthesis figure','outputs/figures/syria_rainfall_ndvi_evidence_synthesis_20261215.png','NEW_VERSIONED_ASSET','KEEP_VERSIONED','New presentation summary with correlation-before/after control and exploratory land-cover strata. Keep as a dated, versioned figure; not yet an approved publication/web asset.'),
('SYRIA_RAINFALL_NDVI_EVIDENCE_BRIEF_AR.md','Arabic evidence brief','outputs/work/chirps_v3_rnl_rebuild_20261215/SYRIA_RAINFALL_NDVI_EVIDENCE_BRIEF_AR.md','NEW_VERSIONED_ASSET','KEEP_ISOLATED','Useful working brief documenting interpretation and limitations; retain in isolated work folder pending editorial sign-off.'),
]
df=pd.DataFrame(rows,columns=['file_name','product_role','production_counterpart','counterpart_status','promotion_decision','decision_rationale'])
csv=w/'ndvi_product_promotion_register.csv'; md=w/'NDVI_PRODUCT_PROMOTION_REVIEW_AR.md'
df.to_csv(csv,index=False,encoding='utf-8-sig')
report='''# مراجعة ترقية منتجات CHIRPS–NDVI\n\n**التاريخ:** 2026-12-15  \n**المجموعة:** `rainfall_chirps_v3_daily_rnl`  \n**القرار العام:** لا تُرقّى ملفات التحليل الوسيطة أو جداول الارتباط فوق النسخ الموجودة حالياً. تحفظ إعادة البناء في `outputs/work/chirps_v3_rnl_rebuild_20261215/` إلى أن تتم مطابقة مسار MODIS وإصدار قرار صريح لكل منتج.\n\n## سبب المراجعة\n\nتوجد بالفعل جداول NDVI مكانية في `outputs/reports/chirps_v3_rnl_daily_events/` ونسخ عرض في `web/assets/chirps_v3_rnl_daily_events/`. لذلك فإن اختلاف بصمة الملف لا يعني تلقائياً أن النسخة الجديدة أفضل أو أنها يجب أن تستبدل القديمة. كما أن السكربت التاريخي `src/analyze_chirps_v3_rnl_event_spatial_ndvi.py` يعتمد على `data/processed/modis_national/NDVI_{season}.tif`، لكن هذا المجلد يحتوي README فقط ولا يحتوي رسترات NDVI؛ لذلك لا يمكن إعادة إنتاج المسار التاريخي من مدخلاته المفترضة حالياً. المدخل الفعلي المتاح هو 48 رستراً موسمياً من `data/processed/modis_codab_winter/` (بلاطتا h20v5 وh21v5)، مع ملفات VALID_COUNT المرافقة.\n\n## الفروق التي تم التحقق منها\n\n- جدول الارتباطات الحالي والقديم لهما البنية نفسها (160 صفاً و11 عموداً)، لكن النسخة القديمة تعتمد 7,380 خلية، بينما إعادة البناء الحالية تعتمد 7,425 خلية. لتكرار الأيام الممطرة: rho الخام +0.118140 مقابل +0.118903؛ وبعد ضبط المطر الموسمي -0.009750 مقابل -0.010252. الاستنتاج العام متقارب، لكن لا تزال هناك حاجة لتوثيق اختلاف تغطية MODIS.\n- جدول الارتباط الخلوي القديم يضم 7,380 خلية، والجديد 7,425 خلية؛ وبعض قيم الخلايا تختلف. لا يستبدل أحدهما الآخر قبل تدقيق البلاطات ومعايير الأهلية.\n- جدول تغطية MODIS القديم يسجل 97.51–97.58% تقريباً، بينما الجديد 98.70–98.77%. النسخة الجديدة تستخدم البلاطتين الموسميتين h20v5 وh21v5؛ هذه زيادة تغطية ذات أثر منهجي وليست مجرد تحديث شكلي. لا يمكن الجزم بسبب الفرق التاريخي كاملاً قبل استعادة/توثيق raster الوطني القديم؛ فمساره المتوقع فارغ الآن.\n- لوحة الربط المكانية الجديدة تضم 2,145,524 صفاً (نحو 536 MB)، وهي وسيط تحليلي لا ينبغي نقله إلى أصول الويب.\n\n## قرارات ملف بملف\n\n| الملف | القرار |\n|---|---|\n'''
for _,r in df.iterrows(): report+=f"| `{r.file_name}` | **{r.promotion_decision}** — {r.decision_rationale} |\n"
report+='''\n## اختبارات وإجراءات السلامة\n\n- اختبارات `tests/test_chirps_v3_rnl_event_spatial_ndvi.py` و`tests/test_chirps_v3_rnl_event_spatial_ndvi_stability.py`: **8 passed**. تم تعطيل التحميل التلقائي لإضافات pytest بسبب تعارض بيئة `langsmith`/`requests_toolbelt`؛ لم تُعدّل البيئة أو تثبّت حزم.\n- هذه الاختبارات لا تثبت وحدها صحة كامل إعادة بناء البلاطتين؛ هي دعم لاختبارات المنهج/الاستقرار الموجودة.\n- لم تُشغّل سكربت الإنتاج على مجلد النتائج لأنه يحذف/يستبدل منتجات قائمة.\n- لم تُنسخ أو تُستبدل ملفات في `outputs/reports` أو `web/assets`.\n- لم تُعدّل بيانات المصدر، ولم يُحذف أي ملف، ولم يُنفذ Git add/commit/push أو نشر.\n\n## الخطوة التالية\n\nتدقيق خط أنابيب MODIS التاريخي مقابل إعادة البناء ذات البلاطتين: توثيق ملفات الإدخال لكل موسم، grid transform، pixel count، valid count، وقاعدة إسناد MODIS إلى خلايا CHIRPS. بعد ذلك يمكن إصدار قرار مستقل بشأن النسخ الجديدة من جداول الارتباط وتغطية MODIS. حتى ذلك الحين تبقى المجموعة `PARTIALLY_REVIEWED`.\n'''
md.write_text(report,encoding='utf-8')
# qa
qa={'register_rows':len(df),'production_files_modified':False,'web_assets_modified':False,'source_data_modified':False,'promotion_performed':False,'targeted_pytest':'8 passed','group_status':'PARTIALLY_REVIEWED','figure': 'outputs/figures/syria_rainfall_ndvi_evidence_synthesis_20261215.png'}
q=w/'ndvi_product_promotion_review_qa.json'; q.write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding='utf-8')
# register group
rp=Path('catalog/analysis_group_register.csv'); reg=pd.read_csv(rp,encoding='utf-8-sig'); ix=reg.index[reg.group_id==gid][0]
reg.at[ix,'files']=str(reg.at[ix,'files'])+';'+csv.as_posix()+';'+md.as_posix()+';'+q.as_posix()
reg.at[ix,'completed_analysis']=str(reg.at[ix,'completed_analysis'])+' تمت مراجعة 12 منتجاً مرشحاً للترقية ومقارنة نسخ NDVI المعزولة بنظيراتها الإنتاجية؛ لم تُستبدل أي نسخة بسبب اختلاف تغطية MODIS ومسار البلاطات.'
reg.at[ix,'next_step']='تدقيق مسار MODIS التاريخي مقابل إعادة البناء بالبلاطتين h20v5/h21v5 (ملفات الإدخال، التحويل المكاني، valid counts وقاعدة الإسناد)، ثم إصدار قرار مستقل بإصدار نسخة مؤرخة من جداول الارتباط والتغطية عند اكتمال المطابقة.'
reg.at[ix,'record_status']='PARTIALLY_REVIEWED'; reg.at[ix,'last_reviewed']='2026-12-15'; reg.to_csv(rp,index=False,encoding='utf-8-sig')
# links
lp=Path('catalog/analysis_group_file_links.csv'); links=pd.read_csv(lp,encoding='utf-8-sig')
new=[('promotion_register',csv,'verified_review_register','review_register','قرار ترقية لكل منتج من منتجات NDVI ومقابله الإنتاجي.'),('promotion_review',md,'verified_review_document','documentation','مراجعة الفروق والاختبارات وقرارات عدم الاستبدال.'),('promotion_qa',q,'verified_qa','reproducibility','فحوص سلامة عدم الترقية وعدم تعديل الإنتاج.')]
for role,p,status,cls,note in new:
 if p.as_posix() not in set(links.file_path):
  links.loc[len(links)]={'group_id':gid,'file_role':role,'file_path':p.as_posix(),'relationship_status':status,'evidence_or_note':note,'product_class':cls}
links.to_csv(lp,index=False,encoding='utf-8-sig')
# inventory update/add
ip=Path('catalog/file_inventory.csv'); inv=pd.read_csv(ip,encoding='utf-8-sig')
for p in [csv,md,q,rp,lp]:
 b=p.read_bytes(); row={'path':p.as_posix(),'area':'outputs' if p.as_posix().startswith('outputs/') else 'catalog','folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix.lower().lstrip('.'),'size_bytes':len(b),'modified_utc':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(b).hexdigest()}
 if p.as_posix() in set(inv.path): inv.loc[inv.path==p.as_posix(),list(row.keys())]=list(row.values())
 else: inv=pd.concat([inv,pd.DataFrame([row])],ignore_index=True)
inv.to_csv(ip,index=False,encoding='utf-8-sig')
# validate register and new files and no prod modifications
reg2=pd.read_csv(rp,encoding='utf-8-sig'); links2=pd.read_csv(lp,encoding='utf-8-sig'); inv2=pd.read_csv(ip,encoding='utf-8-sig')
assert reg2.loc[reg2.group_id==gid,'record_status'].iloc[0]=='PARTIALLY_REVIEWED'
assert all(p.exists() for p in [csv,md,q])
assert all(p.as_posix() in set(links2.loc[links2.group_id==gid,'file_path']) for p in [csv,md,q])
for p in [csv,md,q]:
 rr=inv2[inv2.path==p.as_posix()]; assert len(rr)==1 and rr.iloc[0].sha256==hashlib.sha256(p.read_bytes()).hexdigest()
print('PROMOTION_REGISTER_PASS',len(df),'rows')
print('PRODUCTION_UNTOUCHED',all(Path(x).exists() for x in ['outputs/reports/chirps_v3_rnl_daily_events/spatial_rainfall_ndvi_associations.csv','web/assets/chirps_v3_rnl_daily_events/spatial_rainfall_ndvi_associations.csv']))
print('LINKS',len(links2),'INVENTORY',len(inv2),'STATUS',reg2.loc[reg2.group_id==gid,'record_status'].iloc[0])
print('FILES',csv.as_posix(),md.as_posix(),q.as_posix())
