from pystac_client import Client
from collections import Counter
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
for dt in ['2001-01-01/2001-12-31','2024-01-01/2024-12-31']:
 s=cat.search(collections=['modis-13Q1-061'],bbox=[35,32,43,38],datetime=dt,limit=1000)
 items=list(s.items()); print(dt,'count',len(items),'platforms',Counter(i.properties.get('platform') for i in items),flush=True)
 for i in items[:5]: print(i.id,i.properties.get('platform'),i.properties.get('datetime'),i.properties.get('proj:epsg'),i.assets['250m_16_days_NDVI'].href[:180],flush=True)
