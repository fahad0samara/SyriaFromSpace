import json,urllib.request,hashlib,time
from pathlib import Path
m=json.loads(Path('outputs/reports/imerg_v07b_download_manifest.json').read_text(encoding='utf-8-sig'))
x=m['files'][0];url=x['source_url'];dest=Path('outputs/work/imerg_recovery_test')/(Path(x['path']).name+'.part');dest.parent.mkdir(parents=True,exist_ok=True)
req=urllib.request.Request(url,method='HEAD',headers={'User-Agent':'SyriaFromSpace-data-recovery/1.0'})
try:
 with urllib.request.urlopen(req,timeout=45) as r:print('HEAD',r.status,'length',r.headers.get('Content-Length'),'type',r.headers.get('Content-Type'))
except Exception as e:print('HEAD_ERROR',repr(e))
try:
 req=urllib.request.Request(url,headers={'User-Agent':'SyriaFromSpace-data-recovery/1.0'})
 h=hashlib.sha256();n=0;t=time.time()
 with urllib.request.urlopen(req,timeout=90) as r, dest.open('wb') as f:
  while True:
   b=r.read(1024*1024)
   if not b:break
   f.write(b);h.update(b);n+=len(b)
 print('GET',n,'expected',x['size_bytes'],'sha256',h.hexdigest(),'expected_sha256',x['sha256'],'seconds',round(time.time()-t,1),'match',n==x['size_bytes'] and h.hexdigest()==x['sha256'])
except Exception as e:print('GET_ERROR',repr(e))
