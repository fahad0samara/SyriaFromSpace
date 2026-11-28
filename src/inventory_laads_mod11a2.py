import concurrent.futures, csv, datetime as dt, json, re, time
from pathlib import Path
import requests

BASE = 'https://ladsweb.modaps.eosdis.nasa.gov/api/v2/content/archives'
REGION = '[BBOX]W35.5 N37.4 E42.4 S32.3'
TILES = ('h20v05', 'h21v05')
PATTERN = re.compile(r'<a href="([^"]+)">([^<]+\.hdf)</a></td><td>File</td><td>(\d+)</td>', re.I)
OUT = Path('outputs/reports'); OUT.mkdir(parents=True, exist_ok=True)
CACHE = OUT / 'mod11a2_laads_inventory_cache.jsonl'

def targets():
    out=[]
    for start_year in range(2001,2025):
        season=f'{start_year}-{str(start_year+1)[-2:]}'
        for year,doys in ((start_year,range(273,362,8)),(start_year+1,range(1,114,8))):
            for doy in doys:
                date=dt.date(year,1,1)+dt.timedelta(days=doy-1)
                out.append({'season':season,'year':year,'doy':doy,'date':date.isoformat()})
    return out

def check(item):
    start=dt.date.fromisoformat(item['date']); end=start+dt.timedelta(days=7)
    params={'products':'MOD11A2','regions':REGION,'temporalRanges':f'{start.isoformat()}..{end.isoformat()}','page':1}
    err=''
    for attempt in range(4):
        try:
            r=requests.get(BASE,params=params,timeout=(20,60),headers={'User-Agent':'SyriaFromSpace-MOD11A2-inventory/1.1'})
            if r.status_code==200:
                matches=[]
                for href,name,size in PATTERN.findall(r.text):
                    if name.startswith(f"MOD11A2.A{item['year']}{item['doy']:03d}.") and any(f'.{tile}.061.' in name for tile in TILES):
                        matches.append({'name':name,'size':int(size),'href':href,'tile':next(t for t in TILES if f'.{t}.061.' in name)})
                return {**item,'http_status':200,'matches':matches,'error':''}
            err=f'HTTP_{r.status_code}'
            if r.status_code not in (429,500,502,503,504): break
        except Exception as e:
            err=type(e).__name__+':'+str(e)[:180]
        time.sleep(2*(attempt+1))
    return {**item,'http_status':0,'matches':[],'error':err}

items=targets(); print('EXPECTED_DATES',len(items),'EXPECTED_GRANULES',len(items)*2,'SEASONS',len(set(x['season'] for x in items)),flush=True)
cache={}
if CACHE.exists():
    for line in CACHE.read_text(encoding='utf-8').splitlines():
        try:
            x=json.loads(line); cache[x['date']]=x
        except Exception: pass
print('CACHED_DATES',len(cache),flush=True)
pending=[x for x in items if x['date'] not in cache]
with CACHE.open('a',encoding='utf-8') as f:
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures=[pool.submit(check,x) for x in pending]
        for i,fut in enumerate(concurrent.futures.as_completed(futures),1):
            result=fut.result(); cache[result['date']]=result
            f.write(json.dumps(result,ensure_ascii=False)+'\n'); f.flush()
            if i%50==0 or i==len(futures): print('INVENTORY_PROGRESS',i,'/',len(futures),'CACHED_TOTAL',len(cache),flush=True)

rows=[]
for item in items:
    res=cache.get(item['date'])
    if not res: res={**item,'http_status':0,'matches':[],'error':'NO_CACHE_RECORD'}
    for tile in TILES:
        found=[m for m in res['matches'] if m['tile']==tile]
        if not found:
            rows.append([item['season'],item['date'],item['year'],item['doy'],tile,'MISSING','',0,'',res['http_status'],res.get('error','')])
        else:
            for m in found:
                rows.append([item['season'],item['date'],item['year'],item['doy'],tile,'FOUND',m['name'],m['size'],m['href'],res['http_status'],''])

csv_path=OUT/'mod11a2_laads_inventory_2001_2025.csv'
with csv_path.open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['winter_season','composite_start','archive_year','doy','tile','status','filename','bytes','archive_url','http_status','error']); w.writerows(rows)
found_rows=[r for r in rows if r[5]=='FOUND']
missing_rows=[r for r in rows if r[5]=='MISSING']
date_both=sum(all(any(m['tile']==t for m in cache.get(x['date'],{}).get('matches',[])) for t in TILES) for x in items)
duplicate_groups=sum(sum(1 for m in cache.get(x['date'],{}).get('matches',[]) if m['tile']==t)>1 for x in items for t in TILES)
summary={'product':'MOD11A2.061','source':'NASA LAADS DAAC API-V2 archive search','study_winter_seasons':'2001-02 through 2024-25','expected_dates':len(items),'expected_granules':len(items)*2,'http_200_dates':sum(cache.get(x['date'],{}).get('http_status')==200 for x in items),'http_failed_dates':sum(cache.get(x['date'],{}).get('http_status')!=200 for x in items),'dates_with_both_tiles':date_both,'dates_missing_any_tile':len(items)-date_both,'granule_rows_found':len(found_rows),'missing_tile_rows':len(missing_rows),'duplicate_tile_groups':duplicate_groups,'csv':str(csv_path),'cache':str(CACHE)}
json_path=OUT/'mod11a2_laads_inventory_2001_2025.json'; json_path.write_text(json.dumps(summary,indent=2),encoding='utf-8')
print('INVENTORY_SUMMARY',json.dumps(summary),flush=True)
