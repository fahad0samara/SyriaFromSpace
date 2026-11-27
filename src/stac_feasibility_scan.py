"""STAC feasibility scan and open imagery discovery for Syria."""
import json, urllib.request, urllib.parse, datetime, csv, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs"/"reports"
OUT.mkdir(parents=True,exist_ok=True)
# Broad bounding box used only for catalogue discovery; precise country polygon to follow.
BBOX=[35.5,32.0,42.5,37.5]
API="https://planetarycomputer.microsoft.com/api/stac/v1/search"
COLLECTIONS=["landsat-c2-l2","sentinel-2-l2a"]
PERIODS=[("2015-01-01","2016-12-31"),("2020-01-01","2021-12-31"),("2024-01-01","2025-12-31")]
def query(collection,start,end):
    body={"collections":[collection],"bbox":BBOX,"datetime":start+"/"+end,"limit":100}
    req=urllib.request.Request(API,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","User-Agent":"SyriaFromSpace-open-data-research"})
    with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
results=[]
for collection in COLLECTIONS:
  for start,end in PERIODS:
    try:
      data=query(collection,start,end)
      items=data.get("features",[])
      # report first page counts; use next links paging for exhaustive results
      nextlink=next((x.get("href") for x in data.get("links",[]) if x.get("rel")=="next"),None)
      results.append({"collection":collection,"period":start+"/"+end,"first_page_items":len(items),"has_next_page":bool(nextlink),"sample_items":[{"id":i.get("id"),"date":i.get("properties",{}).get("datetime"),"cloud":i.get("properties",{}).get("eo:cloud_cover")} for i in items[:10]]})
    except Exception as e: results.append({"collection":collection,"period":start+"/"+end,"error":str(e)})
path=OUT/"stac_feasibility_scan.json"
path.write_text(json.dumps({"bbox":BBOX,"note":"Broad bounding box discovery only, not a country-clipped analysis. Results are first-page counts.","results":results},indent=2),encoding="utf-8")
print(json.dumps(results,indent=2))
print("Saved",path)
