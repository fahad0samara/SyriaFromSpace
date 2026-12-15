from pathlib import Path
import pandas as pd,json
b=Path('outputs/work/imerg_recovery_20261215')
d=pd.read_csv(b/'full_period_product_value_register.csv')
a=json.loads((b/'full_period_product_value_audit.json').read_text(encoding='utf-8'))
assert len(d)==22 and d['exists'].all() and len(a['missing_products'])==0
assert (d.sha256.str.len()==64).all()
print('VALUE_REGISTER_QA=PASS; products=',len(d),'all_present=',d.exists.all(),'hashes=',d.sha256.notna().all())
