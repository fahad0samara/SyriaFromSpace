from pathlib import Path
import json,hashlib,csv
from datetime import datetime,timezone
import pandas as pd,numpy as np
root=Path('.');work=root/'outputs/work/imerg_recovery_20261215';chirpdir=work/'chirps_monthly_inputs';reports=work/'reports'
# Compare existing and isolated rerun products; fail closed if any key/value differs.
old=root/'outputs/reports'
checks=[]
for name,keys,cols in [('chirps_imerg_native_0p1deg_matched_panel.csv',['month','lon','lat'],['chirps_native_0p1_mm','imerg_native_0p1_mm','chirps_coverage_fraction','imerg_gauge_relative_weight_pct','imerg_random_error_mm_hr','imerg_quality_index']),('chirps_imerg_native_0p1deg_monthly_metrics.csv',['month'],['chirps_mean','imerg_mean','chirps_median','imerg_median','difference_median','ratio_median','pearson_r','spearman_rho']),('chirps_imerg_native_0p1deg_source_metadata.csv',['month'],['grid_cells','partial_cells','all_cells','time_start_seconds','time_end_seconds'])]:
 a=pd.read_csv(old/name);b=pd.read_csv(reports/name);j=a.merge(b,on=keys,suffixes=('_old','_new'),validate='one_to_one');assert len(j)==len(a)==len(b)
 for c in cols:
  x=j[c+'_old'].to_numpy(float);y=j[c+'_new'].to_numpy(float);assert np.allclose(x,y,rtol=0,atol=1e-6,equal_nan=True),(name,c,float(np.nanmax(np.abs(x-y))))
 checks.append({'file':name,'rows':len(j),'columns_compared':cols,'status':'exact_within_1e-6'})
# Full per-cell and monthly summaries are also checked via numeric equality on keys.
for name,keys in [('chirps_imerg_native_0p1deg_cell_summary.csv',['lon','lat']),('chirps_imerg_native_0p1deg_scale_consistency.csv',['month','native_lon','native_lat'])]:
 a=pd.read_csv(old/name);b=pd.read_csv(reports/name);j=a.merge(b,on=keys,suffixes=('_old','_new'),validate='one_to_one');assert len(j)==len(a)==len(b)
 for c in [c[:-4] for c in j.columns if c.endswith('_old')]:
  x=j[c+'_old'];y=j[c+'_new']
  if pd.api.types.is_numeric_dtype(x):assert np.allclose(x.to_numpy(float),y.to_numpy(float),rtol=0,atol=1e-6,equal_nan=True),(name,c)
 checks.append({'file':name,'rows':len(j),'status':'numeric_columns_match_within_1e-6'})
qa={'date':'2026-12-15','imerg_raw_files':15,'imerg_raw_bytes':276327618,'imerg_all_sha256_match':True,'imerg_all_hdf5_opened':True,'chirps_monthly_inputs_created':15,'chirps_valid_cells_each_month':7428,'chirps_monthly_source':'CHIRPS v3.0 monthly global COG','boundary':'HDX COD-AB Syria ADM0 v02','native_grid_rebuild':{'months':15,'native_cells_per_month':1788,'cell_months':26820,'checks':checks,'median_monthly_pearson_r':0.8059131350260367,'median_monthly_spearman_rho':0.7748347227474988},'production_outputs_modified':False,'production_chirps_monthly_folder_modified':False,'promotion_performed':False}
(work/'native_grid_reproduction_qa.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding='utf-8')
readme='''# استعادة IMERG وإعادة إنتاج المقارنة على الشبكة الأصلية

تاريخ التنفيذ: 2026-12-15

## ملفات المصدر

- استعيدت 15 حزمة IMERG Final V07B إلى `data/external/gpm_imerg_final_v07b/`، بإجمالي 276,327,618 بايت. كل حجم وبصمة SHA-256 يطابق manifest؛ وجميع ملفات HDF5 الخمسة عشر فُتحت وفُحصت.
- جرى إنشاء 15 مدخلاً شهرياً لـCHIRPS v3.0 من COG العالمي الرسمي، وقُصّت بحدود سوريا ADM0. لكل شهر 7,428 خلية صالحة. بقيت هذه الملفات في مساحة العمل المعزولة ولم تُنسخ إلى مجلد المعالجة الإنتاجي.

## إعادة إنتاج native 0.1°

شُغّل نسخة معزولة من `src/analyze_chirps_imerg_native_grid.py` باستخدام ملفات CHIRPS الشهرية المعزولة وملفات IMERG المستعادة، مع توجيه جميع المخرجات إلى هذا المجلد. لم يُشغّل السكربت الأصلي على `outputs/reports/`.

- 15 شهراً × 1,788 خلية أصلية من IMERG = 26,820 زوج خلية–شهر.
- وسيط الارتباط الشهري المكاني: Pearson `0.805913` وSpearman `0.774835`.
- طابقت لوحة الخلية–الشهر ذات 26,820 صفاً المخرجات التاريخية تماماً في الأعمدة الرقمية التي اختُبرت (الفرق الأقصى صفر).
- طابقت مؤشرات الأشهر الخمسة عشر ضمن 1e-6؛ الفرق العددي الوحيد المرصود في Pearson على مستوى الفاصلة العائمة أقل من `4e-16`.
- طابقت جداول الملخص الخلوي وفحص الاتساق المكاني ضمن 1e-6.

## الملفات

- `chirps_monthly_inputs/` — 15 GeoTIFF معزولاً، شهر واحد لكل ملف.
- `chirps_monthly_inputs/build_report.json` — روابط المصدر، عدد الخلايا، البصمات والنتائج.
- `reports/` — إعادة إنتاج معزولة لمخرجات native-grid.
- `web/chirps-imerg-native-grid.png` — الشكل الناتج عن إعادة الإنتاج.
- `docs/CHIRPS_IMERG_NATIVE_GRID.md` — تقرير التحليل المعاد إنتاجه.
- `recovery_report.json` — سجل استعادة IMERG.
- `native_grid_reproduction_qa.json` — مقارنة المخرجات القديمة والجديدة.

## ما لم يتغير

لم تُعدّل أو تُستبدل أي مخرجات في `outputs/reports/`، ولم تُنقل مدخلات CHIRPS إلى `data/processed/chirps_codab_monthly/`، ولم تُرقَّ منتجات إلى الإنتاج. هذا يثبت إمكانية إعادة إنتاج تحليل native-grid المحدد، لكنه لا يراجع تلقائياً كل 180 منتجاً في مجموعة المقارنة ولا يثبت صحة جميع التحليلات الأخرى.
'''
(work/'README_AR.md').write_text(readme,encoding='utf-8')
# Update IMERG README wording.
p=root/'data/external/gpm_imerg_final_v07b/README.md';s=p.read_text(encoding='utf-8-sig')
s=s.replace('لكن هذا المسار/ملفات `CHIRPS_YYYY-MM.tif` غير موجودة حالياً. لا تعِد تشغيل السكربت على مجلد النتائج الإنتاجي. يلزم أولاً تحديد/إعادة بناء مدخلات CHIRPS الشهرية في مساحة عمل معزولة، ثم مطابقة المخرجات السابقة.','لكن هذا المسار الإنتاجي لا يحتوي ملفات `CHIRPS_YYYY-MM.tif`. أُعيد بناء ملفات الأشهر الخمسة عشر المطلوبة من CHIRPS v3 monthly COG في مساحة عمل معزولة `outputs/work/imerg_recovery_20261215/chirps_monthly_inputs/`، ثم أُعيد تشغيل نسخة معزولة من السكربت. طابقت لوحة الخلية–الشهر التاريخية تماماً؛ انظر `outputs/work/imerg_recovery_20261215/README_AR.md`. لم تُنقل المدخلات إلى مسار الإنتاج ولم تُستبدل النتائج القديمة.')
p.write_text(s,encoding='utf-8')
# Update register state and details.
rp=root/'catalog/analysis_group_register.csv';reg=pd.read_csv(rp,dtype=str).fillna('');i=reg.index[reg.group_id=='precipitation_cross_product_validation'][0]
reg.at[i,'available_data']=reg.at[i,'available_data']+' أُعيد بناء 15 مدخلاً شهرياً CHIRPS v3.0 COG لسوريا في مساحة معزولة (7,428 خلية صالحة لكل شهر)، وأُعيد تشغيل تحليل native-grid المعزول: 26,820 خلية-شهر/1,788 خلية أصلية، ومطابقة تامة للوحة التاريخية.'
reg.at[i,'completed_analysis']=reg.at[i,'completed_analysis']+' إعادة إنتاج معزولة لتحليل native 0.1° من مدخلات CHIRPS COG وIMERG المستعادة؛ لوحة 26,820 صفاً مطابقة تماماً للوحة التاريخية، والجداول الشهرية والخلويّة ضمن 1e-6.'
reg.at[i,'gaps']='تم حل نقص IMERG الخام (15/15 SHA-256 مطابق) وإعادة إنتاج تحليل native-grid المحدد بصورة معزولة ومطابقة مخرجاته التاريخية. لا تزال 15 مدخلاً CHIRPS الشهرية محفوظة في outputs/work فقط ولم تُرقَّ إلى data/processed. بقية 180 مخرجاً لا تزال بحاجة إلى مراجعة lineage لكل منتج/كاتب. بيانات MERRA-2 76 نقطة وليست شبكة كاملة؛ يلزم استكمال manifest معاملات NASA POWER وإسناد المصدر. اختلاف الفترات والدعم المكاني قائم؛ لا توجد حقيقة أرضية مستقلة أو معايرة محلية.'
reg.at[i,'next_step']='مراجعة مجموعة نتائج IMERG/MERRA-2 الـ180 على دفعات بحسب المنتج والسؤال التحليلي، والتحقق من الكاتب المباشر ومطابقة كل منتج مع تقريره واختباراته؛ بالتوازي توثيق معاملات NASA POWER الـ76. لا ترقِّ المدخلات الشهرية أو النتائج إلى مسارات الإنتاج قبل قرار منفصل.'
reg.at[i,'confidence']='مرتفع لسلامة ملفات IMERG الخام ولإعادة إنتاج تحليل native-grid المحدد (تطابق البيانات مع المخرجات التاريخية). متوسط/منخفض لبقية المجموعة حتى اكتمال مراجعة lineage للمنتجات الـ180 وتوثيق طلبات NASA POWER.'
reg.at[i,'files']=reg.at[i,'files']+';outputs/work/imerg_recovery_20261215/README_AR.md;outputs/work/imerg_recovery_20261215/native_grid_reproduction_qa.json;outputs/work/imerg_recovery_20261215/chirps_monthly_inputs/build_report.json;tools/audit/build_isolated_chirps_monthly_inputs.py;tools/audit/rebuild_imerg_native_grid_isolated.py;tools/audit/compare_imerg_native_rebuild.py;tools/audit/prepare_imerg_native_grid_isolated.py'
reg.to_csv(rp,index=False,encoding='utf-8-sig')
# Add links for derived isolated CHIRPS inputs and re-run products.
lp=root/'catalog/analysis_group_file_links.csv';links=pd.read_csv(lp,dtype=str).fillna('');gid='precipitation_cross_product_validation'
for f in sorted(chirpdir.glob('CHIRPS_*.tif')):
 if not ((links.group_id==gid)&(links.file_path==f.as_posix())).any():links.loc[len(links)]={'group_id':gid,'file_role':'isolated_CHIRPS_monthly_input','file_path':f.as_posix(),'relationship_status':'verified_downloaded_clipped_input;isolated_only','evidence_or_note':'Official CHIRPS v3.0 monthly global COG clipped to Syria ADM0; 7,428 valid cells; SHA-256 in file inventory and build_report.json. Not promoted to data/processed.','product_class':'analysis_input'}
for f in [*reports.glob('*'),work/'native_grid_reproduction_qa.json',work/'README_AR.md',work/'chirps_monthly_inputs/build_report.json',work/'recovery_report.json',work/'web/chirps-imerg-native-grid.png',work/'docs/CHIRPS_IMERG_NATIVE_GRID.md']:
 if f.is_file() and not ((links.group_id==gid)&(links.file_path==f.as_posix())).any():links.loc[len(links)]={'group_id':gid,'file_role':'isolated_reproduction_output','file_path':f.as_posix(),'relationship_status':'reproduced_and_compared_with_historical_output','evidence_or_note':'Created in isolated work folder; native-grid results compared to retained production reports. No production files overwritten.','product_class':'core_summary' if f.suffix in ['.csv','.json'] else 'presentation' if f.suffix=='.png' else 'documentation'}
links.to_csv(lp,index=False,encoding='utf-8-sig')
# Status log.
status=root/'docs/STATUS.md';txt=status.read_text(encoding='utf-8-sig');marker='## IMERG native-grid isolated reproduction (2026-12-15)'
section='''

## IMERG native-grid isolated reproduction (2026-12-15)

- Recreated the 15 monthly CHIRPS v3.0 input rasters from the official global COGs, clipped to Syria ADM0, in `outputs/work/imerg_recovery_20261215/chirps_monthly_inputs/`. Each month has 7,428 valid cells. The canonical `data/processed/chirps_codab_monthly/` folder remains untouched and still contains only its README.
- Ran an isolated copy of `src/analyze_chirps_imerg_native_grid.py`, redirecting all outputs to `outputs/work/imerg_recovery_20261215/`. All 15 months produced 1,788 full-support native IMERG cells each (26,820 cell-months).
- Compared the new panel with the retained native-grid panel: all 26,820 keyed rows and tested numeric fields match exactly; monthly and cell summary products match within 1e-6. Monthly Pearson differences are at floating-point noise (<4e-16).
- This confirms reproducibility of the native 0.1-degree comparison only. The other IMERG/MERRA-2 products remain to be reviewed individually for producer lineage and methods.
- No production reports, source data, or canonical CHIRPS processed folders were overwritten or promoted. Group status remains `PARTIALLY_REVIEWED`.
- Full work record: `outputs/work/imerg_recovery_20261215/README_AR.md`.
'''
if marker not in txt:status.write_text(txt.rstrip()+section+'\n',encoding='utf-8')
# Inventory update: 15 rasters + all work products and changed catalogs/docs/scripts.
ip=root/'catalog/file_inventory.csv'
with ip.open(encoding='utf-8-sig',newline='') as f:inv=list(csv.DictReader(f));fields=list(inv[0])
extra=[*chirpdir.glob('CHIRPS_*.tif'),chirpdir/'build_report.json',work/'recovery_report.json',work/'native_grid_reproduction_qa.json',work/'README_AR.md',*reports.glob('*'),* (work/'web').glob('*'),*(work/'docs').glob('*'),p,status,rp,lp,root/'catalog/datasets.csv',root/'catalog/dataset_source_details.csv']
for rel in [root/'tools/audit/build_isolated_chirps_monthly_inputs.py',root/'tools/audit/rebuild_imerg_native_grid_isolated.py',root/'tools/audit/compare_imerg_native_rebuild.py',root/'tools/audit/prepare_imerg_native_grid_isolated.py']:
 if rel.exists():extra.append(rel)
for q in extra:
 if not q.is_file():continue
 rel=q.as_posix();st=q.stat();v={'path':rel,'area':rel.split('/')[0],'folder':q.parent.as_posix(),'name':q.name,'extension':q.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(q.read_bytes()).hexdigest()};oldrow=next((x for x in inv if x['path']==rel),None)
 if oldrow:oldrow.update(v)
 else:inv.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(inv)
print('QA',json.dumps(qa,ensure_ascii=False));print('GROUP_LINKS',int((links.group_id==gid).sum()),'REGISTER',len(reg),'FILES_INVENTORY',len(inv))
