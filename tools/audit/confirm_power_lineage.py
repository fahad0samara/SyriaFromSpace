from pathlib import Path
import pandas as pd,json,hashlib
for fn in ['src/compare_chirps_nasa_power_merra2_monthly.py','src/download_nasa_power_merra2_syria_grid.py','src/analyze_chirps_imerg_merra2_three_product_consensus.py','src/analyze_chirps_nasa_power_merra2_seasonal.py']:
 p=Path(fn);print('\n###',fn);print(p.read_text(encoding='utf-8-sig'))
for d in ['data/external/nasa_power_merra2_monthly_syria','data/external/nasa_power_merra2_points']:
 p=Path(d);fs=list(p.glob('*.json')) if p.exists() else [];print('\nDIR',d,'count',len(fs),'bytes',sum(x.stat().st_size for x in fs));
 if fs:
  x=json.loads(fs[0].read_text(encoding='utf-8-sig'));print('SAMPLE',fs[0].name,'header',x.get('header'),'parameter',list(x.get('properties',{}).get('parameter',{})))
# Product group outputs source exact writer and readers
for f in ['outputs/reports/chirps_nasa_power_merra2_point_month_comparison.csv','outputs/reports/nasa_power_merra2_monthly_syria_grid.csv','outputs/reports/chirps_merra2_wet_season_metrics.csv','outputs/reports/chirps_merra2_wet_season_point_totals.csv']:
 p=Path(f);d=pd.read_csv(p);print('PRODUCT',f,'rows',len(d),'columns',list(d.columns))
