from pathlib import Path
import pandas as pd
p=Path('catalog/products.csv');d=pd.read_csv(p,dtype=str).fillna('');d=d[d.product_path.str.contains('chirps_imerg|chirps_merra2|nasa_power_merra2',case=False,regex=True)]
print('MATCHED_CATALOG_PRODUCTS',len(d));print('LINEAGE_STATUS',d.lineage_status.value_counts().to_dict());print('METADATA_STATUS',d.metadata_status.value_counts().to_dict())
for _,r in d.iterrows():
 scripts=[x.strip() for x in r.script_reference_candidates.split('|') if x.strip()]
 print(r.product_path,'|',r.lineage_status,'|',r.metadata_status,'|',len(scripts),'scripts:',','.join(scripts[:4]))
