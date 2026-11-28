from pathlib import Path
import json
import pandas as pd
import geopandas as gpd

ROOT = Path('.')
out = ROOT / 'web/assets/climate_intelligence'
out.mkdir(parents=True, exist_ok=True)

ndvi = pd.read_csv(ROOT/'outputs/reports/monthly_governorate_winter_seasons.csv')
lst = pd.read_csv(ROOT/'outputs/reports/modis_lst_governorate_winter_summary.csv')
ndvi['winter_season'] = ndvi['season_label'].astype(str)
data = ndvi.merge(lst, on=['adm1_pcode','adm1_name','winter_season'], how='left', validate='one_to_one')
# Retain all 24 seasons and all 14 governorates. Missing or incomplete values remain explicit.
cols = [
 'adm1_pcode','adm1_name','winter_season','valid_months','ndvi_winter_mean',
 'precipitation_monthly_mean_mm','day_lst_strict_mean_c','night_lst_strict_mean_c',
 'day_lst_review_mean_c','night_lst_review_mean_c','day_strict_qa_pct_of_valid',
 'night_strict_qa_pct_of_valid','day_detailed_review_pct_of_valid',
 'night_detailed_review_pct_of_valid','date_count','complete_dates','missing_dates',
 'season_data_status'
]
records = data[cols].replace({float('nan'): None}).to_dict(orient='records')
for r in records:
    for k,v in list(r.items()):
        if pd.isna(v) if not isinstance(v, (str, type(None))) else False:
            r[k] = None

g = gpd.read_file(ROOT/'data/external/hdx_cod_ab_syr/syr_admin1.geojson')[['adm1_name','adm1_pcode','geometry']].to_crs('EPSG:4326')
g['geometry'] = g.geometry.simplify(0.003, preserve_topology=True)
features = json.loads(g.to_json())['features']
for f in features:
    f['properties'] = {'adm1_name': f['properties']['adm1_name'], 'adm1_pcode': f['properties']['adm1_pcode']}
payload = {'metadata':{
 'title':'Syria Climate Intelligence',
 'boundary':'HDX/OCHA COD-AB Syria ADM1 v02; analytical reference only',
 'seasons':'2001-02 to 2024-25',
 'ndvi_source':'MODIS Terra MOD13Q1.061',
 'precipitation_source':'CHIRPS v3',
 'lst_source':'MODIS Terra MOD11A2.061',
 'lst_note':'Land-surface skin temperature, not 2-m air temperature',
 'incomplete_season':'2022-23; one missing composite date (2022-10-16); no interpolation',
 'strict_qa_note':'Strict-QA and detailed-review metrics are separate; Damascus strict acceptance is exceptionally low'
},'geojson':{'type':'FeatureCollection','features':features},'records':records}
path=out/'climate_intelligence.json'
path.write_text(json.dumps(payload, separators=(',',':'), ensure_ascii=False),encoding='utf-8')
print('records',len(records),'features',len(features),'bytes',path.stat().st_size)
print('missing statuses',data.season_data_status.value_counts(dropna=False).to_dict())
print('sample',records[-1])
