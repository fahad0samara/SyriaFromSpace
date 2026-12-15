from pathlib import Path
import pandas as pd,collections,json
root=Path('.')
files=[]
for base in [root/'outputs/reports',root/'outputs/figures',root/'web',root/'docs']:
 if base.exists():
  for p in base.rglob('*'):
   if p.is_file() and any(k in p.name.lower() for k in ['imerg','merra','nasa_power','chirps_merra','chirps_imerg']):files.append(p)
print('OUTPUT_FILES',len(files))
for p in sorted(files):print(p.as_posix(),p.stat().st_size)
# inspect catalog roles and file linkage grouping
links=pd.read_csv(root/'catalog/analysis_group_file_links.csv',dtype=str).fillna('');g=links[links.group_id=='precipitation_cross_product_validation']
print('\nPRODUCT_CLASSES',g.product_class.value_counts().to_dict())
print('\nFILE_ROLES',g.file_role.value_counts().to_dict())
# identify all candidate scripts registered in links
for _,r in g[g.file_path.str.endswith('.py')].iterrows():
 p=root/r.file_path
 print('SCRIPT',r.product_class,r.relationship_status,p.as_posix(),p.stat().st_size if p.exists() else 'MISSING')
