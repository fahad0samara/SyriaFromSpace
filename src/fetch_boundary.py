import urllib.request,json,pathlib
url="https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson"
dest=pathlib.Path(__file__).resolve().parents[1]/"data"/"external"/"countries.geojson"
dest.parent.mkdir(parents=True,exist_ok=True)
try:
 urllib.request.urlretrieve(url,dest)
 data=json.loads(dest.read_text(encoding="utf-8"))
 matches=[f for f in data["features"] if f["properties"].get("ADMIN")=="Syria" or f["properties"].get("NAME")=="Syria"]
 if not matches: raise RuntimeError("Syria feature not found")
 out={"type":"FeatureCollection","features":matches}
 (dest.parent/"syria_boundary.geojson").write_text(json.dumps(out),encoding="utf-8")
 print("Boundary obtained:",dest.parent/"syria_boundary.geojson","features",len(matches))
 print("Review source/license/scale before use; Natural Earth is generalized cartographic boundary.")
except Exception as e: print("Boundary download failed:",e)
