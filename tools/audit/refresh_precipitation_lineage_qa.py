from pathlib import Path
import pandas as pd,json,csv,hashlib
from datetime import datetime,timezone
w=Path('outputs/work/imerg_recovery_20261215');lineage=pd.read_csv(w/'precipitation_product_lineage.csv',dtype=str).fillna('');counts=lineage.writer_status.value_counts().to_dict()
q=w/'power_merra2_source_chain_qa.json';obj=json.loads(q.read_text(encoding='utf-8-sig'));obj['summary']['writer_status_counts_final']=counts;obj['summary']['writer_status_counts_note']='Finalized after separating production src writers from isolated audit rebuilds and classifying five MERRA-2 legacy orphan outputs.';q.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
# Update lineage review count block and add QA result
p=w/'PRECIPITATION_PRODUCT_LINEAGE_REVIEW_AR.md';s=p.read_text(encoding='utf-8-sig')
start=s.find('## توزيع حالة كاتب المنتج');end=s.find('## سلسلة NASA POWER / MERRA-2 المؤكدة')
if start>=0 and end>start:
 block='## توزيع حالة كاتب المنتج\n\n'+''.join(f'- `{k}`: {v}\n' for k,v in counts.items())+'\n'
 s=s[:start]+block+s[end:]
s += '\n## اختبارات المنتجات الأساسية\n\nشُغّلت اختبارات الشبكة الأصلية لـIMERG، وأحداث الشبكة الأصلية، وتوافق أحداث CHIRPS/IMERG، وتشخيصات IMERG، وتحويل تراكم الهطول الشهري: **20 اختباراً ناجحاً**، وتحذير Deprecation واحد من مكتبة dateutil. هذه اختبارات كود/منطق، ولا تعني إعادة إنتاج المنتجات الطويلة المفقودة.\n\n## فحوص سلامة المنتجات القصيرة\n\n- المقارنة الشاملة 15 شهراً: 111,420 صفاً = 7,428 خلية × 15 شهراً، دون صفوف مكررة أو قيم مفقودة.\n- المقارنة على شبكة IMERG الأصلية: 26,820 صفاً = 1,788 خلية × 15 شهراً، دون تكرار أو قيم مفقودة.\n- مقاييس الشهر: 15 صفاً، شهر واحد لكل فترة.\n- ملخص الخلايا: 1,788 خلية.\n- ملخصات الأحداث/التشخيصات: عدد الصفوف متسق مع عتبات/أشهر/مقاييس التحليل؛ القيم المفقودة في جداول episode-level تخص الحالات التي لا يوجد فيها حدث أو لا يمكن تعريف onset/peak، وليست بالضرورة خطأ إدخال.\n- تقرير إعادة الإنتاج السابق يؤكد تطابق المنتجات الأساسية المعاد بناؤها ضمن 1e-6 مع المنتجات التاريخية، مع عدم تعديل مجلد الإنتاج.\n'
p.write_text(s,encoding='utf-8')
# refresh inventory for changed files and core audit scripts
ip=Path('catalog/file_inventory.csv')
with ip.open(encoding='utf-8-sig',newline='') as f:inv=list(csv.DictReader(f));fields=list(inv[0])
for p in [q,w/'precipitation_product_lineage.csv',w/'PRECIPITATION_PRODUCT_LINEAGE_REVIEW_AR.md',Path('catalog/analysis_group_register.csv'),Path('catalog/analysis_group_file_links.csv')]:
 st=p.stat();rel=p.as_posix();v={'path':rel,'area':rel.split('/')[0],'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};old=next((x for x in inv if x['path']==rel),None)
 if old:old.update(v)
 else:inv.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as f:ww=csv.DictWriter(f,fieldnames=fields);ww.writeheader();ww.writerows(inv)
print('FINAL_COUNTS',counts)
