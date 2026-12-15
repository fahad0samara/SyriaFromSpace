from pathlib import Path
import pandas as pd, json, hashlib, re, csv, collections
from datetime import datetime,timezone
root=Path('.'); gid='precipitation_cross_product_validation';work=root/'outputs/work/imerg_recovery_20261215'
# Files registered to the group, with actual paths.
links=pd.read_csv(root/'catalog/analysis_group_file_links.csv',dtype=str).fillna('');g=links[links.group_id==gid]
prods=[]
for _,r in g.iterrows():
 p=root/r.file_path
 if p.is_file() and p.suffix.lower() in ['.csv','.json','.png','.gz'] and str(r.file_path).startswith(('outputs/reports/','outputs/figures/','web/')):
  if p not in prods:prods.append(p)
# restrict named comparison product family plus derived visual files
prods=[p for p in prods if any(k in p.name.lower() for k in ['chirps_imerg','chirps_merra2','nasa_power_merra2'])]
# scan Python code for actual write calls and read calls mentioning the exact basename
scripts=[p for base in [root/'src',root/'tools'] for p in base.rglob('*.py') if '.venv' not in p.parts]
rows=[]
for p in sorted(prods):
 name=p.name; writers=[]; readers=[]; other_refs=[]
 for sp in scripts:
  try:lines=sp.read_text(encoding='utf-8-sig',errors='replace').splitlines()
  except:continue
  for n,line in enumerate(lines,1):
   if name not in line:continue
   low=line.lower()
   if any(tok in low for tok in ['to_csv','to_json','savefig','write_text','write_bytes','to_file','open(','replace(']):writers.append(f'{sp.as_posix()}:{n}')
   elif any(tok in low for tok in ['read_csv','read_json','read_excel','open_dataset','rasterio.open','h5py.file','json.loads']):readers.append(f'{sp.as_posix()}:{n}')
   else:other_refs.append(f'{sp.as_posix()}:{n}')
 # Writer evidence must be the exact basename on a write-like line; candidates still need runtime/branch verification.
 if len(writers)==1: status='single_explicit_write_call_candidate'
 elif len(writers)>1: status='multiple_explicit_write_call_candidates'
 else: status='no_explicit_writer_found'
 rows.append({'product_path':p.as_posix(),'product_name':name,'product_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'writer_status':status,'explicit_writer_candidates':';'.join(writers),'reader_references':';'.join(readers),'other_references':';'.join(other_refs),'writer_candidate_count':len(writers),'reader_reference_count':len(readers),'interpretation':'Static exact-filename write reference only; confirm execution history/runtime conditions before declaring provenance.'})
lineage=pd.DataFrame(rows)
# Add manually confirmed direct writers from source inspection, based on actual .to_csv/savefig calls.
confirmed={
 'nasa_power_merra2_monthly_syria_grid.csv':'src/download_nasa_power_merra2_syria_grid.py',
 'chirps_nasa_power_merra2_point_month_comparison.csv':'src/compare_chirps_nasa_power_merra2_monthly.py',
 'chirps_nasa_power_merra2_monthly_group_summary.csv':'src/compare_chirps_nasa_power_merra2_monthly.py',
 'chirps_merra2_wet_season_point_totals.csv':'src/analyze_chirps_nasa_power_merra2_seasonal.py',
 'chirps_merra2_wet_season_metrics.csv':'src/analyze_chirps_nasa_power_merra2_seasonal.py',
 'chirps_merra2_location_median_by_elevation.csv':'src/analyze_chirps_merra2_elevation_association.py',
 'chirps_merra2_elevation_quartile_summary.csv':'src/analyze_chirps_merra2_elevation_association.py',
 'chirps_merra2_elevation_seasonal_association.csv':'src/analyze_chirps_merra2_elevation_association.py',
 'chirps_merra2_elevation_association_summary.csv':'src/analyze_chirps_merra2_elevation_association.py',
 'chirps_merra2_point_season_terrain_panel.csv':'src/analyze_terrain_precipitation_associations.py',
 'chirps_merra2_terrain_association_summary.csv':'src/analyze_terrain_precipitation_associations.py',
 'chirps_merra2_terrain_seasonal_associations.csv':'src/analyze_terrain_precipitation_associations.py',
 'chirps_merra2_terrain_seasonal_association_summary.csv':'src/analyze_terrain_precipitation_associations.py',
 'chirps_merra2_terrain_spatial_block_bootstrap.csv':'src/analyze_terrain_spatial_block_bootstrap.py',
 'chirps_nasa_power_merra2_monthly_metrics.csv':'src/analyze_chirps_nasa_power_merra2_temporal_robustness.py',
 'chirps_nasa_power_merra2_point_climatology.csv':'src/analyze_chirps_nasa_power_merra2_temporal_robustness.py',
 'chirps_imerg_merra2_three_product_monthly_metrics.csv':'src/analyze_chirps_imerg_merra2_three_product_consensus.py',
 'chirps_imerg_merra2_three_product_point_month.csv':'src/analyze_chirps_imerg_merra2_three_product_consensus.py',
 'chirps_imerg_merra2_three_product_location_summary.csv':'src/analyze_chirps_imerg_merra2_three_product_consensus.py',
 'chirps_imerg_merra2_three_product_value_summary.csv':'src/analyze_chirps_imerg_merra2_three_product_consensus.py',
 'chirps_imerg_merra2_imerg_interpolation_sensitivity.csv':'src/analyze_imerg_interpolation_sensitivity.py',
 'chirps_imerg_merra2_imerg_interpolation_sensitivity_summary.csv':'src/analyze_imerg_interpolation_sensitivity.py',
}
for i,r in lineage.iterrows():
 if r.product_name in confirmed:
  lineage.at[i,'writer_status']='source_code_write_call_confirmed'
  lineage.at[i,'explicit_writer_candidates']=confirmed[r.product_name]
  lineage.at[i,'writer_candidate_count']=1
# Validate 76 API responses and output panel cardinality.
cache=root/'data/external/nasa_power_merra2_monthly_syria';jfiles=sorted(cache.glob('*.json'));jqa=[]
for f in jfiles:
 j=json.loads(f.read_text(encoding='utf-8-sig'));h=j.get('header',{});par=j.get('properties',{}).get('parameter',{});vals=par.get('PRECTOTCORR',{})
 jqa.append({'file':f.name,'months':len(vals),'parameter':list(par),'source':h.get('sources'),'start':h.get('start'),'end':h.get('end'),'api_version':h.get('api',{}).get('version'),'fill_value':h.get('fill_value'),'monthly_records_300':sum(1 for k in vals if len(k)==6 and k[4:6].isdigit() and 1<=int(k[4:6])<=12)==300,'annual_records_25':sum(1 for k in vals if len(k)==6 and k[4:]=='13')==25,'all_months_300':sum(1 for k in vals if len(k)==6 and k[4:6].isdigit() and 1<=int(k[4:6])<=12)==300 and sum(1 for k in vals if len(k)==6 and k[4:]=='13')==25})
assert len(jfiles)==76 and all(x['all_months_300'] and x['parameter']==['PRECTOTCORR'] and x['source']==['MERRA2'] for x in jqa)
power=pd.read_csv(root/'outputs/reports/nasa_power_merra2_monthly_syria_grid.csv');point=pd.read_csv(root/'outputs/reports/chirps_nasa_power_merra2_point_month_comparison.csv')
assert len(power)==76*300 and power[['lon','lat']].drop_duplicates().shape[0]==76 and power.month.nunique()==300
assert len(point)==76*168 and point[['lon','lat']].drop_duplicates().shape[0]==76 and point.month.nunique()==168
assert set(point.month.str[5:7].unique())=={'01','02','03','04','10','11','12'}
# Build source-to-product summary
qa={'audit_date':'2026-12-15','group_id':gid,'product_outputs_reviewed':len(lineage),'writer_status_counts':lineage.writer_status.value_counts().to_dict(),'power_api_json_count':len(jfiles),'power_api_json_total_bytes':sum(x.stat().st_size for x in jfiles),'power_json_all_300_months_plus_25_annual_keys':all(x['all_months_300'] for x in jqa),'power_source_and_parameter_verified':all(x['source']==['MERRA2'] and x['parameter']==['PRECTOTCORR'] for x in jqa),'power_full_calendar_panel_rows':len(power),'power_full_calendar_months':power.month.nunique(),'power_locations':power[['lon','lat']].drop_duplicates().shape[0],'paired_oct_apr_panel_rows':len(point),'paired_oct_apr_months':point.month.nunique(),'paired_locations':point[['lon','lat']].drop_duplicates().shape[0],'paired_panel_month_set':'October-April only','interpretation':'NASA POWER monthly/point API responses for MERRA-2 PRECTOTCORR, 76 locations, not native gridded MERRA-2 data and not ground stations. API monthly mean mm/day converted to monthly accumulation using calendar month days.'}
(work/'power_merra2_source_chain_qa.json').write_text(json.dumps({'summary':qa,'responses':jqa},indent=2,ensure_ascii=False),encoding='utf-8')
lineage.to_csv(work/'precipitation_product_lineage.csv',index=False,encoding='utf-8-sig')
# concise readable note
lines=['# مراجعة سلسلة منتجات المقارنة — 2026-12-15','',f"تمت مراجعة {len(lineage)} منتجاً فعلياً مرتبطاً بالمجموعة الثانية.",'','## توزيع حالة كاتب المنتج','']
for k,v in qa['writer_status_counts'].items():lines.append(f'- {k}: {v}')
lines += ['', '## سلسلة NASA POWER / MERRA-2 المؤكدة','', '- سكربت التنزيل: `src/download_nasa_power_merra2_syria_grid.py`؛ يستعلم نقطة/شهر من NASA POWER API، متغير PRECTOTCORR، المصدر MERRA2.', '- المصدر الخام: 76 JSON في `data/external/nasa_power_merra2_monthly_syria/`؛ كل ملف يحمل 300 شهراً تقويمياً (2001-01 إلى 2025-12) و25 قيمة سنوية إضافية بصيغة YYYY13؛ استبعدها سكربت التجميع لأنها ليست أشهراً. والـheader يذكر MERRA2 وAPI v2.10.1.', '- المنتج `nasa_power_merra2_monthly_syria_grid.csv`: 22,800 صف = 76 نقطة × 300 شهر. الاسم grid مضلل قليلاً: هذه نقاط منتظمة متباعدة 0.5° وليست كامل شبكة MERRA-2 الأصلية.', '- التحويل: PRECTOTCORR بوحدة mm/day كمتوسط شهري، ضرب في عدد أيام الشهر للحصول على mm/month.', '- المقارنة مع CHIRPS: `src/compare_chirps_nasa_power_merra2_monthly.py` ينتج 12,768 صفاً = 76 نقطة × 168 شهراً؛ الأشهر المتاحة أكتوبر–أبريل فقط، 24 موسم مطري.', '- `src/analyze_chirps_nasa_power_merra2_seasonal.py` يجمع 7 أشهر لكل موسم إلى 1,824 point-seasons و24 ملخص موسم.', '- `src/analyze_chirps_nasa_power_merra2_temporal_robustness.py` يبني المؤشرات الشهرية والمناخية النقطية.', '', '## حدود علمية لازمة','', '- لا تمثل NASA POWER/MERRA-2 محطات قياس أرضية؛ هي بيانات إعادة تحليل MERRA-2 موزعة عبر NASA POWER API.', '- لا تمثل هذه النقاط شبكة MERRA-2 كاملة، ويجب عدم تقديمها كـgrid native.', '- CHIRPS شهرياً ليس متاحاً في المسار القانوني `data/processed/chirps_codab_monthly/` حالياً؛ عينة الخمسة عشر شهراً موجودة في مساحة العمل فقط. لذا المقارنة الكاملة 168 شهراً لا يمكن إعادة تشغيلها الآن.', '- الـ76 طلباً لا يوجد لها manifest منفصل يحفظ URL/parameters/coordinates لكل طلب؛ JSON يحتوي بعض البيانات الوصفية العامة، لكن يلزم بناء سجل طلبات صريح قبل إعادة تنزيلها.', '', '## ملاحظة على lineage','', 'ملف CSV المرفق يسجل كاتباً مؤكداً فقط عندما عُثر على استدعاء كتابة صريح أو تمت مراجعة كود الكاتب مباشرة. المراجع التي لم يُعثر لها على كاتب صريح بقيت غير محسومة؛ لا يجوز تفسير وجود اسم سكربت في فهرس عام على أنه إثبات إنشاء.','']
(work/'PRECIPITATION_PRODUCT_LINEAGE_REVIEW_AR.md').write_text('\n'.join(lines),encoding='utf-8')
# Update links and register, preserving partial review status.
lp=root/'catalog/analysis_group_file_links.csv';links=pd.read_csv(lp,dtype=str).fillna('')
for f,role,cls,note in [(work/'precipitation_product_lineage.csv','product_level_writer_reader_map','reproducibility','Per-product exact filename writer/read references; writer claims limited to explicit source-code write calls.'),(work/'power_merra2_source_chain_qa.json','power_merra2_source_chain_qa','diagnostic_qa','Verified 76 NASA POWER MERRA-2 point JSON responses, 300 months each, 22,800 full calendar point-month rows and 12,768 Oct-Apr paired rows.'),(work/'PRECIPITATION_PRODUCT_LINEAGE_REVIEW_AR.md','product_lineage_review_note','documentation','Documents confirmed NASA POWER source chain, point-grid caveat and untraced outputs.')]:
 rel=f.as_posix()
 if not ((links.group_id==gid)&(links.file_path==rel)).any():links.loc[len(links)]={'group_id':gid,'file_role':role,'file_path':rel,'relationship_status':'verified_audit_artifact','evidence_or_note':note,'product_class':cls}
links.to_csv(lp,index=False,encoding='utf-8-sig')
# update group status narrative
rp=root/'catalog/analysis_group_register.csv';reg=pd.read_csv(rp,dtype=str).fillna('');i=reg.index[reg.group_id==gid][0]
reg.at[i,'completed_analysis']=reg.at[i,'completed_analysis']+' تمت مراجعة سلسلة NASA POWER/MERRA-2 فعلياً: 76 JSON، كل ملف يحمل 300 شهر تقويمي (2001-01 إلى 2025-12) و25 قيمة سنوية إضافية بصيغة YYYY13، المتغير PRECTOTCORR ومصدر MERRA2 في headers؛ ناتج 22,800 نقطة-شهر كاملة و12,768 نقطة-شهر مقترنة CHIRPS لأشهر أكتوبر–أبريل (168 شهراً). تم تحديد سكربت التنزيل والمقارنة والتجميع الموسمي والـrobustness. كما أُنشئ سجل كاتب/قارئ لكل منتج من المنتجات الـ180، مع إبقاء الارتباط غير المؤكد غير محسوم.'
reg.at[i,'gaps']=reg.at[i,'gaps']+' بيانات POWER هي نقاط API موزعة 0.5° وليست شبكة MERRA-2 الأصلية أو محطات. اسم ملف `nasa_power_merra2_monthly_syria_grid.csv` لا يعني شبكة أصلية. لا يوجد manifest صريح للـ76 طلباً بإحداثياتها ومعاملاتها. كاتب بعض المخرجات القديمة لم يُعثر عليه باستدعاء كتابة صريح، وتبقى غير متتبعة. CHIRPS الشهري المعتمد فارغ، لذلك لا يمكن إعادة تشغيل المقارنة الطويلة.'
reg.at[i,'next_step']='إكمال تتبع منتجات IMERG وMERRA-2 ذات الكاتب غير المحسوم عبر سجل التنفيذ والنسخ التاريخية والاختبارات؛ لا تعاد أي عملية تنزيل أو إنتاج. بعد ذلك تدقيق الوحدات والحقول للمنتجات الأساسية وتحديد المنتجات المكررة/الوسيطة التي يمكن تركها كما هي.'
reg.at[i,'confidence']='مرتفع لسلسلة NASA POWER: 76 استجابة خام و300 شهر تقويمي لكل نقطة مع 25 مفتاحاً سنوياً إضافياً مستبعداً، ومطابقة أعداد الصفوف والنافذة الزمنية مع السكربتات. متوسط إلى مرتفع للمنتجات ذات استدعاء كتابة صريح. منخفض/غير محسوم للمخرجات القديمة التي لا يوجد لها كاتب صريح.'
reg.at[i,'files']=reg.at[i,'files']+';outputs/work/imerg_recovery_20261215/precipitation_product_lineage.csv;outputs/work/imerg_recovery_20261215/power_merra2_source_chain_qa.json;outputs/work/imerg_recovery_20261215/PRECIPITATION_PRODUCT_LINEAGE_REVIEW_AR.md'
reg.to_csv(rp,index=False,encoding='utf-8-sig')
# inventory update
ip=root/'catalog/file_inventory.csv'
with ip.open(encoding='utf-8-sig',newline='') as f: inv=list(csv.DictReader(f));fields=list(inv[0])
for p in [work/'precipitation_product_lineage.csv',work/'power_merra2_source_chain_qa.json',work/'PRECIPITATION_PRODUCT_LINEAGE_REVIEW_AR.md',lp,rp]:
 st=p.stat();rel=p.as_posix();v={'path':rel,'area':rel.split('/')[0],'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};old=next((x for x in inv if x['path']==rel),None)
 if old:old.update(v)
 else:inv.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(inv)
print(json.dumps(qa,ensure_ascii=False))
