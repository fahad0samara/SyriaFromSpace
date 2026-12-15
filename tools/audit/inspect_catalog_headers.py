import pandas as pd
for p in ['catalog/file_inventory.csv','catalog/analysis_group_file_links.csv']:
 d=pd.read_csv(p,nrows=3); print('\n',p,'COLS',list(d.columns)); print(d.head(2).to_string(index=False))
