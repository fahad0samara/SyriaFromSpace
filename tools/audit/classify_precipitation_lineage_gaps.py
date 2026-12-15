from pathlib import Path
import pandas as pd, subprocess, csv, hashlib
from datetime import datetime,timezone
root=Path('.');w=root/'outputs/work/imerg_recovery_20261215';f=w/'precipitation_product_lineage.csv';d=pd.read_csv(f,dtype=str).fillna('')
# Distinguish original source writers from isolated reproduction scripts; same basename is intentional alternative, not simultaneous production lineage.
for i,r in d.iterrows():
 if r.writer_status=='multiple_explicit_write_call_candidates':
  refs=r.explicit_writer_candidates.split(';')
  primary=[x for x in refs if x.startswith('src/')]
  isolated=[x for x in refs if x.startswith('tools/audit/')]
  if len(primary)==1 and len(isolated)==1:
   d.at[i,'writer_status']='source_writer_plus_isolated_rebuild'
   d.at[i,'primary_writer']=primary[0]
   d.at[i,'isolated_alternative_writer']=isolated[0]
   d.at[i,'explicit_writer_candidates']=';'.join(refs)
   d.at[i,'interpretation']='Original src writer is the production lineage candidate; tools/audit script is a separate isolated rebuild implementation and must not overwrite production outputs.'
# five MERRA-2 old outputs: preserve as untraced historical artifacts, no evidence of raw source or writer.
for i,r in d.iterrows():
 if r.product_name in ['chirps_merra2_calendar_month_summary.csv','chirps_merra2_monthly_spatial_diagnostics.csv','chirps_merra2_point_calendar_month_correlations.csv','chirps_merra2_point_temporal_metrics.csv','chirps_merra2_seasonal_year_metrics.csv']:
  d.at[i,'writer_status']='legacy_orphan_no_source_or_writer'
  d.at[i,'interpretation']='Legacy derived artifact: no current writer, no exact filename reference outside this audit, and no tracked Git creation history. Its schema and row counts are inspectable, but raw inputs and exact processing recipe are not established. Preserve; do not treat as reproducible.'
  d.at[i,'historical_lineage_note']='No matching source writer and no Git history for output path; no raw source linkage recovered.'
d.to_csv(f,index=False,encoding='utf-8-sig')
# Update links for all output product relationships.
lp=root/'catalog/analysis_group_file_links.csv';links=pd.read_csv(lp,dtype=str).fillna('');gid='precipitation_cross_product_validation'
statusmap={'source_writer_plus_isolated_rebuild':'production_writer_and_isolated_rebuild','legacy_orphan_no_source_or_writer':'legacy_orphan_untraced','single_explicit_write_call_candidate':'single_static_writer_candidate','source_code_write_call_confirmed':'source_writer_reviewed','dynamic_writer_confirmed_by_source_review':'dynamic_source_writer_reviewed','historical_writer_version_not_current':'historical_writer_not_current','historical_output_writer_unresolved':'historical_output_writer_unresolved'}
for _,r in d.iterrows():
 ix=links.index[(links.group_id==gid)&(links.file_path==r.product_path)]
 if len(ix):
  j=ix[0];links.at[j,'relationship_status']=statusmap.get(r.writer_status,r.writer_status)
  links.at[j,'evidence_or_note']=f"writer_status={r.writer_status}; primary={r.get('primary_writer','')}; isolated={r.get('isolated_alternative_writer','')}; {r.interpretation}"
links.to_csv(lp,index=False,encoding='utf-8-sig')
# Add concise scientific caveat for legacy orphan files based on observed schemas.
report=w/'PRECIPITATION_PRODUCT_LINEAGE_REVIEW_AR.md';s=report.read_text(encoding='utf-8-sig')
s += '\n## خمسة منتجات MERRA-2 قديمة غير متتبعة\n\n- `chirps_merra2_calendar_month_summary.csv`: 7 صفوف، أشهر تقويمية مجمعة.\n- `chirps_merra2_monthly_spatial_diagnostics.csv`: 168 صفاً، شهر × 76 نقطة، لكن فيه قيماً مفقودة في أعمدة النسبة؛ لا توجد سلسلة مصدر/كاتب مؤكدة.\n- `chirps_merra2_point_calendar_month_correlations.csv`: 532 صفاً، 76 نقطة × 7 أشهر تقويمية، 24 سنة.\n- `chirps_merra2_point_temporal_metrics.csv`: 76 نقطة، وعمود months=168.\n- `chirps_merra2_seasonal_year_metrics.csv`: 24 موسماً.\n\nهذه الملفات تبدو متسقة بنيوياً مع ملخصات زمنية ونقطية، لكن لم نعثر على كود إنشائها أو raw inputs أو سجل Git لإنشائها. لا نستنتج أنها خرجت من استجابات NASA POWER الحالية، ولا نستخدمها كدليل على إعادة إنتاج المقارنة. التصنيف الصحيح: مخرجات قديمة يتيمة (legacy orphan). القرار: الاحتفاظ بها دون تعديل، وعدم بناء نتائج جديدة عليها إلى أن يظهر مصدرها.\n\n## فصل الكاتب الأصلي عن إعادة البناء\n\nفي الحالات ذات مرجعين للكتابة، ظهر نمط متكرر: سكربت `src/` الأصلي وسكربت `tools/audit/` المعزول يكتبان الاسم نفسه في وجهة مختلفة/محددة بحسب الإعداد. سجلنا `src/` كسلسلة الإنتاج المرشحة، و`tools/audit/` كبديل لإعادة البناء فقط. لا تشغّل سكربتات إعادة البناء على مجلد `outputs/reports/` الإنتاجي.\n'
report.write_text(s,encoding='utf-8')
# refresh group register
rp=root/'catalog/analysis_group_register.csv';reg=pd.read_csv(rp,dtype=str).fillna('');ix=reg.index[reg.group_id==gid][0]
reg.at[ix,'completed_analysis']=reg.at[ix,'completed_analysis']+' تمت مراجعة الحالات متعددة المرشحين: جرى فصل سكربتات `src/` الأصلية عن نسخ إعادة البناء المعزولة في `tools/audit/`، فلا تُعد كاتبين إنتاجيين متزامنين. كما عُزلت خمسة مخرجات MERRA-2 قديمة كـlegacy orphan: ملفات موجودة ذات بنية قابلة للفحص، لكن لا كاتب ولا مدخلات خام ولا تاريخ Git يثبت منشأها.'
reg.at[ix,'gaps']=reg.at[ix,'gaps']+' خمسة منتجات MERRA-2 قديمة غير متتبعة لا يمكن نسبتها إلى سلسلة NASA POWER الحالية دون دليل. المخرجات التاريخية ليست قابلة لإعادة الإنتاج من مجرد وجودها.'
reg.at[ix,'next_step']='مراجعة مصدر ومدخلات كل مجموعة من منتجات IMERG الأساسية والـ15 شهراً المستعادة، ثم اختبار إعادة الإنتاج المعزول مع مقارنة دقيقة بالمنتجات التاريخية؛ تبقى ملفات MERRA-2 الخمسة القديمة محفوظة وغير معتمدة حتى العثور على أصلها.'
reg.to_csv(rp,index=False,encoding='utf-8-sig')
# inventory refresh
ip=root/'catalog/file_inventory.csv'
with ip.open(encoding='utf-8-sig',newline='') as z:inv=list(csv.DictReader(z));fields=list(inv[0])
for p in [f,report,lp,rp]:
 st=p.stat();rel=p.as_posix();v={'path':rel,'area':rel.split('/')[0],'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};old=next((x for x in inv if x['path']==rel),None)
 if old:old.update(v)
 else:inv.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as z:ww=csv.DictWriter(z,fieldnames=fields);ww.writeheader();ww.writerows(inv)
print('FINAL_LINEAGE_STATUS_COUNTS',d.writer_status.value_counts().to_dict())
