import json,csv,hashlib
from pathlib import Path
from datetime import datetime,timezone
import pandas as pd
root=Path('.');gid='precipitation_cross_product_validation';manifest=json.loads(Path('outputs/reports/imerg_v07b_download_manifest.json').read_text(encoding='utf-8-sig'))
# Hard verification before catalog changes.
for x in manifest['files']:
 p=root/x['path'];assert p.is_file() and p.stat().st_size==x['size_bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],x['path']
# Refresh dataset inventory row.
dp=Path('catalog/datasets.csv');ds=pd.read_csv(dp,dtype=str).fillna('');i=ds.index[ds.dataset_id=='data__external__gpm_imerg_final_v07b'][0]
folder=root/'data/external/gpm_imerg_final_v07b';datafiles=[root/x['path'] for x in manifest['files']]
ds.at[i,'provenance_status']='targeted_monthly_granules_restored_sha256_verified'
ds.at[i,'file_count']=str(len(datafiles));ds.at[i,'total_bytes']=str(sum(p.stat().st_size for p in datafiles));ds.at[i,'data_files']=';'.join(p.as_posix() for p in datafiles)
ds.to_csv(dp,index=False,encoding='utf-8-sig')
# Update source detail status/notes.
sp=Path('catalog/dataset_source_details.csv');sd=pd.read_csv(sp,dtype=str).fillna('');i=sd.index[sd.dataset_id=='data__external__gpm_imerg_final_v07b'][0]
sd.at[i,'source_details_status']='source_granules_restored_and_sha256_verified; processing_lineage_reproduction_pending'
sd.at[i,'source_notes']=sd.at[i,'source_notes']+' 15 monthly HDF5 granules restored on 2026-12-15; each file matches manifest size and SHA-256; HDF5 structure, global 0.1-degree grid, mm/hr units and time bounds opened/checked. This targeted sample is not a continuous record.'
sd.to_csv(sp,index=False,encoding='utf-8-sig')
# Replace stale folder README with current state.
readme='''# GPM IMERG Final V07B monthly sample

## الدور

NASA GPM / NSF NCAR GDEX monthly precipitation product, V07B, on its native 0.1-degree grid. This is a targeted sample used for cross-product comparison with CHIRPS, not ground truth and not a continuous climatological record.

## الجرد الحالي — 2026-12-15

- المسار: `data/external/gpm_imerg_final_v07b/`
- ملفات البيانات: **15 ملف HDF5**.
- الحجم الإجمالي للبيانات: **276,327,618 bytes** (نحو 263.5 MiB).
- التغطية: 2002-10 إلى 2003-04، و2012-12، و2018-10 إلى 2019-04.
- الشبكة: 3,600 × 1,800؛ دقة 0.1°؛ longitude/latitude.
- المتغير: `Grid/precipitation`، متوسط معدل الهطول الشهري، mm/hr؛ القيمة المفقودة -9999.9.
- كل ملف يحتوي طبقة زمنية واحدة وأبعاد المتغير `(1, 3600, 1800)`.
- كل الملفات الخمسة عشر تطابق أحجامها وبصمات SHA-256 المسجلة في `outputs/reports/imerg_v07b_download_manifest.json`.
- فُتحت ملفات HDF5 الخمسة عشر بنجاح وفُحصت بنية Grid والإحداثيات والحدود الزمنية ووحدات المتغير.

## المصدر والمنشأ

- Dataset DOI: `10.5067/GPM/IMERG/3B-MONTH/07`.
- Archive: NSF NCAR Geoscience Data Exchange (GDEX), dataset `d736000`.
- Archive DOI: `10.5065/KRNV-Y644`.
- طريقة الوصول المسجلة: Open Science Data Federation HTTPS.
- سجل المصدر: `outputs/reports/imerg_v07b_download_manifest.json` (يحتوي URLs وأحجام وبصمات SHA-256).
- مرجع الإسناد والقيود: `docs/DATA_SOURCES.md` و`docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md`.

## ما تم التحقق منه وما لم يتم

تم استعادة الملفات الخمسة عشر إلى المسارات الأصلية ومطابقة SHA-256. هذا يثبت سلامة النسخ المنزلة ومطابقتها للبيان المحفوظ، ويفحص قابلية فتح HDF5؛ لكنه لا يثبت وحده إعادة إنتاج التحليلات السابقة.

**قيد إعادة الإنتاج الحالي:** سكربت المقارنة على شبكة IMERG الأصلية `src/analyze_chirps_imerg_native_grid.py` يشير إلى مدخلات شهرية CHIRPS في `data/processed/chirps_codab_monthly/`، لكن هذا المسار/ملفات `CHIRPS_YYYY-MM.tif` غير موجودة حالياً. لا تعِد تشغيل السكربت على مجلد النتائج الإنتاجي. يلزم أولاً تحديد/إعادة بناء مدخلات CHIRPS الشهرية في مساحة عمل معزولة، ثم مطابقة المخرجات السابقة.

## قواعد التعامل

1. لا تعتبر IMERG حقيقة أرضية؛ Final V07B منتج مدمج من مصادر أقمار صناعية ومعلومات محطات.
2. لا تخلط هذا الاختيار المستهدف مع سلسلة شهرية مستمرة أو عينة عشوائية مناخية.
3. لا تحذف أو تستبدل الملفات الخام؛ تحقق من SHA-256 مقابل manifest قبل استخدامها.
4. لا تشغّل سكربتات المقارنة على `outputs/reports/` قبل تكييف مساراتها إلى مجلد معزول.
5. وثّق المعالجة، وحدود الفترات، والدقة المكانية، والإسناد والترخيص في كل منتج مشتق.

## الحالة

`source_granules_restored_sha256_verified; analysis_reproduction_pending`
'''
Path('data/external/gpm_imerg_final_v07b/README.md').write_text(readme,encoding='utf-8')
# Update group record with the new truth and remaining blocker.
rp=Path('catalog/analysis_group_register.csv');reg=pd.read_csv(rp,dtype=str).fillna('');i=reg.index[reg.group_id==gid][0]
reg.at[i,'available_data']=reg.at[i,'available_data'].replace('لكن ملفات HDF5 الخمسة عشر غير موجودة فعلياً في مساحة العمل الحالية؛ لا يوجد سوى manifest وREADME.','وقد استعيدت الملفات الخمسة عشر إلى المسارات الأصلية وتطابقت جميعها مع الحجم وSHA-256 في manifest؛ وجرى فتحها وفحص بنية HDF5.')
reg.at[i,'gaps']='تم حل نقص ملفات IMERG الخام: 15/15 HDF5 موجودة ومطابقة لبصمات manifest، وبنية الملفات سليمة. بقي قيد إعادة إنتاج مهم: السكربت src/analyze_chirps_imerg_native_grid.py يشير إلى مدخلات CHIRPS الشهرية data/processed/chirps_codab_monthly/CHIRPS_YYYY-MM.tif، لكن المجلد/الملفات غير موجودة في المشروع حالياً؛ لذلك لا يمكن إعادة تشغيل المقارنة الأصلية مباشرة حتى تُحدد/تُشتق هذه المدخلات في مساحة معزولة. بيانات MERRA-2 ما زالت 76 نقطة وليست شبكة كاملة؛ يلزم توثيق معاملات طلبات NASA POWER والإسناد. الفترات والعينات والدقات تختلف؛ IMERG Final منتج دمج أقمار/محطات وليس حقيقة أرضية، وMERRA-2 منتج شبكي/نمذجي وليس قياسات محطات. بعض روابط السكربتات مرشحة فقط وليست إثباتاً نهائياً للكاتب المباشر.'
reg.at[i,'next_step']='تحديد مصدر/طريقة بناء مدخلات CHIRPS الشهرية التي يتطلبها سكربت native-grid؛ اشتقاق عينة شهر واحد في مجلد معزول من CHIRPS daily RNL أو المصدر المعتمد، ثم مطابقة grid/units/NoData مع السجل قبل إعادة إنتاج 15 شهراً. لا تشغّل السكربت على outputs/reports ولا تنفذ تحليلاً كاملاً قبل نجاح العينة.'
reg.at[i,'confidence']='متوسط مرتفع لسلامة ملفات IMERG الخام: 15/15 SHA-256 مطابق وHDF5 مفتوح. متوسط/منخفض لإعادة إنتاج التحليل السابق حتى استعادة/اشتقاق مدخلات CHIRPS الشهرية والتحقق من lineage.'
reg.at[i,'files']=reg.at[i,'files']+';outputs/work/imerg_recovery_20261215/recovery_report.json;tools/audit/recover_imerg_manifest_files.py;tools/audit/verify_imerg_recovery_and_hdf5.py;tools/audit/inspect_all_imerg_hdf5_headers.py;tools/audit/inspect_imerg_rebuild_entrypoints.py;data/external/gpm_imerg_final_v07b/README.md'
reg.to_csv(rp,index=False,encoding='utf-8-sig')
# Update group file links: source data is now verified.
lp=Path('catalog/analysis_group_file_links.csv');links=pd.read_csv(lp,dtype=str).fillna('');mask=(links.group_id==gid)&(links.file_path=='data/external/gpm_imerg_final_v07b/')
if mask.any():
 j=links.index[mask][0];links.at[j,'relationship_status']='source_granules_restored_sha256_verified';links.at[j,'evidence_or_note']='15 monthly HDF5 granules restored; all sizes/SHA-256 match manifest; all 15 HDF5 files opened and header/grid/time metadata checked.';links.at[j,'product_class']='source_data'
# Add per-granule links and recovery artifacts.
for x in manifest['files']:
 p=x['path']
 if not ((links.group_id==gid)&(links.file_path==p)).any():
  links.loc[len(links)]={'group_id':gid,'file_role':'IMERG_monthly_source_granule','file_path':p,'relationship_status':'verified_source_granule_sha256_match','evidence_or_note':f"Restored 2026-12-15; {x['size_bytes']} bytes; SHA-256 matches manifest {x['sha256']}.",'product_class':'source_data'}
for p,role,cls in [('outputs/work/imerg_recovery_20261215/recovery_report.json','recovery_report','documentation'),('tools/audit/recover_imerg_manifest_files.py','recovery_script','reproducibility'),('tools/audit/verify_imerg_recovery_and_hdf5.py','integrity_verifier','diagnostic_qa'),('tools/audit/inspect_all_imerg_hdf5_headers.py','hdf5_header_inspector','diagnostic_qa'),('tools/audit/inspect_imerg_rebuild_entrypoints.py','rebuild_entrypoint_audit','diagnostic_qa'),('data/external/gpm_imerg_final_v07b/README.md','source_folder_readme','documentation')]:
 if not ((links.group_id==gid)&(links.file_path==p)).any():links.loc[len(links)]={'group_id':gid,'file_role':role,'file_path':p,'relationship_status':'verified_recovery_audit_artifact','evidence_or_note':'Created/updated and executed or checked during IMERG raw-data recovery on 2026-12-15.','product_class':cls}
links.to_csv(lp,index=False,encoding='utf-8-sig')
# Status log.
status=Path('docs/STATUS.md');s=status.read_text(encoding='utf-8-sig');marker='## IMERG source granule recovery (2026-12-15)'
section='''

## IMERG source granule recovery (2026-12-15)

- Restored all 15 monthly GPM IMERG Final V07B HDF5 files from the exact URLs in `outputs/reports/imerg_v07b_download_manifest.json` into `data/external/gpm_imerg_final_v07b/`.
- All 15/15 files match both recorded byte sizes and SHA-256 digests; total raw-data size is 276,327,618 bytes. All 15 HDF5 files opened successfully; each contains `Grid/precipitation` with shape `(1, 3600, 1800)`, float32, mm/hr, and expected global 0.1-degree lon/lat coordinates and monthly time bounds.
- Updated the source-folder README, `catalog/datasets.csv`, `catalog/dataset_source_details.csv`, analysis-group register and per-file links. Recovery report: `outputs/work/imerg_recovery_20261215/recovery_report.json`.
- Reproduction blocker discovered: `src/analyze_chirps_imerg_native_grid.py` expects monthly CHIRPS GeoTIFFs in `data/processed/chirps_codab_monthly/`, but that folder and its `CHIRPS_YYYY-MM.tif` inputs are absent. Do not run this script against `outputs/reports/`; first derive/locate the CHIRPS monthly inputs in an isolated work directory and test one month.
- Group status remains `PARTIALLY_REVIEWED`: raw IMERG recovery is complete, but analysis reproduction and NASA POWER request provenance remain open. No existing report outputs were overwritten or promoted.
'''
if marker not in s:status.write_text(s.rstrip()+section+'\n',encoding='utf-8')
# inventory refresh all changed files and raw granules.
ip=Path('catalog/file_inventory.csv')
with ip.open(encoding='utf-8-sig',newline='') as f:inv=list(csv.DictReader(f));fields=list(inv[0])
for p in [*datafiles,folder/'README.md',dp,sp,rp,lp,status,Path('tools/audit/recover_imerg_manifest_files.py'),Path('tools/audit/verify_imerg_recovery_and_hdf5.py'),Path('tools/audit/inspect_all_imerg_hdf5_headers.py'),Path('tools/audit/inspect_imerg_rebuild_entrypoints.py'),Path('outputs/work/imerg_recovery_20261215/recovery_report.json')]:
 rel=p.as_posix();st=p.stat();v={'path':rel,'area':rel.split('/')[0],'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};old=next((x for x in inv if x['path']==rel),None)
 if old:old.update(v)
 else:inv.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(inv)
print('UPDATED catalog/docs; IMERG_FILES',len(datafiles),'bytes',sum(p.stat().st_size for p in datafiles),'group_links',int((links.group_id==gid).sum()))
