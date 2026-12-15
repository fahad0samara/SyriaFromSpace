from pathlib import Path
import re,json
root=Path('.');targets=[]
for p in (root/'src').glob('*.py'):
 s=p.read_text(encoding='utf-8-sig',errors='replace')
 if any(k in p.name.lower() for k in ['imerg','merra','nasa_power']):
  reads=sorted(set(re.findall(r"(?:read_csv|read_json|open_dataset|open_rasterio|rasterio\.open)\(\s*([^\n]{1,180})",s)))
  writes=sorted(set(re.findall(r"(?:to_csv|to_json|savefig|write_text|to_file)\(\s*([^\n]{1,180})",s)))
  targets.append({'script':p.as_posix(),'reads':reads,'writes':writes,'lines':len(s.splitlines())})
Path('outputs/work/imerg_recovery_20261215/script_io_map.json').write_text(json.dumps(targets,indent=2,ensure_ascii=False),encoding='utf-8')
for x in targets:
 print('\nSCRIPT',x['script'],'lines',x['lines']);print(' READS');[print('  ',z) for z in x['reads']];print(' WRITES');[print('  ',z) for z in x['writes']]
for fn in ['outputs/reports/imerg_v07b_download_manifest_full_period.json','outputs/reports/imerg_v07b_download_manifest.json']:
 d=json.loads(Path(fn).read_text(encoding='utf-8-sig'));print('\nMANIFEST',fn,'keys',list(d),'files',len(d.get('files',[])))
 for x in d.get('files',[])[:3]:print('SAMPLE',x)
 print('EXISTING',sum(Path(x['path']).exists() for x in d.get('files',[])),'TOTAL_BYTES',sum(x.get('size_bytes',0) for x in d.get('files',[])))
