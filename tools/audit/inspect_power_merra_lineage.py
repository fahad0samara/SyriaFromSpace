import pandas as pd,pathlib,json
L=pd.read_csv('catalog/analysis_group_file_links.csv')
for pat in ['merra2','nasa_power']:
 d=L[L.file_path.str.contains(pat,case=False,na=False)]
 print('\nPATTERN',pat,'n',len(d)); print(d[['file_role','file_path','relationship_status','product_class']].to_string(index=False,max_rows=160))
print('\nDOCS')
for p in pathlib.Path('docs').glob('*merra*'):
 print('\n',p); print(p.read_text(encoding='utf-8',errors='replace')[:4000])
