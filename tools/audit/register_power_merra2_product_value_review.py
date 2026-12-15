import pandas as pd,pathlib,hashlib
from datetime import datetime,timezone
root=pathlib.Path('.')
gid='precipitation_cross_product_validation'
files=['outputs/work/imerg_recovery_20261215/power_merra2_product_value_register.csv','outputs/work/imerg_recovery_20261215/power_merra2_product_value_audit.json','outputs/work/imerg_recovery_20261215/POWER_MERRA2_PRODUCT_VALUE_REVIEW_AR.md','tools/audit/build_power_merra2_product_value_review.py','tools/audit/verify_power_merra2_product_value_review.py','tools/audit/verify_power_merra2_source_completeness.py']
invp=root/'catalog/file_inventory.csv'; inv=pd.read_csv(invp)
linkp=root/'catalog/analysis_group_file_links.csv'; links=pd.read_csv(linkp)
regp=root/'catalog/analysis_group_register.csv'; reg=pd.read_csv(regp)
added=[]
for rel in files:
 p=root/rel; assert p.exists(),rel
 sha=hashlib.sha256(p.read_bytes()).hexdigest()
 if rel not in set(inv.path.astype(str)):
  st=p.stat(); inv.loc[len(inv)]={'path':rel,'area':gid,'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':st.st_size,'modified_utc':datetime.fromtimestamp(st.st_mtime,tz=timezone.utc).isoformat(),'sha256':sha}
 if rel not in set(links.file_path.astype(str)):
  code=p.suffix=='.py'
  added.append({'group_id':gid,'file_role':'power_merra2_product_value_review_builder' if code else 'power_merra2_product_value_review','file_path':rel,'relationship_status':'builder_code_verified' if code else 'verified_recovery_audit_artifact','evidence_or_note':'تقييم القيمة العلمية لمخرجات NASA POWER/MERRA-2 مع توثيق نطاق 76 نقطة و300 شهراً تقويمياً و168 شهراً مقارناً وقيود الارتفاع والتضاريس.','product_class':'builder_reference' if code else 'documentation'})
if added: links=pd.concat([links,pd.DataFrame(added)],ignore_index=True)
i=reg.index[reg.group_id==gid][0]
reg.at[i,'files']=str(reg.at[i,'files'])+';'+';'.join(files)
reg.at[i,'completed_analysis']=str(reg.at[i,'completed_analysis'])+' تمت مراجعة القيمة العلمية لـ24 منتجاً من مسار NASA POWER/MERRA-2، والتحقق من 76 استجابة أصلية × 300 شهر تقويمي و25 مفتاحاً سنوياً لكل استجابة؛ ومراجعة 12,768 زوج نقطة-شهر و1,824 زوج نقطة-موسم. صُنفت منتجات الارتفاع والتضاريس كاستكشافية ضعيفة الارتباط، وفواصل Bootstrap المكانية تشمل الصفر.'
reg.at[i,'gaps']=str(reg.at[i,'gaps'])+' لا تمثل نقاط NASA POWER الـ76 شبكة MERRA-2 الأصلية أو محطات أرضية؛ والتحليل المقارن مع CHIRPS يقتصر على 168 شهراً أكتوبر-أبريل. لا توجد علاقة تضاريس/ارتفاع قوية تدعم تفسير فروق المنتجين. خمسة منتجات قديمة يتيمة غير معتمدة حتى توثيق كاتبها.'
reg.at[i,'next_step']='مراجعة منتجات المقارنة المكانية والتضاريس المتبقية على مستوى سوريا، ثم تحديد النتائج الأساسية النهائية للمجموعة؛ لا توسعة تحليل التضاريس على نقاط الـ76 قبل توفر دعم مكاني/أرضي أقوى.'
inv.to_csv(invp,index=False,encoding='utf-8-sig'); links.to_csv(linkp,index=False,encoding='utf-8-sig'); reg.to_csv(regp,index=False,encoding='utf-8-sig')
print('CATALOG_UPDATED inventory=',len(inv),'links=',len(links),'added_links=',len(added))
