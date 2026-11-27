"""Paginated, country-polygon STAC inventory for winter-season candidate scenes."""
import csv,json,pathlib,datetime
from pystac_client import Client
ROOT=pathlib.Path(__file__).resolve().parents[1]
BOUNDARY=ROOT/"data"/"external"/"syria_boundary.geojson"
OUT=ROOT/"outputs"/"reports"/"winter_scene_inventory.csv"
geom=json.loads(BOUNDARY.read_text(encoding="utf-8"))["features"][0]["geometry"]
catalog=Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
collections=["landsat-c2-l2","sentinel-2-l2a"]
rows=[]
# Winter season spanning previous autumn and current spring; inventory (not image downloads).
for yr in range(2016,2026):
 start=f"{yr-1}-10-01"; end=f"{yr}-04-30"; label=f"{yr-1}-{yr}"
 for col in collections:
  try:
   search=catalog.search(collections=[col],intersects=geom,datetime=f"{start}/{end}",limit=100,query={"eo:cloud_cover":{"lt":40}})
   items=list(search.items())
   for it in items:
    p=it.properties
    rows.append({"winter":label,"collection":col,"id":it.id,"date":p.get("datetime"),"cloud_percent":p.get("eo:cloud_cover"),"platform":p.get("platform"),"mgrs_tile":p.get("s2:mgrs_tile") or p.get("landsat:scene_id"),"bbox":json.dumps(it.bbox),"assets":",".join(it.assets.keys())})
   print(label,col,"items",len(items))
  except Exception as e:
   print("ERROR",label,col,str(e))
OUT.parent.mkdir(parents=True,exist_ok=True)
with OUT.open("w",newline="",encoding="utf-8") as f:
 writer=csv.DictWriter(f,fieldnames=["winter","collection","id","date","cloud_percent","platform","mgrs_tile","bbox","assets"])
 writer.writeheader();writer.writerows(rows)
print("Saved inventory rows:",len(rows),"to",OUT)
