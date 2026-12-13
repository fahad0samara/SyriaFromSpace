import urllib.request,json,urllib.error
base="http://127.0.0.1:8008"
def get(p):
 with urllib.request.urlopen(base+p,timeout=60) as r: return json.loads(r.read().decode("utf-8"))["data"]
for comp in ("AETI","E","I","T"):
 d=get(f"/api/wapor/admin-series?level=ADM1&code=SYR.012&component={comp}")
 assert d["count"]==84 and d["rows"][0]["month"]=="2018-01" and d["rows"][-1]["month"]=="2024-12"
 print("COMPONENT_OK",comp,d["name"],"mean",round(sum(x["area_weighted_mean"] for x in d["rows"])/84,4),"coverage",round(d["rows"][0]["coverage_pct"],3))
for lev,code in (("ADM1","SYR.012"),("ADM2","SYR.012.001"),("ADM3","SYR.012.001.001")):
 d=get(f"/api/wapor/admin-series?level={lev}&code={code}&component=T")
 print("LEVEL_OK",lev,d["count"],d["name"],d["rows"][0]["area_weighted_mean"])
for p in ("/api/provenance","/api/lineage","/api/governance"):
 d=get(p); print("ENDPOINT_OK",p,"records",len(d) if isinstance(d,list) else len(d))
u="http://127.0.0.1:8009/"
with urllib.request.urlopen(u,timeout=30) as r:
 html=r.read().decode("utf-8"); print("UI_HTTP",r.status,"admin panel", "waporAdminSeriesPanel" in html,"chart fn","loadWaporAdminSeries" in html,"export fn","exportWaporAdminSeriesCsv" in html)
assert "waporAdminSeriesPanel" in html and "loadWaporAdminSeries" in html
