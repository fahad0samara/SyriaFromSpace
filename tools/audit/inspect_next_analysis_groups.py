import pandas as pd
p='catalog/analysis_group_register.csv';d=pd.read_csv(p).fillna('')
print('REGISTER COLUMNS',list(d.columns),'ROWS',len(d))
print(d.to_string(index=False))
print('\nLINK GROUP COUNTS')
l=pd.read_csv('catalog/analysis_group_file_links.csv').fillna('')
print(l.groupby(['group_id','product_class']).size().to_string())
print('\nGIT STATUS')
import subprocess
r=subprocess.run(['git','status','--short'],capture_output=True,text=True);print(r.stdout[:10000])
