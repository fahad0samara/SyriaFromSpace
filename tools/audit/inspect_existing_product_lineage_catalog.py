from pathlib import Path
import pandas as pd,json,hashlib,collections
for fn in ['catalog/products.csv','catalog/product_script_lineage.csv','catalog/dataset_processing_graph.csv','catalog/script_data_links.csv','catalog/datasets.csv','catalog/dataset_source_details.csv','catalog/lineage_summary.json','catalog/products_summary.json']:
 p=Path(fn);print('\nFILE',fn,'exists',p.exists())
 if p.exists():
  if p.suffix=='.json':print(p.read_text(encoding='utf-8-sig')[:3000])
  else:
   d=pd.read_csv(p,dtype=str).fillna('');print('shape',d.shape,'cols',list(d.columns));
   if 'path' in d.columns: col='path'
   elif 'product_path' in d.columns:col='product_path'
   elif 'output_path' in d.columns:col='output_path'
   else:col=None
   if col:
    x=d[d[col].str.contains('chirps_imerg|chirps_merra2|nasa_power_merra2',case=False,regex=True)];print(x.head(30).to_string(index=False))
