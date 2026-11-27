import requests
u='https://planetarycomputer.microsoft.com/api/stac/v1/collections'
r=requests.get(u,timeout=60); print('HTTP',r.status_code,flush=True); r.raise_for_status()
for c in r.json()['collections']:
 if 'modis' in c['id'].lower() or 'terra' in c['id'].lower(): print(c['id'],c.get('title'),flush=True)
