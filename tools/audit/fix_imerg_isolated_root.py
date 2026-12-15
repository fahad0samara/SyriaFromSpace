from pathlib import Path
p=Path('tools/audit/rebuild_imerg_native_grid_isolated.py');s=p.read_text(encoding='utf-8-sig').replace('ROOT=Path(__file__).resolve().parents[1]','ROOT=Path(__file__).resolve().parents[2]');p.write_text(s,encoding='utf-8');print('ROOT patched to project root')
