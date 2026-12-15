import pandas as pd,pathlib
for f in ['catalog/analysis_group_register.csv','catalog/analysis_group_file_links.csv']:
 d=pd.read_csv(f); print(f,list(d.columns));
 if 'relationship_status' in d: print('REL',d.relationship_status.value_counts().head(15).to_dict())
 if 'product_class' in d: print('CLASS',d.product_class.value_counts().head(15).to_dict())
print('REPORT_FIRST_LINE',pathlib.Path('outputs/work/imerg_recovery_20261215/FULL_PERIOD_PRODUCT_VALUE_REVIEW_AR.md').read_text(encoding='utf-8').splitlines()[0])
