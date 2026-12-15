from pathlib import Path
import pandas as pd,csv,hashlib
from datetime import datetime,timezone
w=Path('outputs/work/imerg_recovery_20261215');p=w/'PRECIPITATION_PRODUCT_LINEAGE_REVIEW_AR.md';s=p.read_text(encoding='utf-8-sig')
s=s.replace('و13 بقيت دون كاتب حالي واضح. خمسة من هذه الملفات الـ13 لا تملك حتى سجل إنشاء Git محلياً؛ أما البقية فلها أثر تاريخي لكن كود التوليد غير محسوم.','و10 بقيت دون كاتب حالي قابل للتأكيد: خمسة بلا سجل إنشاء Git محلي، وأربعة لها أثر تاريخي للمنتج لكن كود التوليد غير محسوم، وواحد كان له كاتب تاريخي لم يعد موجوداً في النسخة الحالية.')
p.write_text(s,encoding='utf-8')
r=Path('catalog/analysis_group_register.csv');d=pd.read_csv(r,dtype=str).fillna('');i=d.index[d.group_id=='precipitation_cross_product_validation'][0]
d.at[i,'completed_analysis']=d.at[i,'completed_analysis'].replace('و13 بقيت دون كاتب حالي واضح (منها 5 بلا أثر Git محلي).','و10 بقيت دون كاتب حالي قابل للتأكيد: 5 بلا أثر Git محلي، و4 لها أثر تاريخي دون كود توليد محسوم، و1 لها كاتب تاريخي غير موجود حالياً.')
d.at[i,'gaps']=d.at[i,'gaps'].replace('و13 غير محسومة؛ 5 من غير المحسومة بلا سجل إنشاء Git محلي.','و10 دون كاتب حالي قابل للتأكيد؛ 5 بلا سجل Git، و4 لها أثر تاريخي دون كود التوليد، و1 كاتبها التاريخي غير موجود حالياً.')
d.to_csv(r,index=False,encoding='utf-8-sig')
l=Path('catalog/analysis_group_file_links.csv')
with l.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f));fields=list(rows[0])
for q in [p,r,l,Path('catalog/file_inventory.csv')]:
 if not q.exists():continue
 ip=Path('catalog/file_inventory.csv')
 if q==ip:continue
 with ip.open(encoding='utf-8-sig',newline='') as f:inv=list(csv.DictReader(f));ifields=list(inv[0])
 st=q.stat();rel=q.as_posix();v={'path':rel,'area':rel.split('/')[0],'folder':q.parent.as_posix(),'name':q.name,'extension':q.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(q.read_bytes()).hexdigest()};old=next((x for x in inv if x['path']==rel),None)
 if old:old.update(v)
 else:inv.append(v)
 with ip.open('w',encoding='utf-8-sig',newline='') as f:ww=csv.DictWriter(f,fieldnames=ifields);ww.writeheader();ww.writerows(inv)
print('corrected unresolved count to 10')
