from pathlib import Path
import csv,hashlib
from datetime import datetime,timezone
p=Path('docs/STATUS.md');p.write_text(p.read_text(encoding='utf-8-sig').rstrip()+'\n',encoding='utf-8')
ip=Path('catalog/file_inventory.csv')
with ip.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f));fields=list(rows[0])
for rel in ['docs/STATUS.md','catalog/datasets.csv','catalog/dataset_source_details.csv','catalog/analysis_group_register.csv','catalog/analysis_group_file_links.csv','data/external/gpm_imerg_final_v07b/README.md']:
 q=Path(rel);st=q.stat();v={'path':rel,'area':rel.split('/')[0],'folder':q.parent.as_posix(),'name':q.name,'extension':q.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(q.read_bytes()).hexdigest()};old=next((x for x in rows if x['path']==rel),None)
 if old:old.update(v)
 else:rows.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
