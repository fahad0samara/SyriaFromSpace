from pathlib import Path
import pandas as pd, rasterio
ROOT=Path('.')
report=ROOT/'outputs/reports'
dem_dir=ROOT/'data/external/copernicus_dem_glo30_extremes'
points=pd.read_csv(report/'chirps_nasa_power_merra2_point_month_comparison.csv')[['lon','lat']].drop_duplicates().sort_values(['lat','lon']).reset_index(drop=True)
tiles=[]
for p in sorted(dem_dir.glob('*.tif')):
    with rasterio.open(p) as ds:
        tiles.append({'path':p,'name':p.name,'bounds':ds.bounds,'crs':str(ds.crs)})
rows=[]
for r in points.itertuples(index=False):
    matches=[t for t in tiles if t['bounds'].left<=r.lon<t['bounds'].right and t['bounds'].bottom<=r.lat<t['bounds'].top]
    rows.append({'lon':r.lon,'lat':r.lat,'dem_tile':matches[0]['name'] if len(matches)==1 else None,'dem_tile_match_count':len(matches),'dem_coverage_status':'covered' if len(matches)==1 else ('not_covered' if len(matches)==0 else 'ambiguous')})
out=pd.DataFrame(rows)
if len(out)!=76 or (out.dem_tile_match_count>1).any(): raise ValueError('Unexpected DEM coverage assignment')
out.to_csv(report/'three_product_sample_dem_tile_coverage.csv',index=False)
covered=int((out.dem_coverage_status=='covered').sum())
summary={'sample_locations':len(out),'covered_locations':covered,'uncovered_locations':len(out)-covered,'coverage_pct':100*covered/len(out),'available_dem_tiles':len(tiles),'dem_tile_names':'; '.join(t['name'] for t in tiles),'interpretation':'Coverage is insufficient for sample-wide elevation stratification; no elevation association analysis was conducted.'}
pd.DataFrame([summary]).to_csv(report/'three_product_sample_dem_coverage_summary.csv',index=False)
print(summary)
print('Coverage by latitude:')
print(out.assign(covered=out.dem_coverage_status.eq('covered')).groupby('lat').agg(locations=('lon','size'),covered=('covered','sum')).to_string())
