from pathlib import Path
import csv,hashlib
from datetime import datetime,timezone
for rel in ['docs/STATUS.md','data/external/gpm_imerg_final_v07b/README.md','catalog/analysis_group_register.csv','catalog/analysis_group_file_links.csv','catalog/datasets.csv','catalog/dataset_source_details.csv']:
 p=Path(rel);p.write_text(p.read_text(encoding='utf-8-sig').rstrip()+'\n',encoding='utf-8')
ip=Path('catalog/file_inventory.csv')
with ip.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f));fields=list(rows[0])
for rel in ['docs/STATUS.md','data/external/gpm_imerg_final_v07b/README.md','catalog/analysis_group_register.csv','catalog/analysis_group_file_links.csv','catalog/datasets.csv','catalog/dataset_source_details.csv']:
 p=Path(rel);st=p.stat();v={'path':rel,'area':rel.split('/')[0],'folder':p.parent.as_posix(),'name':p.name,'extension':p.suffix,'size_bytes':str(st.st_size),'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};x=next((x for x in rows if x['path']==rel),None)
 if x:x.update(v)
 else:rows.append(v)
with ip.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
# Verify raw manifest, isolated CHIRPS input count, catalog paths and output immutability.
import json
m=json.loads(Path('outputs/reports/imerg_v07b_download_manifest.json').read_text(encoding='utf-8-sig'))
assert all(Path(x['path']).stat().st_size==x['size_bytes'] and hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256'] for x in m['files'])
assert len(list(Path('outputs/work/imerg_recovery_20261215/chirps_monthly_inputs').glob('CHIRPS_*.tif')))==15
links=__import__('pandas').read_csv('catalog/analysis_group_file_links.csv').fillna('');g=links[links.group_id=='precipitation_cross_product_validation'];missing=[p for p in g.file_path if not Path(p).exists()];print('GROUP_LINKS',len(g),'MISSING',len(missing));print('CLASSES',g.product_class.value_counts().to_dict());print('STATUS',__import__('pandas').read_csv('catalog/analysis_group_register.csv').set_index('group_id').loc['precipitation_cross_product_validation','record_status'])
