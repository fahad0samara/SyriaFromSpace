from pathlib import Path
for base in ['data/processed/chirps_codab_monthly','data/processed/chirps_codab_winter']:
 p=Path(base);print('\n',base)
 for x in p.iterdir():print(x.name,x.stat().st_size if x.is_file() else 'DIR')
for f in ['src/build_monthly_climate_vegetation.py','src/compare_chirps_imerg_full_syria_15months.py','src/compare_chirps_imerg_spatial_15months.py']:
 p=Path(f);s=p.read_text(encoding='utf-8-sig');print('\n###',f,'len',len(s));
 for i,l in enumerate(s.splitlines()[:180],1):print(f'{i}: {l}')
