from pathlib import Path
import csv,re,collections,json,datetime
R=Path.cwd(); out=[]
for p in (R/'web').glob('*.html'):
 s=p.read_text(encoding='utf-8',errors='replace')
 refs=set(re.findall(r'''(?:src|href)\s*=\s*["']([^"']+)["']''',s,re.I))
 refs.update(re.findall(r'''["']([^"']+\.(?:csv|json|geojson|png|jpg|jpeg|webp|svg|tif|tiff|parquet)(?:\?[^"']*)?)["']''',s,re.I))
 # Filenames assigned to the HTML download attribute are generated client-side, not fetched as local assets.
 dynamic_downloads=set(re.findall(r'''\.download\s*=\s*["']([^"']+)["']''',s,re.I))
 refs.difference_update(dynamic_downloads)
 for ref in sorted(refs):
  if ref.startswith(('http:','https:','//','#','data:','javascript:')): continue
  clean=ref.split('?')[0].split('#')[0]
  if not clean: continue
  target=(p.parent/clean).resolve()
  exists=target.exists()
  out.append({'page':p.name,'reference':ref,'resolved_path':str(target.relative_to(R)) if str(target).startswith(str(R)) else str(target),'exists':exists,'kind':'file' if target.is_file() else ('directory' if target.is_dir() else 'missing')})
with (R/'catalog'/'web_reference_resolution.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=['page','reference','resolved_path','exists','kind']);w.writeheader();w.writerows(out)
missing=[x for x in out if not x['exists']]
(R/'catalog'/'web_reference_resolution_summary.json').write_text(json.dumps({'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'references':len(out),'missing':len(missing),'missing_items':missing},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'references':len(out),'missing':len(missing),'missing_by_page':dict(collections.Counter(x['page'] for x in missing))},ensure_ascii=False,indent=2))

# Keep central inventory summary synchronized with page-link QA.
summary_path=R/'catalog'/'inventory_summary.json'
if summary_path.exists():
 summary=json.loads(summary_path.read_text(encoding='utf-8'))
 summary['web_reference_count']=len(out)
 summary['web_reference_missing_count']=len(missing)
 summary['web_document_links_exist_under_docs']=sum(1 for x in missing if x['reference'].lower().endswith('.md') and (R/'docs'/x['reference']).exists())
 summary['generated_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 summary_path.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
