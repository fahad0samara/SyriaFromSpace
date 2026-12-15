from pathlib import Path
import pandas as pd, subprocess, hashlib,csv
from datetime import datetime,timezone
root=Path('.');work=root/'outputs/work/imerg_recovery_20261215';f=work/'precipitation_product_lineage.csv';d=pd.read_csv(f,dtype=str).fillna('')
# Explicit dynamic/historical evidence for products whose filenames are constructed dynamically or whose builder is no longer present.
history={
 'chirps_imerg_monthly_group_ratios.png':('a7b33e3','historical output committed; exact plotting writer not present'),
 'chirps_imerg_spatial_15months.png':('e7e1b7a','historical output committed; source comparison script committed, plot writer not explicit in current source'),
 'chirps_imerg_merra2_bilinear_at_0p5deg_sample_monthly_metrics.csv':('603cde5','dynamic f-string output in analyze_imerg_interpolation_sensitivity.py'),
 'chirps_imerg_merra2_nearest_at_0p5deg_sample_monthly_metrics.csv':('603cde5','dynamic f-string output in analyze_imerg_interpolation_sensitivity.py'),
 'chirps_imerg_merra2_nearest_at_CHIRPS_cell_centre_monthly_metrics.csv':('603cde5','dynamic f-string output in analyze_imerg_interpolation_sensitivity.py'),
 'chirps_imerg_merra2_three_product_pair_summary.csv':('cf056ac','historical output committed with three-product analysis; current writer no longer present'),
 'chirps_imerg_monthly_group_summary.csv':('a7b33e3','historical output committed; writer source not located'),
 'chirps_imerg_spatial_overlap_thresholds.csv':('b6a18c3','historical output committed; generating code not present in current source tree'),
}
for i,r in d.iterrows():
 name=r.product_name
 if name in history:
  commit,note=history[name];d.at[i,'historical_git_commit']=commit;d.at[i,'historical_lineage_note']=note
  if name.startswith('chirps_imerg_merra2_') and 'dynamic f-string' in note:
   d.at[i,'writer_status']='dynamic_writer_confirmed_by_source_review';d.at[i,'explicit_writer_candidates']='src/analyze_imerg_interpolation_sensitivity.py';d.at[i,'writer_candidate_count']='1'
  elif name=='chirps_imerg_merra2_three_product_pair_summary.csv':
   d.at[i,'writer_status']='historical_writer_version_not_current';d.at[i,'explicit_writer_candidates']='git commit cf056ac; current src/analyze_chirps_imerg_merra2_three_product_consensus.py no longer writes this file';d.at[i,'writer_candidate_count']='0'
  else:
   d.at[i,'writer_status']='historical_output_writer_unresolved';d.at[i,'explicit_writer_candidates']='';d.at[i,'writer_candidate_count']='0'
 else:
  d.at[i,'historical_git_commit']='';d.at[i,'historical_lineage_note']='No exact writer call or tracked historical creation record found in current review; leave untraced.'
d.to_csv(f,index=False,encoding='utf-8-sig')
# Update links for output products with evidence-backed relationship states.
lp=root/'catalog/analysis_group_file_links.csv';links=pd.read_csv(lp,dtype=str).fillna('');gid='precipitation_cross_product_validation'
statusmap={'source_code_write_call_confirmed':'source_writer_reviewed','dynamic_writer_confirmed_by_source_review':'dynamic_source_writer_reviewed','historical_writer_version_not_current':'historical_writer_not_current','historical_output_writer_unresolved':'historical_output_writer_unresolved','single_explicit_write_call_candidate':'single_static_writer_candidate','multiple_explicit_write_call_candidates':'multiple_static_writer_candidates','no_explicit_writer_found':'writer_not_located'}
for _,r in d.iterrows():
 ix=links.index[(links.group_id==gid)&(links.file_path==r.product_path)]
 if len(ix):
  j=ix[0];links.at[j,'relationship_status']=statusmap[r.writer_status]
  links.at[j,'evidence_or_note']=f"writer_status={r.writer_status}; writer_candidates={r.explicit_writer_candidates or 'none'}; reader_refs={r.reader_reference_count}; {r.historical_lineage_note}"
links.to_csv(lp,index=False,encoding='utf-8-sig')
# Update review note counts and caveats.
qa=pd.read_json(work/'power_merra2_source_chain_qa.json') if False else None
summary=d.writer_status.value_counts().to_dict()
report=work/'PRECIPITATION_PRODUCT_LINEAGE_REVIEW_AR.md';s=report.read_text(encoding='utf-8-sig')
s=s.replace('تمت مراجعة 187 منتجاً فعلياً مرتبطاً بالمجموعة الثانية.','تمت مراجعة 180 منتجاً فعلياً (تقارير وأشكال) مرتبطاً بالمجموعة الثانية.')
start=s.find('## توزيع حالة كاتب المنتج')
end=s.find('## سلسلة NASA POWER / MERRA-2 المؤكدة')
if start>=0 and end>start:
 block='## توزيع حالة كاتب المنتج\n\n'+''.join(f'- `{k}`: {v}\n' for k,v in summary.items())+'\n'
 s=s[:start]+block+s[end:]
s=s.replace('ملف CSV المرفق يسجل كاتباً مؤكداً فقط عندما عُثر على استدعاء كتابة صريح أو تمت مراجعة كود الكاتب مباشرة. المراجع التي لم يُعثر لها على كاتب صريح بقيت غير محسومة؛ لا يجوز تفسير وجود اسم سكربت في فهرس عام على أنه إثبات إنشاء.','ملف CSV المرفق يفصل بين كاتب تمت مراجعته مباشرة، واستدعاء كتابة ثابت كمرشح، وكاتب ديناميكي تمت مراجعته، ونسخة تاريخية لم يعد كاتبها موجوداً، ومخرجات لم نعثر على كاتبها. 127 مخرجاً لها استدعاء كتابة صريح واحد مرشح، و18 لها أكثر من مرشح (غالباً سكربت إنتاج مع سكربت إعادة بناء معزول)، و13 بقيت دون كاتب حالي واضح. خمسة من هذه الملفات الـ13 لا تملك حتى سجل إنشاء Git محلياً؛ أما البقية فلها أثر تاريخي لكن كود التوليد غير محسوم. لا يعني وجود اسم ملف في سكربت قارئاً أنه الكاتب.')
report.write_text(s,encoding='utf-8')
# Register audit artifacts and refresh inventory
for p,role,cls,note in [(f,'product_level_writer_reader_map','reproducibility','180 deliverable outputs; writer status distinguishes reviewed source writers, static candidates, dynamic writers, historical/untraced outputs.'),(root/'tools/audit/build_precipitation_product_lineage_review.py','product_lineage_audit_builder','reproducibility','Builds product-level writer/reader evidence and NASA POWER source chain QA.'),(report,'product_lineage_review_note','documentation','Documents 180-product lineage status and verified POWER/MERRA-2 source chain.')]:
 rel=p.as_posix()
 if not ((links.group_id==gid)&(links.file_path==rel)).any():links.loc[len(links)]={'group_id':gid,'file_role':role,'file_path':rel,'relationship_status':'verified_audit_artifact','evidence_or_note':note,'product_class':cls}
links.to_csv(lp,index=False,encoding='utf-8-sig')
rp=root/'catalog/analysis_group_register.csv';reg=pd.read_csv(rp,dtype=str).fillna('');i=reg.index[reg.group_id==gid][0]
reg.at[i,'completed_analysis']=reg.at[i,'completed_analysis']+' تمت مراجعة 180 مخرجاً (تقارير/أشكال) على مستوى الملف: 22 كاتباً تمت مراجعته مباشرة، 3 مخرجات إضافية بكاتب ديناميكي، 127 لها استدعاء كتابة صريح واحد مرشح، 18 لها أكثر من مرشح، و13 بقيت دون كاتب حالي واضح (منها 5 بلا أثر Git محلي).'
reg.at[i,'gaps']=reg.at[i,'gaps']+' تتبع الـ180 مخرجاً: 22 كاتباً راجعناه مباشرة و3 ديناميكية، 127 مرشح كاتب واحد و18 أكثر من مرشح، و13 غير محسومة؛ 5 من غير المحسومة بلا سجل إنشاء Git محلي. لا نعلن اكتمال lineage بعد.'
reg.at[i,'next_step']='إغلاق الحالات الـ13 غير المتتبعة أولاً (خصوصاً خمسة بلا Git history)، ثم مراجعة المخرجات الـ18 متعددة المرشحين لتمييز الكاتب التاريخي عن سكربتات إعادة البناء. بعد ذلك مراجعة وحدات وطرق المقارنة والمنتجات الوسيطة؛ لا تنزيل أو إعادة إنتاج قبل حسم هذا السجل.'
reg.to_csv(rp,index=False,encoding='utf-8-sig')
# Inventory update
ip=root/'catalog/file_inventory.csv'
with ip.open(encoding='utf-8-sig',newline='') as z:inv=list(csv.DictReader(z));fields=list(inv[0])
for p in [f,report,lp,rp,root/'tools/audit/build_precipitation_product_lineage_review.py']:
 st=p.stat();rel=p.as_posix();v={'path':rel,'area':rel.split('/')[0],'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};old=next((x for x in inv if x['path']==rel),None)
 if old:old.update(v)
 else:inv.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as z:w=csv.DictWriter(z,fieldnames=fields);w.writeheader();w.writerows(inv)
print('LINEAGE_COUNTS',summary)
