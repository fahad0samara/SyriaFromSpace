import json
from pathlib import Path
p=Path('outputs/reports/imerg_v07b_download_manifest.json');m=json.loads(p.read_text(encoding='utf-8-sig'))
print('TOP_KEYS',list(m));print('BASE', {k:v for k,v in m.items() if k!='files'})
for x in m['files']:
 print(json.dumps(x,ensure_ascii=False))
