from pathlib import Path
import pandas as pd,json,hashlib,calendar
b=Path('outputs/work/imerg_recovery_20261215'); R=Path('outputs/reports'); src=Path('data/external/nasa_power_merra2_monthly_syria')
d=pd.read_csv(b/'power_merra2_product_value_register.csv'); a=json.loads((b/'power_merra2_product_value_audit.json').read_text(encoding='utf-8'))
assert len(d)==24 and d.exists.all() and d.sha256.str.fullmatch(r'[0-9a-f]{64}').all()
files=sorted(src.glob('*.json')); assert len(files)==76
inv=pd.read_csv('catalog/file_inventory.csv').set_index('path')
for f in files:
 rel=f.as_posix()
 assert rel in inv.index,rel
 assert hashlib.sha256(f.read_bytes()).hexdigest()==inv.loc[rel,'sha256'],rel
 x=json.loads(f.read_text(encoding='utf-8')); vals=x['properties']['parameter']['PRECTOTCORR']
 mm=[k for k in vals if len(k)==6 and k.isdigit() and not k.endswith('13')]
 yy=[k for k in vals if len(k)==6 and k.isdigit() and k.endswith('13')]
 assert len(mm)==300 and len(yy)==25,(f.name,len(mm),len(yy))
raw=pd.read_csv(R/'nasa_power_merra2_monthly_syria_grid.csv')
paired=pd.read_csv(R/'chirps_nasa_power_merra2_point_month_comparison.csv')
seas=pd.read_csv(R/'chirps_merra2_wet_season_point_totals.csv')
monthmet=pd.read_csv(R/'chirps_nasa_power_merra2_monthly_metrics.csv')
seasonmet=pd.read_csv(R/'chirps_merra2_wet_season_metrics.csv')
assert len(raw)==22800 and raw[['lon','lat','month']].drop_duplicates().shape[0]==22800
assert len(paired)==12768 and paired[['lon','lat','month']].drop_duplicates().shape[0]==12768
assert len(seas)==1824 and seas[['lon','lat','season_year']].drop_duplicates().shape[0]==1824
assert seas.n_months.eq(7).all() and len(monthmet)==168 and len(seasonmet)==24
# Validate monthly conversion in the paired panel.
pdmonth=pd.to_datetime(paired.month+'-01')
days=pd.Series([calendar.monthrange(x.year,x.month)[1] for x in pdmonth],index=paired.index)
err=(paired.power_precip_mm-paired.power_precip_mm_day*days).abs().max()
assert err<1e-8,err
boot=pd.read_csv(R/'chirps_merra2_terrain_spatial_block_bootstrap.csv')
assert len(boot)==12 and (boot.bootstrap_2_5pct<0).all() and (boot.bootstrap_97_5pct>0).all()
print('POWER_MERRA2_DEEP_QA=PASS')
print('source_json=76; source_monthly_values=22800; inventory_hashes=76/76')
print('power_grid=22800; paired_panel=12768; wet_season_panel=1824; monthly_summaries=168; seasonal_summaries=24')
print('monthly_accumulation_max_abs_error_mm=',err,'terrain_bootstrap_intervals_cross_zero=12/12')
