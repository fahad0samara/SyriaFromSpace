import csv,datetime,collections
from pathlib import Path
from pystac_client import Client
ROOT=Path(__file__).resolve().parents[1]
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
s=cat.search(collections=['modis-13Q1-061'],bbox=[35,32,43,38],datetime='2001-10-01/2025-04-30',limit=500)
items=list(s.items()); chosen={}
for i in items:
 if not i.id.startswith('MOD13Q1.'): continue
 tile=(i.properties.get('modis:horizontal-tile'),i.properties.get('modis:vertical-tile'))
 if tile not in [(20,5),(21,5)]: continue
 d=i.properties.get('start_datetime')
 if not d: continue
 dt=datetime.datetime.fromisoformat(d.replace('Z','+00:00'))
 if dt.month not in [10,11,12,1,2,3,4]: continue
 season=f'{dt.year}-{dt.year+1}' if dt.month>=10 else f'{dt.year-1}-{dt.year}'
 if not ('2001-2002'<=season<='2024-2025'): continue
 k=(season,tile,dt.strftime('%Y-%m-%d'))
 if k not in chosen or i.properties.get('created','')>chosen[k].properties.get('created',''): chosen[k]=i
out=ROOT/'outputs/reports/modis_scene_manifest.csv'
with out.open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=['season','tile','date','item_id','platform','cloud_cover','created','ndvi_asset','qa_asset'])
 w.writeheader()
 for (season,tile,day),i in sorted(chosen.items()):
  w.writerow({'season':season,'tile':f'h{tile[0]}v{tile[1]}','date':day,'item_id':i.id,'platform':i.properties.get('platform'),'cloud_cover':i.properties.get('eo:cloud_cover'),'created':i.properties.get('created'),'ndvi_asset':'250m_16_days_NDVI','qa_asset':'250m_16_days_VI_Quality'})
 print('items',len(items),'selected',len(chosen),'seasons',len(set(k[0] for k in chosen)), 'manifest',out,flush=True)
