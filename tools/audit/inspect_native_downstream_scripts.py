from pathlib import Path
for f in ['src/analyze_chirps_imerg_native_diagnostics.py','src/analyze_chirps_imerg_native_grid_events.py']:
 s=Path(f).read_text(encoding='utf-8-sig');print('\n',f)
 for i,l in enumerate(s.splitlines(),1):
  if i<=20 or 'OUT/' in l or 'WEB/' in l or 'DOC/' in l or 'ROOT/' in l:print(i,l[:300])
