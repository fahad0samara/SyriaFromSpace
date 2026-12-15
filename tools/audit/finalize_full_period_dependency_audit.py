from pathlib import Path
import json,hashlib, pandas as pd, numpy as np
from datetime import datetime,timezone
root=Path('.');work=root/'outputs/work/imerg_recovery_20261215';manifest=json.loads((root/'outputs/reports/imerg_v07b_download_manifest_full_period.json').read_text(encoding='utf-8-sig'))
files=manifest['files'];existing=[x for x in files if Path(x['path']).exists()];missing=[x for x in files if not Path(x['path']).exists()]
# Hash verify the present full-period manifest files; report expected vs local.
present_checks=[]
for x in existing:
 p=Path(x['path']);present_checks.append({'month':f"{x['year']:04d}-{x['month']:02d}",'size_match':p.stat().st_size==x['size_bytes'],'sha256_match':hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']})
# Full-period source CHIRPS archive currently has no raster inputs. The 15 isolated samples cover 15 manifest months.
chdir=root/'data/processed/chirps_codab_monthly';chfiles=list(chdir.glob('CHIRPS_*.tif'))
workch=work/'chirps_monthly_inputs';workfiles=list(workch.glob('CHIRPS_*.tif'))
full_months={f"{x['year']:04d}-{x['month']:02d}" for x in files};work_months={p.stem.replace('CHIRPS_','') for p in workfiles}
# Summarize full-period output files, current SHA256 and producer references.
inv=pd.read_csv(root/'catalog/file_inventory.csv',dtype=str).fillna('')
patterns=['outputs/reports/chirps_imerg_full_period_','outputs/reports/chirps_imerg_native_cell_adm1','outputs/reports/chirps_imerg_governorate_','outputs/reports/chirps_imerg_macroregion_','web/chirps-imerg-full-period','docs/CHIRPS_IMERG_FULL_PERIOD']
products=[]
for pat in patterns:
 for _,r in inv[inv.path.str.startswith(pat)].iterrows():
  p=root/r.path
  if p.is_file():products.append({'path':r.path,'bytes':p.stat().st_size,'sha256_matches_inventory':hashlib.sha256(p.read_bytes()).hexdigest()==r.sha256})
# Relevant producer lineage from reviewed script static declarations.
producers={
 'native_monthly_panel':'src/analyze_chirps_imerg_full_period_native_grid.py',
 'governorate_area_weighted':'src/analyze_chirps_imerg_full_period_governorate_area_weighted.py',
 'random_error_diagnostics':'src/analyze_chirps_imerg_full_period_diagnostics.py',
 'selection_bias':'src/analyze_chirps_imerg_full_period_selection_bias.py',
 'period_stability':'src/analyze_chirps_imerg_period_stability.py',
 'ratio_trends':'src/analyze_chirps_imerg_ratio_trends.py'}
qa={'audit_date':'2026-12-15','full_period_manifest':'outputs/reports/imerg_v07b_download_manifest_full_period.json','manifest_months':len(files),'period_start':manifest['requested_period']['start'],'period_end':manifest['requested_period']['end'],'selection_rule':manifest['requested_period']['selection_rule'],'manifest_complete_flag':manifest.get('complete'),'local_imerg_files_present':len(existing),'local_imerg_files_missing':len(missing),'missing_imerg_bytes':sum(x['size_bytes'] for x in missing),'missing_imerg_gib':round(sum(x['size_bytes'] for x in missing)/1024**3,3),'present_imerg_size_and_hash_match':all(x['size_match'] and x['sha256_match'] for x in present_checks),'present_months':[f"{x['year']:04d}-{x['month']:02d}" for x in existing],'missing_months':[f"{x['year']:04d}-{x['month']:02d}" for x in missing],'canonical_chirps_monthly_rasters_present':len(chfiles),'isolated_chirps_monthly_sample_rasters':len(workfiles),'isolated_sample_months':sorted(work_months),'isolated_sample_is_subset_of_full_period':work_months<=full_months,'full_period_outputs_found_and_hash_checked':len(products),'full_period_output_hashes_match_inventory':all(x['sha256_matches_inventory'] for x in products),'full_period_outputs':products,'confirmed_producers':producers,'reproducibility_state':'HISTORICAL_OUTPUTS_PRESENT_SOURCE_ARCHIVE_INCOMPLETE','interpretation':'Existing 168-month reports/panels are retained derived outputs, but current source availability does not permit a full 168-month rerun. The 15-month native-grid analysis was separately reproduced from restored raw IMERG and isolated CHIRPS COG inputs.'}
(work/'full_period_source_dependency_audit.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding='utf-8')
# Human-readable audit.
lines=['# تدقيق اعتماديات مقارنة CHIRPS–IMERG طويلة الفترة','', 'تاريخ الفحص: 2026-12-15','', '## النتيجة الأساسية','',f"- manifest يسجل {len(files)} شهراً من {qa['period_start']} إلى {qa['period_end']}، وفق قاعدة أشهر أكتوبر–أبريل عبر 24 موسماً.",f"- ملفات IMERG الموجودة محلياً: {len(existing)} فقط؛ المفقودة: {len(missing)}.",f"- حجم IMERG المفقود: {qa['missing_imerg_bytes']:,} بايت ({qa['missing_imerg_gib']:.3f} GiB).",f"- الملفات الـ{len(existing)} الموجودة تطابق أحجام وبصمات manifest: {qa['present_imerg_size_and_hash_match']}.",f"- ملفات CHIRPS الشهرية في المسار المعتمد `data/processed/chirps_codab_monthly/`: {len(chfiles)}.",f"- عينة CHIRPS المعزولة التي أُنشئت للمقارنة القصيرة: {len(workfiles)} شهراً فقط؛ لا تغطي الفترة الطويلة كاملة.", '', '## ملاحظة على manifest','',f"الحقل `complete={manifest.get('complete')}` لا يثبت أن ملفات 168 شهراً موجودة حالياً. الفحص الفعلي للمسارات يثبت وجود {len(existing)} ملفاً فقط. ينبغي تفسير manifest كقائمة مصادر/أشهر متوقعة، لا كإثبات تنزيل كامل في الحالة الحالية.",'','## المنتجات طويلة الفترة المحتفظ بها','',f"تم العثور على {len(products)} منتجاً/وثيقة/شكل ضمن جرد المجموعة، وجميع بصماتها تطابق `catalog/file_inventory.csv`: {all(x['sha256_matches_inventory'] for x in products)}.",'','هذه المنتجات تشمل لوحة 300,384 خلية–شهر، ملخصات 168 شهراً و24 موسماً، تحليلات المحافظات، randomError، selection bias، استقرار الفترات والاتجاهات. هي نتائج مشتقة تاريخية محفوظة وليست إعادة إنتاج حديثة من المصدر المتاح حالياً. لا نحذفها ولا نستبدلها؛ لكن يجب وسم سلسلة إعادة إنتاجها الحالية بأنها غير مكتملة المصدر.','', '## سلسلة البناء المؤكدة','',*[f'- `{k}` ← `{v}`' for k,v in producers.items()], '', '## قرار التعامل','', '1. إبقاء كل نتائج الفترة الطويلة كما هي مع بصماتها؛ لا إعادة تشغيل على مجلد الإنتاج.', '2. عدم الادعاء بإعادة إنتاج 168 شهراً حالياً.', '3. عند استعادة السلسلة الطويلة، يلزم توفير 153 ملف IMERG المفقود (نحو 2.84 GiB) و168 ملف CHIRPS شهرياً في مساحة عمل معزولة، ثم مطابقة المخرجات قبل أي ترقية.', '4. لا نعيد بناء كل ملفات IMERG الآن تلقائياً؛ حجم الاستعادة كبير ويحتاج قراراً منفصلاً.', '', '## الفرق عن المقارنة القصيرة','', 'المقارنة القصيرة ذات 15 شهراً مستقلة عن هذا القيد: استعيدت ملفات IMERG الـ15، وأُنشئت مدخلات CHIRPS الشهرية في مجلد معزول، وأُعيد إنتاج لوحة native-grid ذات 26,820 صفاً بمطابقة تامة. لا يثبت ذلك إعادة إنتاج نتائج الفترة الطويلة.','']
(work/'FULL_PERIOD_SOURCE_DEPENDENCY_AUDIT_AR.md').write_text('\n'.join(lines),encoding='utf-8')
# Update full-period report caveat with present-state snapshot (do not alter historical numeric results).
for fn in ['docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md','docs/CHIRPS_IMERG_FULL_PERIOD_GOVERNORATE_AREA_WEIGHTED.md']:
 p=root/fn;s=p.read_text(encoding='utf-8-sig');tag='## Current local source availability (audit 2026-12-15)'
 if tag not in s:
  s += '\n\n'+tag+'\n\nThe historical 168-month results and their inventory hashes are retained. A fresh filesystem audit on 2026-12-15 found only 15 of the 168 IMERG HDF5 files listed in the full-period manifest; 153 files (about 2.84 GiB) are absent. The canonical `data/processed/chirps_codab_monthly/` folder currently contains no monthly GeoTIFF inputs. Therefore the 168-month products below are preserved historical derived outputs, not a full-period rerun reproduced from the source files currently present. Do not rerun this pipeline against production outputs until all source months are restored in an isolated workspace and outputs are compared. The separate 15-month native-grid reproduction does not validate the full-period series. See `outputs/work/imerg_recovery_20261215/FULL_PERIOD_SOURCE_DEPENDENCY_AUDIT_AR.md`.\n'
  p.write_text(s,encoding='utf-8')
# Update README to distinguish 15 month source sample vs separate 168-month manifest.
p=root/'data/external/gpm_imerg_final_v07b/README.md';s=p.read_text(encoding='utf-8-sig')
tag='## تدقيق منفصل لحزمة المقارنة طويلة الفترة — 2026-12-15'
if tag not in s:
 s += '\n\n'+tag+'\n\nيوجد manifest منفصل `outputs/reports/imerg_v07b_download_manifest_full_period.json` يسجل 168 شهراً بين 2001-10 و2025-04 (أشهر أكتوبر–أبريل فقط). الفحص الفعلي للمسارات وجد 15 ملفاً موجوداً فقط و153 ملفاً مفقوداً بإجمالي 2,836,064,201 بايت (نحو 2.64 GiB؛ 2.84 GB عشرياً). الملفات الـ15 الموجودة تطابق manifest، لكنها عينة الأشهر المختارة وليست سلسلة كاملة. كما أن `data/processed/chirps_codab_monthly/` لا يحتوي حالياً على أي GeoTIFF شهري؛ ملفات CHIRPS الخمسة عشر في مجلد العمل المعزول تخص المقارنة القصيرة فقط. لذلك لا يمكن حالياً إعادة إنتاج نتائج 168 شهراً من الملفات المصدر الموجودة. راجع `outputs/work/imerg_recovery_20261215/FULL_PERIOD_SOURCE_DEPENDENCY_AUDIT_AR.md`. لا يُفسر حقل `complete=true` في manifest كإثبات للوجود المحلي؛ تحقق من كل مسار وبصمة قبل التشغيل.\n'
 p.write_text(s,encoding='utf-8')
# Update group register with the distinct full-period gap.
rp=root/'catalog/analysis_group_register.csv';reg=pd.read_csv(rp,dtype=str).fillna('');i=reg.index[reg.group_id=='precipitation_cross_product_validation'][0]
reg.at[i,'available_data']=reg.at[i,'available_data']+' حزمة IMERG طويلة الفترة في manifest: 168 شهراً (2001-10 إلى 2025-04؛ أكتوبر–أبريل)، لكن الموجود محلياً 15 فقط و153 مفقود (2.836 GB). مجلد CHIRPS الشهري المعتمد فارغ حالياً؛ عينة CHIRPS ذات 15 شهراً في مساحة العمل المعزولة لا تغطي السلسلة الطويلة.'
reg.at[i,'completed_analysis']=reg.at[i,'completed_analysis']+' كما تم تدقيق اعتماديات نتائج 168 شهراً التاريخية: 300,384 خلية-شهر وملخصات 24 موسماً موجودة وبصماتها في inventory مطابقة، لكن لا يمكن إعادة إنتاجها حالياً من المصادر المحلية بسبب فقد 153 ملف IMERG وعدم وجود رسترات CHIRPS الشهرية الـ168 في المسار المعتمد.'
reg.at[i,'gaps']='المقارنة القصيرة 15 شهراً: ملفات IMERG مستعادة وبصماتها مطابقة، وتحليل native-grid أُعيد إنتاجه بمطابقة تاريخية. المقارنة الطويلة 168 شهراً: manifest يسجل 168 ملفاً لكن 153 ملف IMERG مفقود (2,836,064,201 bytes؛ نحو 2.64 GiB/2.84 GB عشرياً)؛ 15 الموجودة هي عينة الأشهر المختارة. مسار CHIRPS الشهري المعتمد فارغ (0 GeoTIFF)؛ عينة 15 شهراً في outputs/work لا تكفي. النتائج الطويلة المحفوظة تطابق inventory لكنها غير قابلة لإعادة الإنتاج من المصادر الحالية. بقية 180 منتجاً تحتاج lineage فردي؛ NASA POWER/MERRA-2 76 نقطة وليست شبكة كاملة، ومعاملات الطلب تحتاج توثيقاً.'
reg.at[i,'next_step']='لا تنزّل 153 ملف IMERG ولا 168 ملف CHIRPS تلقائياً قبل تقدير حجم/زمن الاستعادة وموافقة منفصلة. تابع الآن مراجعة المنتجات الـ180 الموجودة بحسب مجموعات المخرجات والاختبارات والـbuilders؛ افصل منتجات 15 شهراً المعاد إنتاجها عن منتجات 168 شهراً التاريخية غير القابلة حالياً لإعادة الإنتاج.'
reg.at[i,'confidence']='مرتفع لسلامة ملفات IMERG القصيرة الـ15 وإعادة إنتاج native-grid؛ مرتفع لوجود فجوة المصدر الطويلة (15/168 IMERG و0 CHIRPS monthly في المسار المعتمد) ولتطابق بصمات المنتجات الطويلة المحفوظة مع inventory. لا توجد إعادة إنتاج مستقلة حالية لنتائج 168 شهراً.'
reg.at[i,'files']=reg.at[i,'files']+';outputs/work/imerg_recovery_20261215/full_period_source_dependency_audit.json;outputs/work/imerg_recovery_20261215/FULL_PERIOD_SOURCE_DEPENDENCY_AUDIT_AR.md;tools/audit/review_imerg_full_period_dependencies.py;tools/audit/audit_full_period_imerg_products.py;tools/audit/map_imerg_merra_lineage.py'
reg.to_csv(rp,index=False,encoding='utf-8-sig')
# Add catalog links.
lp=root/'catalog/analysis_group_file_links.csv';links=pd.read_csv(lp,dtype=str).fillna('');gid='precipitation_cross_product_validation'
for f,role,status,note,cls in [(work/'full_period_source_dependency_audit.json','full_period_source_dependency_audit','verified_filesystem_audit','Manifest has 168 months; only 15 IMERG HDF5 files present, 153 missing; canonical CHIRPS monthly GeoTIFF folder empty.','diagnostic_qa'),(work/'FULL_PERIOD_SOURCE_DEPENDENCY_AUDIT_AR.md','full_period_source_dependency_audit_note','verified_filesystem_audit','Documents why 168-month historical outputs are not currently reproducible.','documentation'),(root/'tools/audit/review_imerg_full_period_dependencies.py','full_period_dependency_audit_script','executed','Inspects full-period manifest, actual source availability and producer dependencies.','reproducibility'),(root/'tools/audit/audit_full_period_imerg_products.py','full_period_product_integrity_audit','executed','Checks retained full-period outputs against file inventory.','diagnostic_qa'),(root/'tools/audit/map_imerg_merra_lineage.py','builder_lineage_map','executed_static_review','Maps candidate scripts to input/output references; static evidence only.','builder_reference')]:
 rel=f.as_posix()
 if not ((links.group_id==gid)&(links.file_path==rel)).any():links.loc[len(links)]={'group_id':gid,'file_role':role,'file_path':rel,'relationship_status':status,'evidence_or_note':note,'product_class':cls}
links.to_csv(lp,index=False,encoding='utf-8-sig')
# Inventory update all touched files and audit outputs.
ip=root/'catalog/file_inventory.csv'
import csv
with ip.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f));fields=list(rows[0])
extra=[work/'full_period_source_dependency_audit.json',work/'FULL_PERIOD_SOURCE_DEPENDENCY_AUDIT_AR.md',root/'data/external/gpm_imerg_final_v07b/README.md',root/'docs/CHIRPS_IMERG_FULL_PERIOD_NATIVE_GRID.md',root/'docs/CHIRPS_IMERG_FULL_PERIOD_GOVERNORATE_AREA_WEIGHTED.md',rp,lp,root/'tools/audit/review_imerg_full_period_dependencies.py',root/'tools/audit/audit_full_period_imerg_products.py',root/'tools/audit/map_imerg_merra_lineage.py']
for q in extra:
 if not q.is_file():continue
 st=q.stat();rel=q.as_posix();v={'path':rel,'area':rel.split('/')[0],'folder':q.parent.as_posix(),'name':q.name,'extension':q.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(q.read_bytes()).hexdigest()};x=next((x for x in rows if x['path']==rel),None)
 if x:x.update(v)
 else:rows.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print(json.dumps({'imerg_expected':len(files),'imerg_present':len(existing),'imerg_missing':len(missing),'imerg_missing_bytes':qa['missing_imerg_bytes'],'chirps_canonical_monthly':len(chfiles),'chirps_isolated_sample':len(workfiles),'historical_outputs':len(products),'historical_output_hashes_ok':all(x['sha256_matches_inventory'] for x in products)},ensure_ascii=False))
