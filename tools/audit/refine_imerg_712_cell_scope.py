from pathlib import Path
import pandas as pd, hashlib, csv
from datetime import datetime,timezone
root=Path('.');p=root/'outputs/work/imerg_recovery_20261215/IMERG_SHORT_PERIOD_PRODUCT_DECISIONS_AR.md';s=p.read_text(encoding='utf-8')
s=s.replace('`chirps_imerg_spatial_comparison_15months.csv` يحتوي 10680 صفاً فقط (712 خلية × 15 شهراً)، مقابل 7428 خلية في لوحة سوريا الكاملة. لم أجد دليلاً كافياً في هذا الفحص لتحديد سبب الاقتصار على 712 خلية. القرار: لا تستخدمه كنتيجة وطنية؛ اتركه محفوظاً إلى حين تتبع نطاقه.','`chirps_imerg_spatial_comparison_15months.csv` يحتوي 10680 صفاً (712 خلية × 15 شهراً)، وهو ليس عينة وطنية. تتبع الكاتب يوضح أنه يأخذ خلاياه من `chirps_terrain_all_grid_cells.csv`، الذي أنشأه `analyze_chirps_terrain_grid_context.py` من تقاطع تغطية CHIRPS مع بلاطات Copernicus DEM المتاحة. نطاقه الفعلي تقريباً 35.775–36.975°E و34.025–35.975°N؛ لذلك هو نطاق مكاني جزئي تغطيه بيانات DEM المستخدمة، وليس سوريا كاملة. القرار: احتفظ به كمنتج تاريخي لمقارنة النطاق الجزئي/دراسة التضاريس فقط، ولا تستخدمه كنتيجة وطنية أو تقارنه مباشرة بلوحة سوريا الكاملة دون قناع مكاني مشترك.')
p.write_text(s,encoding='utf-8')
# Update decision CSV row
q=root/'outputs/work/imerg_recovery_20261215/imerg_short_period_product_decisions.csv';d=pd.read_csv(q,dtype=str).fillna('');i=d.index[d['product']=='chirps_imerg_spatial_comparison_15months.csv'][0]
d.at[i,'decision']='الاحتفاظ كمنتج تاريخي لنطاق جزئي مرتبط بتغطية Copernicus DEM؛ عدم اعتماده وطنياً'
d.at[i,'integrity_and_size']='10680 صفاً = 712 خلية × 15 شهراً؛ extent 35.775–36.975°E و34.025–35.975°N'
d.at[i,'scientific_value']='مقارنة تاريخية ضمن خلايا terrain grid التي غطتها بلاطات DEM؛ لا يمثل سوريا كاملة'
d.at[i,'limitation']='كاتب الملف يستخدم chirps_terrain_all_grid_cells.csv؛ وهذه الخلايا مقيدة بتغطية DEM المتاحة. المقارنة المكانية مع لوحة 7428 خلية ليست مقارنة متكافئة النطاق.'
d.to_csv(q,index=False,encoding='utf-8-sig')
# Update product value memo correction and register
memo=root/'outputs/work/imerg_recovery_20261215/IMERG_EVENT_DEFINITION_AUDIT_AR.md';m=memo.read_text(encoding='utf-8');m += '\n## توضيح نطاق ملف الـ712 خلية\n\nتتبع الكاتب أكد أن `chirps_imerg_spatial_comparison_15months.csv` يأخذ قائمة الخلايا من `outputs/reports/chirps_terrain_all_grid_cells.csv`. هذا الجدول أنشأه `src/analyze_chirps_terrain_grid_context.py` عبر تقاطع خلايا CHIRPS مع تغطية بلاطات Copernicus DEM المتاحة، وليس عبر قناع سوريا الوطني. لذلك فالـ712 خلية تمثل نطاق DEM الجزئي (تقريباً 35.775–36.975°E و34.025–35.975°N). يصنف هذا الملف كمنتج تاريخي جزئي لتطبيق terrain-context، وليس منتجاً وطنياً. لا تعاد كتابته ولا دمجه مع لوحة 7428 خلية دون توحيد القناع المكاني.\n'
memo.write_text(m,encoding='utf-8')
# Update register caveat and next action
rp=root/'catalog/analysis_group_register.csv';reg=pd.read_csv(rp,dtype=str).fillna('');ix=reg.index[reg.group_id=='precipitation_cross_product_validation'][0]
reg.at[ix,'completed_analysis']=reg.at[ix,'completed_analysis']+' تم تفسير لوحة 712 خلية: هي نطاق جزئي ناتج عن تقاطع CHIRPS مع تغطية Copernicus DEM، وليست عينة وطنية.'
reg.at[ix,'gaps']=reg.at[ix,'gaps'].replace('نطاق ملف chirps_imerg_spatial_comparison_15months.csv (712 خلية فقط) غير مفسر بعد؛ ','')
reg.at[ix,'next_step']='لا توسع تحليل الأحداث الحالي قبل تبرير العتبات؛ إذا لزم استخدام لوحة 712 خلية فوحّد قناعها المكاني مع بيانات DEM/CHIRPS قبل المقارنة؛ ثم حدد ما إذا كان السؤال عن تجاوز شهري أم عن أحداث يومية.'
reg.to_csv(rp,index=False,encoding='utf-8-sig')
# Refresh inventory
ip=root/'catalog/file_inventory.csv'
with ip.open(encoding='utf-8-sig',newline='') as f: inv=list(csv.DictReader(f));fields=list(inv[0])
for f in [p,q,memo,rp]:
 st=f.stat();rel=f.as_posix();v={'path':rel,'area':rel.split('/')[0],'folder':f.parent.as_posix(),'name':f.name,'extension':f.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()};old=next((x for x in inv if x['path']==rel),None)
 if old:old.update(v)
 else:inv.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(inv)
print('UPDATED partial-extent finding')
