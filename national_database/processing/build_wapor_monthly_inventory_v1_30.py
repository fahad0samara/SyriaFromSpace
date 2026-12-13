from __future__ import annotations
import csv,json,hashlib,sys,datetime,collections,subprocess
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import Resampling

R=Path(__file__).resolve().parent
COMP=["AETI","E","I","T"]
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def main():
 docs={}; rows=[]; qa=[]; sample_stats={}; total_bytes=0
 for c in COMP:
  folder=R/"wapor_monthly_syria_archive"/c
  assets=[]
  files=sorted(folder.glob("*.tif"))
  mans=sorted(folder.glob("*.json"))
  if len(files)!=84 or len(mans)!=84: raise RuntimeError(f"{c}: TIFF/manifest counts {len(files)}/{len(mans)}")
  seen=set(); bytes_c=0; valid_set=set(); mins=[]; maxs=[]; samples=[]
  for f in files:
   mpath=f.with_suffix(".json"); m=json.loads(mpath.read_text(encoding="utf-8"))
   month=m["temporal_start"][:7]
   if month in seen: raise RuntimeError(f"{c}: duplicate month {month}")
   seen.add(month)
   if m["status"]!="verified" or m["unit"]!="mm/month" or m["scale_factor"]!=0.1 or m["stored_dtype"]!="int16": raise RuntimeError(f"{c} {month}: metadata invalid")
   if m["output_file"]!=str(f) or m["output_size_bytes"]!=f.stat().st_size or m["output_sha256"]!=sha(f): raise RuntimeError(f"{c} {month}: output integrity failure")
   if len(m["input_scenes"])!=3 or sum(x["dekad_days"] for x in m["input_scenes"])!=(datetime.date.fromisoformat(m["temporal_end"])-datetime.date.fromisoformat(m["temporal_start"])).days+1: raise RuntimeError(f"{c} {month}: dekad days do not cover calendar month")
   if any(x["sha256"]=="" for x in m["input_scenes"]): raise RuntimeError(f"{c} {month}: input checksum missing")
   with rasterio.open(f) as ds:
    if ds.crs.to_epsg()!=4326 or (ds.width,ds.height)!=(6925,5130) or ds.nodata!=-32768 or ds.dtypes[0]!="int16": raise RuntimeError(f"{c} {month}: raster metadata mismatch")
    if ds.tags().get("unit")!="mm/month" or ds.tags().get("scale_factor")!="0.1": raise RuntimeError(f"{c} {month}: raster tags mismatch")
    arr=ds.read(1,out_shape=(741,1000),resampling=Resampling.nearest,masked=True)
    x=arr.compressed().astype(np.float32)*0.1
    if x.size: samples.append(x); mins.append(float(x.min())); maxs.append(float(x.max()))
   bytes_c+=f.stat().st_size
   valid_set.add(int(m["valid_pixel_count"]))
   a={"component":c,"month":month,"temporal_start":m["temporal_start"],"temporal_end":m["temporal_end"],"local_path":str(f),"manifest_path":str(mpath),"asset_uri":f.resolve().as_uri(),"file_size_bytes":f.stat().st_size,"sha256":m["output_sha256"],"crs":m["crs"],"width_px":m["columns"],"height_px":m["rows"],"dtype":m["stored_dtype"],"nodata":m["nodata"],"scale_factor":m["scale_factor"],"add_offset":m["add_offset"],"unit":m["unit"],"valid_pixel_count":m["valid_pixel_count"],"raw_min":m["valid_raw_min"],"raw_max":m["valid_raw_max"],"input_scenes":m["input_scenes"],"boundary_sha256":m["boundary_sha256"],"formula":m["aggregation"]}
   assets.append(a); rows.append(a)
  if len(seen)!=84 or min(seen)!="2018-01" or max(seen)!="2024-12": raise RuntimeError(f"{c}: incomplete month coverage")
  if len(valid_set)!=1: raise RuntimeError(f"{c}: varying valid pixel count {valid_set}")
  sample=np.concatenate(samples)
  stats={"scenes":len(assets),"bytes":bytes_c,"unique_hashes":len({a["sha256"] for a in assets}),"valid_pixel_count":next(iter(valid_set)),"min_mm_month":min(mins),"max_mm_month":max(maxs),"sample_p50":float(np.percentile(sample,50)),"sample_p95":float(np.percentile(sample,95)),"sample_p98":float(np.percentile(sample,98)),"sample_p99":float(np.percentile(sample,99)),"sample_n":int(sample.size)}
  docs[c]={"inventory_version":"1.0","created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"product":"Syria national WaPOR v3 dekadal-to-monthly derived aggregation","component":c,"source_mapset":f"L2-{c}-D","derived_product_code":f"SFS-DERIVED-L2-{c}-M","period":["2018-01","2024-12"],"scene_count":84,"asset_role":"intermediate","crs":"EPSG:4326","dimensions":[6925,5130],"dtype":"int16","nodata":-32768,"scale_factor":0.1,"stored_integer_unit":"0.1 mm/month","unit":"mm/month","aggregation":"sum(dekadal raw integer * dekad duration days) * 0.1 mm/day","validity_rule":"all three dekads valid per pixel","boundary_sha256":"6ca86a38e2cd2574cdb3c3ebcae4b73f0bac18670e93d6cab2fd6cc57a6ef924","summary":stats,"assets":assets}
  (R/f"wapor_{c.lower()}_syria_monthly_inventory_v1.json").write_text(json.dumps(docs[c],ensure_ascii=False,indent=2),encoding="utf-8")
  with (R/f"wapor_{c.lower()}_syria_monthly_inventory_v1.csv").open("w",newline="",encoding="utf-8-sig") as f:
   w=csv.DictWriter(f,fieldnames=["component","month","temporal_start","temporal_end","local_path","manifest_path","asset_uri","file_size_bytes","sha256","crs","width_px","height_px","dtype","nodata","scale_factor","add_offset","unit","valid_pixel_count","raw_min","raw_max","boundary_sha256","formula"]);w.writeheader()
   for a in assets:w.writerow({k:a.get(k) for k in w.fieldnames})
  total_bytes+=bytes_c
  print("COMPONENT",c,json.dumps(stats,ensure_ascii=False),flush=True)
 combined={"inventory_version":"1.0","created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"country":"Syrian Arab Republic","source":"FAO WaPOR v3 L2 dekadal national derivatives, aggregated to monthly totals by SFS","period":["2018-01","2024-12"],"scene_count_total":sum(d["scene_count"] for d in docs.values()),"file_bytes_total":total_bytes,"unique_hashes_total":len({a["sha256"] for d in docs.values() for a in d["assets"]}),"components":{c:{"derived_product_code":docs[c]["derived_product_code"],"scene_count":84,"bytes":docs[c]["summary"]["bytes"],"summary":docs[c]["summary"],"inventory_json":f"wapor_{c.lower()}_syria_monthly_inventory_v1.json","inventory_csv":f"wapor_{c.lower()}_syria_monthly_inventory_v1.csv"} for c in COMP},"assets":rows,"governance":{"asset_role":"intermediate","official_global_cogs_downloaded":False,"monthly_products_are_derived_not_official_FAO_monthly_mapsets":True,"raw_integer_unit":"0.1 mm/month","scale_factor":0.1,"source_unit":"mm/day","aggregation_weights":"actual dekad calendar-day duration"}}
 (R/"wapor_v3_syria_monthly_archive_inventory_v1.json").write_text(json.dumps(combined,ensure_ascii=False,indent=2),encoding="utf-8")
 with (R/"wapor_v3_syria_monthly_archive_inventory_v1.csv").open("w",newline="",encoding="utf-8-sig") as f:
  w=csv.DictWriter(f,fieldnames=["component","month","temporal_start","temporal_end","local_path","manifest_path","asset_uri","file_size_bytes","sha256","crs","width_px","height_px","dtype","nodata","scale_factor","add_offset","unit","valid_pixel_count","raw_min","raw_max","boundary_sha256","formula"]);w.writeheader()
  for a in rows:w.writerow({k:a.get(k) for k in w.fieldnames})
 print("COMBINED",json.dumps({"scene_count":combined["scene_count_total"],"bytes":total_bytes,"unique_hashes":combined["unique_hashes_total"],"inventory":str(R/"wapor_v3_syria_monthly_archive_inventory_v1.json")},ensure_ascii=False),flush=True)
 # Validate PostGIS registration and I/O counts without mutating records.
 sql="SELECT r.pipeline_name,count(DISTINCT r.run_id) FILTER(WHERE r.status='succeeded'),count(DISTINCT a.asset_id),count(DISTINCT a.sha256),count(DISTINCT io.io_id) FROM platform.processing_run r LEFT JOIN platform.source_asset a ON a.run_id=r.run_id LEFT JOIN platform.processing_run_io io ON io.run_id=r.run_id WHERE r.pipeline_name LIKE 'wapor_v3_syria_admin0_monthly_%' GROUP BY r.pipeline_name ORDER BY r.pipeline_name;"
 p=subprocess.run(["psql","-X","-v","ON_ERROR_STOP=1","-h","127.0.0.1","-p","55440","-U","postgres","-d","syria_national_dev","-P","pager=off","-c",sql],capture_output=True,text=True,encoding="utf-8")
 print("DB_QA",p.stdout,p.stderr,flush=True)
 if p.returncode: raise SystemExit(p.returncode)
if __name__=="__main__":main()
