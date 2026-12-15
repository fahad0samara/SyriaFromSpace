from pathlib import Path
src=Path('src/analyze_chirps_imerg_native_grid.py').read_text(encoding='utf-8-sig')
print('SCRIPT_BYTES',len(src),'CHIRPS_INPUTS',[(m,Path(f'data/processed/chirps_codab_monthly/CHIRPS_{m}.tif').exists()) for m in ['2002-10','2002-11','2002-12','2003-01','2003-02','2003-03','2003-04','2012-12','2018-10','2018-11','2018-12','2019-01','2019-02','2019-03','2019-04']])
for needle in ["OUT=ROOT/'outputs/reports'","old=pd.read_csv(OUT/","write_text(json.dumps(summary","web/chirps-imerg-native-grid.png","CHIRPS_IMERG_NATIVE_GRID.md"]:print(needle,src.find(needle))
