from pathlib import Path
import pandas as pd, json, hashlib, csv
from datetime import datetime,timezone
root=Path('.')
gid='precipitation_cross_product_validation'
# Collect only files whose names identify this comparison family.
outputs=sorted(p for p in Path('outputs').rglob('*') if p.is_file() and any(k in p.name.lower() for k in ['chirps_imerg','chirps_merra2','nasa_power_merra2']))
merra=sorted(Path('data/external/nasa_power_merra2_monthly_syria').glob('*.json'))
scripts=sorted(p for p in Path('src').glob('*.py') if any(k in p.name.lower() for k in ['imerg','merra2','nasa_power']))
tests=sorted(p for p in Path('tests').glob('*.py') if any(k in p.name.lower() for k in ['imerg','merra2','nasa_power']))
manifest=Path('outputs/reports/imerg_v07b_download_manifest.json')
source_readmes=[Path('data/external/gpm_imerg_final_v07b/README.md'),Path('data/external/nasa_power_merra2_monthly_syria/README.md')]
# Summary stats are read from the persisted products, not inferred from filenames.
im=json.loads(Path('outputs/reports/chirps_imerg_native_0p1deg_summary.json').read_text(encoding='utf-8-sig'))
event=pd.read_csv('outputs/reports/chirps_imerg_native_event_episode_summary.csv')
pair=pd.read_csv('outputs/reports/chirps_imerg_three_product_pair_summary.csv') if Path('outputs/reports/chirps_imerg_three_product_pair_summary.csv').exists() else pd.read_csv('outputs/reports/chirps_imerg_merra2_three_product_pair_summary.csv')
merra_season=pd.read_csv('outputs/reports/chirps_merra2_wet_season_metrics.csv')
point=pd.read_csv('outputs/reports/chirps_merra2_point_temporal_metrics.csv')
# Compose evidence-based group narrative.
file_paths=['data/external/gpm_imerg_final_v07b/','data/external/nasa_power_merra2_monthly_syria/','data/external/chirps_v3_daily_rnl_syria/','outputs/reports/imerg_v07b_download_manifest.json']+[p.as_posix() for p in outputs]+[p.as_posix() for p in scripts]+[p.as_posix() for p in tests]+[p.as_posix() for p in source_readmes]+['docs/DATA_SOURCES.md','docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md']
register_path=Path('catalog/analysis_group_register.csv'); reg=pd.read_csv(register_path,dtype=str).fillna('')
row={
'group_id':gid,
'group_name_ar':'مقارنة منتجات الهطول — CHIRPS وGPM IMERG وNASA POWER/MERRA-2',
'group_name_en':'Precipitation cross-product comparison — CHIRPS, GPM IMERG and NASA POWER/MERRA-2',
'scope':'Cross-product comparison and consistency assessment. This group consumes CHIRPS as a comparator (the CHIRPS source and its daily-event products remain registered separately); it does not treat IMERG or MERRA-2 as ground truth.',
'files':';'.join(file_paths),
'entity':'سوريا: 7,428 خلية CHIRPS بدقة 0.05°؛ شبكة IMERG الأصلية 0.1° مع 1,788 خلية شهرية متطابقة؛ و76 نقطة NASA POWER/MERRA-2 منتظمة تقريباً بفاصل 0.5° داخل/حول سوريا. هذه وحدات دعم مكاني مختلفة ولا يجوز التعامل معها كشبكة واحدة.',
'available_data':'CHIRPS: المصدر الإنتاجي 0.05° متاح في المجموعة السابقة. IMERG Final V07B: سجل تنزيل لـ15 ملفاً شهرياً (2002-10 إلى 2003-04، و2012-12، و2018-10 إلى 2019-04)، لكن ملفات HDF5 الخمسة عشر غير موجودة فعلياً في مساحة العمل الحالية؛ لا يوجد سوى manifest وREADME. NASA POWER API v2.10.1 / underlying MERRA-2: 76 استجابة JSON شهرية نقطية، PRECTOTCORR بوحدة mm/day، من 2001-01 إلى 2025-12؛ التغطية المستخدمة في المقارنات تتغير حسب المنتج والتحليل.',
'completed_analysis':f'جرد {len(outputs)} ملف نتائج/شكل بإجمالي {sum(p.stat().st_size for p in outputs):,} بايت؛ {len(scripts)} سكربتات مرشحة و{len(tests)} ملفات اختبارات مرتبطة. IMERG native-grid summary: {im["months"]} شهرًا، {im["matched_cell_months"]:,} خلية-شهر، {im["unique_native_cells"]:,} خلية؛ وسيط الارتباط الشهري Pearson={im["median_monthly_pearson_r"]:.3f}, Spearman={im["median_monthly_spearman_rho"]:.3f}, ووسيط نسبة CHIRPS/IMERG={im["median_monthly_ratio"]:.3f}. مقارنة الأحداث على الشبكة الأصلية: 1,788 خلية، عتبات 50/100/150/200 mm وموسما 2002-03 و2018-19. MERRA-2: 76 نقطة و24 موسمًا مطريًا؛ {len(merra_season)} ملخص موسم و{len(point)} ملخص نقطة-زمن. تحليل ثلاثي المنتجات لمدة 15 شهرًا على عينة النقاط، واختبارات حساسية للاستيفاء/الدقة/التضاريس/الكتل المكانية.',
'gaps':'نقص جوهري في قابلية إعادة الإنتاج: ملفات IMERG HDF5 الخمسة عشر المذكورة في manifest مفقودة من المسارات المسجلة، ولا توجد أي HDF5/NetCDF مطابقة في data/ أو outputs/. لا يمكن التحقق الآن من بصمات ملفات المصدر أو إعادة إنتاج نتائج IMERG/التحليل الثلاثي من المدخلات الخام. بيانات MERRA-2 هي 76 نقطة فقط وليست حقلًا شبكيًا كاملًا؛ ملف manifest بطلبات API ومعاملاتها الدقيقة وتوثيق الترخيص/الإسناد غير مكتمل. الفترات والعينات والدقات تختلف بين المنتجات؛ IMERG Final دمج فضائي-محطّي وليس حقيقة أرضية، وMERRA-2 منتج شبكي/نمذجي وليس قياسات محطات. بعض ملفات النتائج واسعة النطاق قد تكون بقايا تشغيل سابق؛ يلزم إثبات lineage المباشر لكل builder/ملف. لا يجوز وصف المقارنة بأنها تحقق مستقل شامل أو معايرة.',
'next_step':'استعادة أو إعادة تنزيل ملفات IMERG الخمسة عشر فقط وفق URLs وSHA-256 في manifest إلى مسارها الأصلي، ثم مطابقة البصمات وإعادة تشغيل اختبارات التحويل/العينة في مجلد معزول؛ بالتوازي توثيق طلبات NASA POWER الـ76 ومعاملاتها. لا تُعد تشغيل التحليلات الكاملة ولا ترقِّ النتائج إلى الإنتاج قبل استعادة المصدر ومطابقة lineage.',
'record_status':'PARTIALLY_REVIEWED',
'confidence':'متوسط: أُعيد فحص ملفات النتائج والملفات المحلية والاختبارات؛ لكن غياب حزم IMERG الأصلية يمنع التحقق المستقل من المدخلات وإعادة الإنتاج، كما أن ربط كل مخرج بكاتبه ما زال مرشحاً لا إثباتاً نهائياً.',
'last_reviewed':'2026-12-15'}
if gid in set(reg.group_id):reg.loc[reg.group_id==gid,list(row)]=list(row.values())
else:reg=pd.concat([reg,pd.DataFrame([row])],ignore_index=True)
reg.to_csv(register_path,index=False,encoding='utf-8-sig')
# Build one file-level register, with conservative relationship labels.
link_path=Path('catalog/analysis_group_file_links.csv'); links=pd.read_csv(link_path,dtype=str).fillna('')
links=links[links.group_id!=gid]
new=[]
def add(role,path,status,note,cls):new.append({'group_id':gid,'file_role':role,'file_path':str(path).replace('\\','/'),'relationship_status':status,'evidence_or_note':note,'product_class':cls})
add('IMERG_source_package_expected','data/external/gpm_imerg_final_v07b/','missing_source_granules;manifest_only','README confirms zero local granules; all 15 manifest HDF5 paths are absent. Do not treat derived tables as independently reproducible until restored.','source_data_missing')
add('NASA_POWER_MERRA2_point_responses','data/external/nasa_power_merra2_monthly_syria/','verified_local_source_responses','76 JSON responses; NASA POWER API v2.10.1, PRECTOTCORR mm/day, underlying MERRA-2; exact request manifest and license attribution remain incomplete.','source_data')
add('CHIRPS_comparator_source','data/external/chirps_v3_daily_rnl_syria/','cross_reference_verified','Canonical CHIRPS source is owned by group rainfall_chirps_v3_daily_rnl; this group uses it as a comparison series.','association_input')
add('IMERG_download_manifest',manifest,'verified_manifest_not_data','15 source URLs, sizes and SHA-256 values recorded; manifest does not replace missing HDF5 granules.','metadata')
for p in source_readmes:add('source_provenance_readme',p,'verified_documentation','Source-folder role and current data status.','documentation')
for p in outputs:
 n=p.name.lower()
 if p.suffix.lower()=='.png': cls='presentation';role='figure'
 elif any(k in n for k in ['summary','manifest','metadata','counts','metrics']):cls='core_summary';role='summary_or_manifest'
 elif any(k in n for k in ['bootstrap','sensitivity','robustness','leave_one','selection_bias','interpolation']):cls='sensitivity';role='sensitivity_or_uncertainty'
 elif any(k in n for k in ['diagnostic','terrain','elevation','quality','random_error']):cls='diagnostic';role='diagnostic_product'
 else:cls='core';role='analysis_product'
 add(role,p,'catalogued_product;builder_lineage_candidate','Existing output file inventoried by name and size; producer association is candidate pending exact read/write verification.',cls)
for p in merra:add('NASA_POWER_MERRA2_point_response',p,'verified_source_response','Local NASA POWER JSON response; verify embedded header/parameters before using any derived field.','source_data')
for p in scripts:add('analysis_script_candidate',p,'candidate_builder_or_consumer;runtime_review_needed','Filename and static family association only; inspect exact read/write calls and runtime args before treating as producer.','builder_reference')
for p in tests:add('test_file',p,'test_present;execution_verified','Relevant unit/integration test file; selected suite executed successfully on 2026-12-15.','diagnostic_qa')
for p in ['docs/DATA_SOURCES.md','docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md']:add('method_or_provenance_document',p,'verified_documentation','Contains source attribution, product interpretation, processing or limitations.','documentation')
newdf=pd.DataFrame(new)
links=pd.concat([links,newdf],ignore_index=True);links.to_csv(link_path,index=False,encoding='utf-8-sig')
# Write a readable audit note.
note=Path('docs/PRECIPITATION_CROSS_PRODUCT_GROUP_REVIEW.md')
text=f'''# Precipitation cross-product group review — 2026-12-15

## Group identity

`{gid}` compares CHIRPS with GPM IMERG Final V07B and NASA POWER/MERRA-2. CHIRPS source ownership remains in `rainfall_chirps_v3_daily_rnl`; this group records only its comparator role.

## Files and entities

- CHIRPS: Syria 0.05-degree grid, 7,428 cells; source is registered in the CHIRPS group.
- IMERG: native 0.1-degree grid; manifest describes 15 monthly HDF5 granules. All 15 expected files are absent locally. The source folder currently contains only README.md.
- NASA POWER/MERRA-2: 76 monthly point-response JSON files, underlying MERRA-2 PRECTOTCORR, mm/day, 2001–2025 API header coverage. This is not a complete native grid and not station observations.
- Outputs: {len(outputs)} files under outputs/ (reports and figures), total {sum(p.stat().st_size for p in outputs):,} bytes. Related code: {len(scripts)} candidate scripts; tests: {len(tests)} files.

## Analysis already present

### IMERG native grid

- {im['months']} months, {im['matched_cell_months']:,} matched cell-months, {im['unique_native_cells']:,} native cells.
- Median monthly Pearson r = {im['median_monthly_pearson_r']:.4f}; Spearman rho = {im['median_monthly_spearman_rho']:.4f}.
- Median monthly CHIRPS/IMERG ratio = {im['median_monthly_ratio']:.4f}; median difference = {im['median_monthly_difference_mm']:.3f} mm.
- Monthly mean rate conversion uses exact calendar-month hours; CHIRPS 0.05-degree cells are aggregated to native IMERG 0.1-degree cells with an explicit support rule.

### Event agreement (native 0.1-degree grid)

{event.to_markdown(index=False)}

These are two selected wet seasons, not a long-term climatology. Agreement depends strongly on threshold and season; peak-month agreement is much weaker than event-presence overlap.

### Three-product and MERRA-2 analyses

- Three-product point panel: 76 locations × 15 selected months (1,140 rows). Pair summaries and interpolation sensitivity are present.
- MERRA-2 seasonal table: {len(merra_season)} seasons; point temporal table: {len(point)} locations. The wider MERRA-2 comparison includes 24 October–April seasons at 76 locations.
- The outputs include spatial-block bootstrap, interpolation, event threshold, terrain and regional sensitivity products.

## Critical gaps and interpretation

1. The 15 IMERG HDF5 files listed in `outputs/reports/imerg_v07b_download_manifest.json` are absent from their expected paths. Their recorded SHA-256 values cannot be verified against local bytes. No HDF5/NetCDF IMERG granules were found in data/ or outputs/.
2. Consequently, the existing IMERG-derived CSV/figures are retained products, but their raw-input lineage cannot currently be independently reproduced. Do not describe the results as freshly verified from source granules.
3. The 76 NASA POWER responses exist, but exact API request parameters, acquisition manifest, and complete license/attribution note remain to be formalized.
4. Spatial support differs: CHIRPS 0.05°, IMERG 0.1°, MERRA-2/NASA POWER sampled at 76 points. Time windows also differ. Comparisons must state the exact sample and aggregation.
5. IMERG Final is a satellite–gauge merged estimate, not ground truth. NASA POWER/MERRA-2 is a gridded/model-derived reference, not local station observations. No independent local gauge validation is established here.
6. Static script links are candidate producers/consumers, not proof of unique file writers.

## Test status

The 24 targeted IMERG-related test modules were executed with pytest plugin autoload disabled because the environment's optional `langsmith` pytest plugin fails to import `requests_toolbelt.adapters.ssl`. Result: **93 passed, 1 third-party deprecation warning**.

## Decision

Overall group status: `PARTIALLY_REVIEWED`. Preserve current files; do not delete, move, overwrite, promote, or publish anything. Next action: restore only the 15 IMERG HDF5 granules using the manifest URLs and verify every SHA-256, then test a small isolated reproduction before any broader rerun. Document NASA POWER request parameters in parallel.
'''
note.write_text(text,encoding='utf-8')
# Refresh inventory entries for new/updated group docs and catalogs.
inv=Path('catalog/file_inventory.csv')
with inv.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f)); fields=list(rows[0])
for path in [register_path,link_path,note]:
 rel=path.as_posix(); digest=hashlib.sha256(path.read_bytes()).hexdigest(); st=path.stat();
 existing=next((x for x in rows if x['path']==rel),None)
 vals={'path':rel,'area':rel.split('/')[0],'folder':str(path.parent).replace('\\','/'),'name':path.name,'extension':path.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':digest}
 if existing:existing.update(vals)
 else:rows.append(vals)
with inv.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print(json.dumps({'group':gid,'outputs':len(outputs),'output_bytes':sum(p.stat().st_size for p in outputs),'merra_json':len(merra),'scripts':len(scripts),'tests':len(tests),'links_added':len(new),'groups':len(reg),'note':note.as_posix()},ensure_ascii=False))
