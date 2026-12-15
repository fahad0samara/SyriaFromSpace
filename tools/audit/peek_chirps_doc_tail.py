from pathlib import Path
for f in ['docs/STATUS.md','docs/CHIRPS_V3_RNL_SPATIAL_EVENT_NDVI.md']:
 p=Path(f); lines=p.read_text(encoding='utf-8-sig').splitlines();print('\n###',f,'last lines',len(lines));
 for i,l in enumerate(lines[-30:],len(lines)-29):print(i,l)
