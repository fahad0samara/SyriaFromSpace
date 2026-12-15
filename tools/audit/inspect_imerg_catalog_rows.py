import pandas as pd
for f in ['catalog/datasets.csv','catalog/dataset_source_details.csv','catalog/file_inventory.csv']:
 d=pd.read_csv(f,dtype=str).fillna('');print('\n',f,list(d.columns),d.shape)
 mask=d.astype(str).apply(lambda c:c.str.contains('IMERG|gpm_imerg',case=False,na=False)).any(axis=1)
 print(d[mask].head(20).to_string(index=False))
