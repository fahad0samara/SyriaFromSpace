from pathlib import Path
for f in ['data/external/gpm_imerg_final_v07b/README.md','src/analyze_chirps_imerg_native_grid.py','src/analyze_chirps_imerg_native_diagnostics.py','src/analyze_chirps_imerg_native_grid_events.py']:
 p=Path(f);print('\n###',f,p.exists());
 if p.exists():
  s=p.read_text(encoding='utf-8-sig');print(s[:14000])
