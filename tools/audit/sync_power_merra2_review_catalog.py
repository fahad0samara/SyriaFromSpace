import pandas as pd,pathlib,hashlib
from datetime import datetime,timezone
root=pathlib.Path('.'); rels=['tools/audit/verify_power_merra2_product_value_review.py','tools/audit/register_power_merra2_product_value_review.py']
ip=root/'catalog/file_inventory.csv'; inv=pd.read_csv(ip)
lp=root/'catalog/analysis_group_file_links.csv'; links=pd.read_csv(lp)
rp=root/'catalog/analysis_group_register.csv'; reg=pd.read_csv(rp); gid='precipitation_cross_product_validation'
for rel in rels:
 p=root/rel; sha=hashlib.sha256(p.read_bytes()).hexdigest(); st=p.stat()
 m=inv.path.astype(str)==rel
 if m.any():
  inv.loc[m,'size_bytes']=st.st_size; inv.loc[m,'modified_utc']=datetime.fromtimestamp(st.st_mtime,tz=timezone.utc).isoformat(); inv.loc[m,'sha256']=sha
 else:
  inv.loc[len(inv)]={'path':rel,'area':gid,'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':st.st_size,'modified_utc':datetime.fromtimestamp(st.st_mtime,tz=timezone.utc).isoformat(),'sha256':sha}
 if rel not in set(links.file_path.astype(str)):
  links.loc[len(links)]={'group_id':gid,'file_role':'power_merra2_product_value_review_builder','file_path':rel,'relationship_status':'builder_code_verified','evidence_or_note':'أداة تدقيق اكتمال مصادر NASA POWER/MERRA-2 والتحقق من لوحة النقاط والمجاميع الشهرية وملاءمة Bootstrap.','product_class':'builder_reference'}
i=reg.index[reg.group_id==gid][0]; old=str(reg.at[i,'files'])
if rels[1] not in old: reg.at[i,'files']=old+';'+rels[1]
inv.to_csv(ip,index=False,encoding='utf-8-sig'); links.to_csv(lp,index=False,encoding='utf-8-sig'); reg.to_csv(rp,index=False,encoding='utf-8-sig')
print('FINAL_CATALOG_SYNC',len(inv),len(links),'registered_tools',len(rels))
