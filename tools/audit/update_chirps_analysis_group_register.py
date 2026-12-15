from pathlib import Path
import csv
root=Path.cwd(); regp=root/'catalog/analysis_group_register.csv'; linkp=root/'catalog/analysis_group_file_links.csv'
with regp.open(encoding='utf-8-sig',newline='') as f: regs=list(csv.DictReader(f)); regfields=list(regs[0].keys())
with linkp.open(encoding='utf-8-sig',newline='') as f: links=list(csv.DictReader(f)); linkfields=list(links[0].keys())
r=regs[0]
# Four intermediates are now rebuilt in an isolated workspace; event catalogue remains intentionally omitted.
rebuilt={'cell_season_event_metrics.csv','cell_governorate_lookup.csv','spatial_cell_season_landcover_ndvi.csv','spatial_rainfall_ndvi_cell_panel.csv'}
for x in links:
 if x['group_id']=='rainfall_chirps_v3_daily_rnl' and Path(x['file_path']).name in rebuilt:
  x['relationship_status']='rebuilt_isolated_verified'
  x['evidence_or_note']='أعيد اشتقاقه في outputs/work/chirps_v3_rnl_rebuild_20261215؛ لم يُرقَّ إلى مجلد النتائج الإنتاجي.'
 if x['group_id']=='rainfall_chirps_v3_daily_rnl' and Path(x['file_path']).name=='event_catalogue.csv':
  x['relationship_status']='expected_output_missing'
# Add only key new reproducible artifacts; do not link transient inspection scripts.
new=[
('rainfall_metrics_rebuild','outputs/work/chirps_v3_rnl_rebuild_20261215/cell_season_event_metrics.csv','rebuilt_isolated_verified','713,088 سجلاً؛ طوبولوجيا أحداث المطر من دوال السكربت الأصلي؛ تحقق تجميع وطني.','core'),
('governorate_lookup_rebuild','outputs/work/chirps_v3_rnl_rebuild_20261215/cell_governorate_lookup.csv','rebuilt_isolated_verified','7,428 خلية مرتبطة بالمحافظات الـ14.','core'),
('ndvi_cell_landcover_panel','outputs/work/chirps_v3_rnl_rebuild_20261215/spatial_cell_season_landcover_ndvi.csv','generated_isolated_verified','536,381 سجل NDVI؛ MODIS tile mosaics per season؛ حد أدنى 10 pixels.','core'),
('rainfall_ndvi_join_panel','outputs/work/chirps_v3_rnl_rebuild_20261215/spatial_rainfall_ndvi_cell_panel.csv','generated_isolated_verified','2,145,524 سجل؛ 24 موسماً و4 تعريفات أحداث وطبقات WorldCover.','core'),
('rainfall_ndvi_associations','outputs/work/chirps_v3_rnl_rebuild_20261215/spatial_rainfall_ndvi_associations.csv','generated_isolated_verified','160 ارتباطاً fixed-effects partial-rank عبر تعريفات الحدث وفئات الغطاء الأرضي.','association'),
('cellwise_temporal_associations','outputs/work/chirps_v3_rnl_rebuild_20261215/spatial_cellwise_temporal_ndvi_correlations.csv','generated_isolated_verified','ارتباطات زمنية لكل خلية؛ 7,420 خلية لديها 24 موسماً كاملاً.','association'),
('governorate_cellwise_summary','outputs/work/chirps_v3_rnl_rebuild_20261215/spatial_cellwise_governorate_summary.csv','generated_isolated_verified','ملخصات وصفية للمحافظات الـ14؛ دمشق n=5 خلايا فقط.','summary'),
('modis_coverage_qa','outputs/work/chirps_v3_rnl_rebuild_20261215/spatial_modis_cell_coverage.csv','generated_isolated_verified','تغطية NDVI الصالحة 98.70–98.77% في خلايا CHIRPS.','diagnostic_qa'),
('analysis_completion_report','outputs/work/chirps_v3_rnl_rebuild_20261215/analysis_completion_report.json','generated_isolated_verified','ملخص اكتمال التحليل والقيود والمنهج.','diagnostic_qa'),
('cellwise_association_map','outputs/work/chirps_v3_rnl_rebuild_20261215/spatial_cellwise_ndvi_association_maps.png','generated_isolated_verified','خرائط الارتباط الزمني الخام والمضبوط للمطر وNDVI.','presentation'),
('landcover_association_heatmap','outputs/work/chirps_v3_rnl_rebuild_20261215/landcover_partial_association_heatmap.png','generated_isolated_verified','خريطة حرارية للارتباطات الجزئية حسب الغطاء الأرضي.','presentation'),
('rebuild_script','tools/audit/rebuild_chirps_cell_metrics_isolated.py','verified_script','إعادة بناء مؤشرات الخلية والموسم في مساحة معزولة.','reproducibility'),
('ndvi_join_script','tools/audit/build_chirps_modis_join_isolated.py','verified_script','دمج بلاطتي MODIS مع خلايا CHIRPS وإنشاء لوحة المطر–NDVI.','reproducibility'),
('association_script','tools/audit/calculate_chirps_ndvi_associations_isolated.py','verified_script','حساب fixed-effects partial-rank associations.','reproducibility'),
('cellwise_script','tools/audit/calculate_chirps_ndvi_cellwise_isolated.py','verified_script','حساب الارتباطات الزمنية لكل خلية وملخص المحافظات.','reproducibility'),
('finalization_script','tools/audit/finalize_chirps_ndvi_analysis_isolated.py','verified_script','إنشاء خرائط النتائج وتقرير الاكتمال.','reproducibility'),
]
existing={(x['group_id'],x['file_path']) for x in links}
for role,path,status,note,klass in new:
 if ('rainfall_chirps_v3_daily_rnl',path) not in existing:
  links.append({'group_id':'rainfall_chirps_v3_daily_rnl','file_role':role,'file_path':path,'relationship_status':status,'evidence_or_note':note,'product_class':klass})
# Update group narrative using verified current state.
r['files']=r['files']+';outputs/work/chirps_v3_rnl_rebuild_20261215/'
r['completed_analysis']=r['completed_analysis']+' إعادة اشتقاق معزولة لـ713,088 سجل cell-season-event metrics وربط 7,428 خلية بالمحافظات؛ إعادة بناء لوحة NDVI/غطاء أرضي (536,381 صفاً) ولوحة المطر–NDVI (2,145,524 صفاً) عبر 24 موسماً؛ حساب 160 ارتباط fixed-effects partial-rank، و7,425 ارتباطاً خلوياً زمنياً، وملخصات 14 محافظة؛ إنشاء خرائط ارتباط وheatmap. تمت مطابقة المؤشرات الوطنية مع المنتجات المحتفظ بها بفروق عددية قصوى تقارب 1.14e-13.'
r['gaps']='لا يوجد event_catalogue.csv (11,392,849 حدثاً) ولم يُعد بناؤه عمداً؛ لم تُجرَ معايرة أو تحقق مستقل بمحطات محلية؛ الارتباطات وصفية وليست سببية ولا تتضمن استدلالاً سببياً أو معالجة كاملة للاعتماد المكاني/الزمني؛ WorldCover 2021 ثابت تاريخياً؛ خلايا دمشق قليلة جداً (5) لملخصات الخلايا؛ بعض منتجات governorate التاريخية لا تزال غير مرتبطة بكاتب بناء مباشر؛ المنتجات الجديدة في مساحة معزولة ولم تُرقَّ إلى outputs/reports الإنتاجي.'
r['next_step']='مراجعة علمية للمخرجات والخرائط والقيود، ثم اتخاذ قرار صريح بشأن ترقية الملفات المطلوبة فقط إلى مجلد النتائج الإنتاجي؛ إبقاء event_catalogue غير مبني ما لم توجد حاجة بحثية محددة.'
r['record_status']='PARTIALLY_REVIEWED';r['confidence']='مصادر CHIRPS/MODIS والاشتقاق والربط والتحقق العددي موثقة؛ التفسير العلمي والاعتماد النهائي والترقية الإنتاجية ما زالت قيد المراجعة.';r['last_reviewed']='2026-12-15'
with regp.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=regfields);w.writeheader();w.writerows(regs)
with linkp.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=linkfields);w.writeheader();w.writerows(links)
print('UPDATED_REGISTER groups',len(regs),'links',len(links),'added',len(new),'rebuilt_expected_paths',sorted(rebuilt))
