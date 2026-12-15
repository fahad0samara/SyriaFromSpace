import json,urllib.request,hashlib,time,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
root=Path('.');manifest=json.loads(Path('outputs/reports/imerg_v07b_download_manifest.json').read_text(encoding='utf-8-sig'));files=manifest['files'];log=[]
def recover(x):
 dest=root/x['path'];dest.parent.mkdir(parents=True,exist_ok=True);part=dest.with_suffix(dest.suffix+'.download.part')
 if dest.exists():
  h=hashlib.sha256(dest.read_bytes()).hexdigest()
  if dest.stat().st_size==x['size_bytes'] and h==x['sha256']:return {'file':dest.as_posix(),'status':'already_verified','bytes':dest.stat().st_size,'sha256':h}
  return {'file':dest.as_posix(),'status':'existing_file_mismatch_not_overwritten','bytes':dest.stat().st_size,'sha256':h}
 h=hashlib.sha256();n=0;t=time.time()
 try:
  req=urllib.request.Request(x['source_url'],headers={'User-Agent':'SyriaFromSpace-data-recovery/1.0'})
  with urllib.request.urlopen(req,timeout=120) as r,part.open('wb') as f:
   while True:
    b=r.read(1024*1024)
    if not b:break
    f.write(b);h.update(b);n+=len(b)
  digest=h.hexdigest()
  if n!=x['size_bytes'] or digest!=x['sha256']:
   return {'file':dest.as_posix(),'status':'verification_failed_part_retained','bytes':n,'sha256':digest,'expected_bytes':x['size_bytes'],'expected_sha256':x['sha256']}
  os.replace(part,dest)
  return {'file':dest.as_posix(),'status':'downloaded_and_verified','bytes':n,'sha256':digest,'seconds':round(time.time()-t,1)}
 except Exception as e:
  return {'file':dest.as_posix(),'status':'download_error','error':repr(e),'partial_bytes':part.stat().st_size if part.exists() else 0}
with ThreadPoolExecutor(max_workers=3) as pool:
 futs=[pool.submit(recover,x) for x in files]
 for fut in as_completed(futs):
  x=fut.result();log.append(x);print(json.dumps(x,ensure_ascii=False),flush=True)
report={'retrieval_date':manifest['retrieval_date'],'completed_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'source_manifest':'outputs/reports/imerg_v07b_download_manifest.json','results':sorted(log,key=lambda x:x['file'])}
out=Path('outputs/work/imerg_recovery_20261215/recovery_report.json');out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print('SUMMARY',json.dumps({s:sum(1 for x in log if x['status']==s) for s in sorted(set(x['status'] for x in log))},ensure_ascii=False),flush=True)
