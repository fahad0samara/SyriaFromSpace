from pathlib import Path
from collections import Counter
for base in ['data','outputs']:
 ps=list(Path(base).rglob('*.tif'));print(base,'tif count',len(ps));
 for p in ps[:80]:print(p,p.stat().st_size)
