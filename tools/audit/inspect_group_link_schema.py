import pandas as pd
for f in ['catalog/analysis_group_file_links.csv','catalog/analysis_group_register.csv']:
 d=pd.read_csv(f).fillna('');print('\n',f,list(d.columns));print(d.head(12).to_string(index=False))
print('\nSCRIPT TEST COUNTS')
from pathlib import Path
for base in ['src','tests']:
 fs=[p for p in Path(base).glob('*.py') if any(k in p.name.lower() for k in ['imerg','merra2','nasa_power'])]
 print(base,len(fs));print('\n'.join(p.as_posix() for p in sorted(fs)))
