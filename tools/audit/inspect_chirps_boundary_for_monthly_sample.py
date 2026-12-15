from pathlib import Path
for p in Path('data/external/hdx_cod_ab_syr').glob('*'):print(p,p.stat().st_size if p.is_file() else 'DIR')
import geopandas as gpd
for p in Path('data/external/hdx_cod_ab_syr').glob('*.geojson'):
 d=gpd.read_file(p);print('GEO',p,d.crs,len(d),d.columns.tolist());print(d.head(3).to_string())
