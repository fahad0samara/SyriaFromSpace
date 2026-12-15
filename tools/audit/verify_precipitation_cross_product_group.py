from pathlib import Path
import pandas as pd,hashlib
r=pd.read_csv('catalog/analysis_group_register.csv').fillna('');l=pd.read_csv('catalog/analysis_group_file_links.csv').fillna('');g='precipitation_cross_product_validation';x=l[l.group_id==g]
missing=[p for p in x.file_path if not Path(p).exists()]
print('GROUP_ROWS',len(r),'LINK_ROWS',len(x),'MISSING_PATHS',len(missing));print('\n'.join(missing[:20]))
# Check exact output hashes for all family products that are represented in inventory.
i=pd.read_csv('catalog/file_inventory.csv').fillna(''); inv={a.path:a.sha256 for a in i.itertuples()}
family=[p for p in Path('outputs').rglob('*') if p.is_file() and any(k in p.name.lower() for k in ['chirps_imerg','chirps_merra2','nasa_power_merra2'])]
noinv=[p.as_posix() for p in family if p.as_posix() not in inv]
bad=[p.as_posix() for p in family if p.as_posix() in inv and hashlib.sha256(p.read_bytes()).hexdigest()!=inv[p.as_posix()]]
print('OUTPUT_FAMILY',len(family),'NOT_IN_INVENTORY',len(noinv),'HASH_MISMATCH',len(bad));print('no inventory sample',noinv[:10]);print('hash mismatch',bad[:10])
print('GROUP STATUS',r.loc[r.group_id==g,['record_status','last_reviewed']].to_dict('records'))
