import requests,json,time
from pystac_client import Client
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
for dt in ['2024-01-01/2024-12-31','2025-01-01/2025-12-31']:
 print('SEARCH',dt,flush=True)
 s=cat.search(collections=['modis-13Q1-061'],bbox=[35.0,32.0,43.0,38.0],datetime=dt,limit=5)
 its=list(s.items())
 print('items',len(its),flush=True)
 for i in its[:2]: print(i.id,i.datetime,list(i.assets.keys()),flush=True)
