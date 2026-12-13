import csv,json,sys,time
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Geod
R=Path(sys.argv[1]); inv=json.loads((R/"wapor_v3_syria_monthly_archive_inventory_v1.json").read_text(encoding="utf-8"))
geod=Geod(ellps="WGS84")
assets={(a["component"],a["month"]):a for a in inv["assets"]}
months=sorted({a["month"] for a in inv["assets"]})
out=[]
for c in ["AETI","E","I","T"]:
 for mi,month in enumerate(months,1):
  a=assets[(c,month)]
  with rasterio.open(a["local_path"]) as ds:
   tr=ds.transform; height,width=ds.height,ds.width
   row_area=np.empty(height,dtype=np.float64)
   for row in range(height):
    x0=tr.c; x1=x0+tr.a
    y1=tr.f+row*tr.e; y0=y1+tr.e
    area,per=geod.polygon_area_perimeter([x0,x1,x1,x0],[y1,y1,y0,y0])
    row_area[row]=abs(area)
   weighted_sum=0.0; valid_area=0.0; count=0; raw_min=32767; raw_max=-32768
   for y in range(0,height,128):
    n=min(128,height-y)
    block=ds.read(1,window=((y,y+n),(0,width)))
    valid=block!=ds.nodata
    if not valid.any(): continue
    values=block.astype(np.float64)*0.1
    weights=row_area[y:y+n,None]
    weighted_sum+=float(np.sum(values[valid]*np.broadcast_to(weights,values.shape)[valid],dtype=np.float64))
    valid_area+=float(np.sum(np.broadcast_to(weights,values.shape)[valid],dtype=np.float64))
    count+=int(valid.sum())
    raw_min=min(raw_min,int(block[valid].min()));raw_max=max(raw_max,int(block[valid].max()))
   out.append({"component":c,"month":month,"area_weighted_mean_mm_month":weighted_sum/valid_area,"valid_pixels":count,"valid_area_km2":valid_area/1e6,"raw_min":raw_min,"raw_max":raw_max,"scale_factor":0.1,"unit":"mm/month","weighting":"WGS84 geodesic pixel area"})
  print("SERIES",c,month,round(out[-1]["area_weighted_mean_mm_month"],4),"mm/month",out[-1]["valid_pixels"],flush=True)
 with (R/f"wapor_{c.lower()}_syria_monthly_national_series_v1.csv").open("w",newline="",encoding="utf-8-sig") as f:
  w=csv.DictWriter(f,fieldnames=list(out[-84]));w.writeheader();w.writerows(out[-84:])
with (R/"wapor_v3_syria_monthly_national_series_v1.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
summary={"status":"complete","rows":len(out),"months":len(months),"components":["AETI","E","I","T"],"weighting":"WGS84 geodesic area per EPSG:4326 raster pixel","unit":"mm/month","first_month":months[0],"last_month":months[-1],"valid_pixel_counts_by_component":{c:sorted({x["valid_pixels"] for x in out if x["component"]==c}) for c in ["AETI","E","I","T"]},"csv":"wapor_v3_syria_monthly_national_series_v1.csv"}
(R/"wapor_v3_syria_monthly_national_series_v1.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
print("SUMMARY",json.dumps(summary),flush=True)
