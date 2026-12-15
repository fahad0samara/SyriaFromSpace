import pandas as pd, pathlib, hashlib
from datetime import datetime,timezone
root=pathlib.Path('.')
gid='precipitation_cross_product_validation'
files=['outputs/work/imerg_recovery_20261215/full_period_product_value_register.csv','outputs/work/imerg_recovery_20261215/full_period_product_value_audit.json','outputs/work/imerg_recovery_20261215/FULL_PERIOD_PRODUCT_VALUE_REVIEW_AR.md','tools/audit/build_full_period_product_value_review.py','tools/audit/verify_full_period_product_value_review.py']
invp=root/'catalog/file_inventory.csv'; inv=pd.read_csv(invp)
linkp=root/'catalog/analysis_group_file_links.csv'; links=pd.read_csv(linkp)
regp=root/'catalog/analysis_group_register.csv'; reg=pd.read_csv(regp)
newlinks=[]
for rel in files:
 p=root/rel
 assert p.exists(),rel
 sha=hashlib.sha256(p.read_bytes()).hexdigest()
 if rel not in set(inv.path.astype(str)):
  st=p.stat(); inv.loc[len(inv)]={'path':rel,'area':'precipitation_cross_product_validation','folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':st.st_size,'modified_utc':datetime.fromtimestamp(st.st_mtime,tz=timezone.utc).isoformat(),'sha256':sha}
 if rel not in set(links.file_path.astype(str)):
  iscode=p.suffix=='.py'
  newlinks.append({'group_id':gid,'file_role':'product_value_review_builder' if iscode else 'full_period_product_value_review','file_path':rel,'relationship_status':'builder_code_verified' if iscode else 'verified_recovery_audit_artifact','evidence_or_note':'مراجعة قيمة المنتجات الطويلة: تصنيف الدور العلمي والقرار والقيود؛ لا تعيد إنتاج بيانات المصدر. SHA-256 مسجل في file_inventory.','product_class':'builder_reference' if iscode else 'documentation'})
if newlinks: links=pd.concat([links,pd.DataFrame(newlinks)],ignore_index=True)
ix=reg.index[reg.group_id==gid]
assert len(ix)==1
i=ix[0]
for col,txt in [('files','outputs/work/imerg_recovery_20261215/full_period_product_value_register.csv;outputs/work/imerg_recovery_20261215/full_period_product_value_audit.json;outputs/work/imerg_recovery_20261215/FULL_PERIOD_PRODUCT_VALUE_REVIEW_AR.md;tools/audit/build_full_period_product_value_review.py;tools/audit/verify_full_period_product_value_review.py'),('completed_analysis',' تمت مراجعة القيمة العلمية لـ22 منتجاً من الفترة الطويلة: النتائج الأساسية الشهرية والموسمية، نتائج المحافظات، حساسية الدعم، تحيز اختيار العينة، وتشخيصات randomError والوسائط. تم توثيق القرارات والقيود في سجل منفصل.'),('gaps',' نتائج 168 شهراً محفوظة لكنها غير قابلة لإعادة الإنتاج من الملفات الخام المحلية حالياً؛ 153 ملف IMERG مفقود ومسار CHIRPS الشهري القياسي فارغ. randomError ليس تحققاً مستقلاً، وبيانات المحافظات تتضمن مواءمة مكانية لا تضيف دقة IMERG.' )]:
 old=str(reg.at[i,col]); reg.at[i,col]=old+(';' if col=='files' else '')+txt
reg.at[i,'next_step']='مراجعة القيمة العلمية لمخرجات NASA POWER/MERRA-2 ذات الـ76 نقطة، ثم منتجات المقارنة المكانية والتضاريس؛ لا تعاد نتائج الفترة الطويلة قبل استعادة المدخلات الخام.'
inv.to_csv(invp,index=False,encoding='utf-8-sig'); links.to_csv(linkp,index=False,encoding='utf-8-sig'); reg.to_csv(regp,index=False,encoding='utf-8-sig')
print('CATALOG_UPDATED inventory=',len(inv),'links=',len(links),'added_links=',len(newlinks),'next_step_updated=true')
