from pathlib import Path
s=Path('src/analyze_chirps_imerg_native_grid.py').read_text(encoding='utf-8-sig').splitlines()
for i,l in enumerate(s,1):
 if i>=90:print(f'{i}: {l}')
