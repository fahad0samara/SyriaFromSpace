from __future__ import annotations
import argparse, csv, hashlib, json, os, platform, subprocess, sys, time
from datetime import date, datetime, timezone
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window

REPORTS=Path(__file__).resolve().parent
ROOT=REPORTS.parent
DB={"host":"127.0.0.1","port":"55440","user":"postgres","dbname":"syria_national_dev"}
VERSION_ID=6
COMPONENTS=["AETI","E","I","T"]
NODATA_OUT=-32768
BLOCK=512

def sha256(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def sqlq(v): return "'"+str(v).replace("'","''")+"'"
def jsonq(v): return sqlq(json.dumps(v,ensure_ascii=False,separators=(",",":")))+"::jsonb"
def psql(sql,tuples=True):
    cmd=["psql","-X","-v","ON_ERROR_STOP=1","-h",DB["host"],"-p",DB["port"],"-U",DB["user"],"-d",DB["dbname"]]
    if tuples: cmd+=["-At"]
    cmd+=["-c",sql]
    z=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8")
    if z.returncode: raise RuntimeError(z.stderr.strip() or z.stdout.strip() or "psql failed")
    return z.stdout.strip()

def load_inputs():
    result={}
    for c in COMPONENTS:
        d=json.loads((REPORTS/f"wapor_{c.lower()}_syria_archive_inventory_v1.json").read_text(encoding="utf-8"))
        assets=d["assets"]
        if len(assets)!=252: raise RuntimeError(f"{c}: expected 252 dekads, got {len(assets)}")
        by_month={}
        for a in assets:
            dt=date.fromisoformat(a["time_start"])
            key=dt.strftime("%Y-%m")
            by_month.setdefault(key,[]).append(a)
        if len(by_month)!=84: raise RuntimeError(f"{c}: expected 84 months, got {len(by_month)}")
        for key,items in by_month.items():
            items.sort(key=lambda a:a["time_start"])
            if len(items)!=3: raise RuntimeError(f"{c} {key}: expected 3 dekads, got {len(items)}")
            for a in items:
                if not Path(a["local_path"]).is_file() or not Path(a["manifest_path"]).is_file():
                    raise FileNotFoundError(a["local_path"])
                m=json.loads(Path(a["manifest_path"]).read_text(encoding="utf-8"))
                if m.get("output_sha256")!=a["sha256"] or m.get("output_size_bytes")!=a["file_size_bytes"]:
                    raise RuntimeError(f"{c} {key}: inventory/manifest mismatch")
                if m.get("temporal_start")!=a["time_start"] or m.get("temporal_end")!=a["time_end"]:
                    raise RuntimeError(f"{c} {key}: temporal manifest mismatch")
            result.setdefault(key,{})[c]=items
    if len(result)!=84: raise RuntimeError("Cross-component monthly coverage is not 84 months")
    for key,comps in result.items():
        if set(comps)!=set(COMPONENTS): raise RuntimeError(f"{key}: component gap")
        ref=[(x["time_start"],x["time_end"]) for x in comps["AETI"]]
        for c in COMPONENTS[1:]:
            if [(x["time_start"],x["time_end"]) for x in comps[c]]!=ref:
                raise RuntimeError(f"{key}: temporal mismatch for {c}")
        for a in comps["AETI"]:
            s=date.fromisoformat(a["time_start"]); e=date.fromisoformat(a["time_end"])
            if (e-s).days+1 not in (8,9,10,11): raise RuntimeError(f"Unexpected dekad duration: {a}")
    return result

def register_month(c,key,out,manifest):
    uri=out.resolve().as_uri()
    old=psql("SELECT COALESCE((SELECT sha256 FROM platform.source_asset WHERE version_id="+str(VERSION_ID)+" AND asset_uri="+sqlq(uri)+"),'');")
    digest=manifest["output_sha256"]
    if old:
        if old!=digest: raise RuntimeError("Conflicting existing monthly source_asset hash")
        return "already_registered"
    run_code=f"WAPOR_M_SYR_{c}_{key.replace('-','')}_V1"
    pipeline=f"wapor_v3_syria_admin0_monthly_{c.lower()}"
    params={"component":c,"month":key,"formula":"sum(raw_dekadal_mean_daily * scale_factor * dekad_days)","output_unit":"mm/month","stored_integer_unit":"0.1 mm/month","input_dekads":manifest["input_scenes"],"validity_rule":"all three dekads must be valid per pixel","boundary_sha256":manifest["boundary_sha256"]}
    env={"python":sys.version.split()[0],"platform":platform.platform(),"runner":"wapor_monthly_aggregate_v1_30.py","database":"loopback PostgreSQL 17/PostGIS"}
    ios=[]
    for src in manifest["input_scenes"]:
        ios.append(("input",Path(src["local_path"]).resolve().as_uri(),"geotiff",src["sha256"],src["file_size_bytes"],src["valid_pixel_count"],"National WaPOR dekadal input",{"component":c,"start":src["time_start"],"end":src["time_end"],"scale":0.1,"unit":"mm/day"}))
    ios.append(("input",Path(__file__).resolve().as_uri(),"file",sha256(__file__),Path(__file__).stat().st_size,None,"Monthly weighted aggregation script",{}))
    ios.append(("output",uri,"geotiff",digest,out.stat().st_size,manifest["valid_pixel_count"],"Syria Admin0 monthly WaPOR total",{"component":c,"month":key,"unit":"mm/month","scale_factor":0.1,"dtype":"int16"}))
    meta={"provider":"FAO WaPOR v3","source_mapset":f"L2-{c}-D","derived_temporal_product":f"L2-{c}-M","component":c,"month":key,"input_scenes":manifest["input_scenes"],"formula":params["formula"],"dekad_days":manifest["dekad_days"],"validity_rule":params["validity_rule"],"boundary_sha256":manifest["boundary_sha256"],"raw_integer_unit":"0.1 mm/month"}
    sql="DO $$ DECLARE rid bigint; BEGIN\n"
    sql+=("INSERT INTO platform.processing_run (run_code,pipeline_name,pipeline_version,parameters,environment_json,started_at,completed_at,status,operator_label,log_uri) VALUES ("+
          ",".join([sqlq(run_code),sqlq(pipeline),sqlq("1.0"),jsonq(params),jsonq(env),"now()","now()",sqlq("succeeded"),sqlq("local development workflow"),sqlq(manifest["manifest_path"])])+") RETURNING run_id INTO rid;\n")
    for role,uri0,typ,h,size,count,desc,md in ios:
        sql+=("INSERT INTO platform.processing_run_io (run_id,io_role,resource_uri,resource_type,sha256,size_bytes,record_count,description,metadata) VALUES ("+
              ",".join(["rid",sqlq(role),sqlq(uri0),sqlq(typ),sqlq(h) if h else "NULL",str(size) if size is not None else "NULL",str(count) if count is not None else "NULL",sqlq(desc),jsonq(md)])+");\n")
    sql+=("INSERT INTO platform.source_asset (version_id,run_id,asset_role,asset_uri,media_type,file_format,file_size_bytes,sha256,crs,width_px,height_px,band_metadata,nodata_value,scale_factor,add_offset,time_start,time_end,metadata) VALUES ("+
          ",".join([str(VERSION_ID),"rid",sqlq("intermediate"),sqlq(uri),sqlq("image/tiff"),sqlq("GeoTIFF"),str(out.stat().st_size),sqlq(digest),sqlq("EPSG:4326"),str(manifest["columns"]),str(manifest["rows"]),jsonq({"band_1":{"dtype":"int16","unit":"mm/month","scale_factor":0.1,"offset":0}}),str(NODATA_OUT),"0.1","0",sqlq(key+"-01T00:00:00Z")+"::timestamptz",sqlq(manifest["month_end"]+"T23:59:59Z")+"::timestamptz",jsonq(meta)])+");\nEND $$;")
    psql(sql,tuples=False)
    return "registered"

def process_month(key,comps,outroot,verify_hash=True):
    first=comps["AETI"][0]
    with rasterio.open(first["local_path"]) as ref:
        profile=ref.profile.copy()
        width,height=ref.width,ref.height
        transform,crs=ref.transform,ref.crs
        if crs.to_epsg()!=4326: raise RuntimeError("Unexpected CRS")
    # All source grids, NoData values and scale factors must agree with the inventory.
    sources={}
    for c in COMPONENTS:
        sources[c]=[]
        for a in comps[c]:
            ds=rasterio.open(a["local_path"])
            if (ds.width,ds.height,ds.transform,ds.crs)!=(width,height,transform,crs):
                raise RuntimeError(f"{c} {key}: source grid mismatch")
            if abs(float(a["scale_factor"])-0.1)>1e-12 or a["unit"]!="mm/day":
                raise RuntimeError(f"{c} {key}: unexpected scale/unit")
            if verify_hash and sha256(a["local_path"])!=a["sha256"]:
                raise RuntimeError(f"{c} {key}: source hash mismatch {a['local_path']}")
            sources[c].append(ds)
    outputs={}
    try:
        for c in COMPONENTS:
            destdir=outroot/c
            destdir.mkdir(parents=True,exist_ok=True)
            out=destdir/f"WAPOR-3_L2-{c}-M_{key}_syria_admin0.tif"
            mp=out.with_suffix(".json")
            if out.exists() and mp.exists():
                old=json.loads(mp.read_text(encoding="utf-8"))
                if old.get("status")=="verified" and old.get("output_sha256")==sha256(out) and old.get("output_size_bytes")==out.stat().st_size:
                    outputs[c]=(out,mp,old,"verified_existing")
                    continue
                raise RuntimeError(f"Existing monthly output is incomplete or hash-mismatched: {out}")
            if out.exists() or mp.exists(): raise RuntimeError(f"Partial monthly output exists: {out}")
            tmp=out.with_name(out.stem+".part.tif")
            p=profile.copy()
            p.update(driver="GTiff",dtype="int16",count=1,nodata=NODATA_OUT,compress="DEFLATE",predictor=2,zlevel=6,tiled=True,blockxsize=512,blockysize=512,bigtiff="IF_SAFER")
            days=[(date.fromisoformat(a["time_end"])-date.fromisoformat(a["time_start"])).days+1 for a in comps[c]]
            dslist=sources[c]
            valid_total=0; rawmin=None; rawmax=None
            with rasterio.open(tmp,"w",**p) as dst:
                for row in range(0,height,BLOCK):
                    for col in range(0,width,BLOCK):
                        h=min(BLOCK,height-row); w=min(BLOCK,width-col); win=Window(col,row,w,h)
                        acc=np.zeros((h,w),dtype=np.int32); valid=np.ones((h,w),dtype=bool)
                        for src,n_days in zip(dslist,days):
                            arr=src.read(1,window=win)
                            nd=src.nodata
                            mask=np.isfinite(arr) if nd is None else (arr!=nd)
                            valid &= mask
                            acc += np.where(mask,arr.astype(np.int32)*n_days,0)
                        if acc[valid].size:
                            mn=int(acc[valid].min()); mx=int(acc[valid].max())
                            rawmin=mn if rawmin is None else min(rawmin,mn)
                            rawmax=mx if rawmax is None else max(rawmax,mx)
                            if mn<-32767 or mx>32767: raise RuntimeError(f"{c} {key}: monthly raw sum outside Int16 range {mn}..{mx}")
                        outarr=np.full((h,w),NODATA_OUT,dtype=np.int16)
                        outarr[valid]=acc[valid].astype(np.int16)
                        valid_total+=int(valid.sum())
                        dst.write(outarr,1,window=win)
                dst.update_tags(component=c,month=key,unit="mm/month",scale_factor="0.1",add_offset="0",raw_integer_unit="0.1 mm/month",aggregation="sum(dekadal raw mean daily value * dekad duration days)",source_unit="mm/day",source_scale_factor="0.1",validity_rule="all three dekads valid",boundary_adm0_pcode="SYR")
            os.replace(tmp,out)
            input_scenes=[]
            for a,n in zip(comps[c],days):
                input_scenes.append({"time_start":a["time_start"],"time_end":a["time_end"],"dekad_days":n,"local_path":a["local_path"],"sha256":a["sha256"],"file_size_bytes":a["file_size_bytes"],"valid_pixel_count":a["valid_pixel_count"],"raster_code":a["raster_code"]})
            m={"status":"verified","created_utc":datetime.now(timezone.utc).isoformat(),"component":c,"mapset":f"L2-{c}-M","temporal_start":key+"-01","temporal_end":comps[c][-1]["time_end"],"month_end":comps[c][-1]["time_end"],"unit":"mm/month","scale_factor":0.1,"add_offset":0,"stored_dtype":"int16","stored_integer_unit":"0.1 mm/month","nodata":NODATA_OUT,"crs":"EPSG:4326","columns":width,"rows":height,"valid_pixel_count":valid_total,"valid_raw_min":rawmin,"valid_raw_max":rawmax,"dekad_days":days,"input_scenes":input_scenes,"boundary_sha256":comps[c][0]["boundary_sha256"],"aggregation":"sum(raw_dekadal_value * 0.1 mm/day * number_of_days_in_dekad)","validity_rule":"all three dekads must be valid for a monthly pixel","output_file":str(out),"output_size_bytes":out.stat().st_size,"output_sha256":sha256(out),"manifest_path":str(mp)}
            mp.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding="utf-8")
            outputs[c]=(out,mp,m,"created")
        return outputs
    finally:
        for arr in sources.values():
            for ds in arr: ds.close()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--limit-months",type=int,default=0)
    ap.add_argument("--start-month",default="2018-01")
    ap.add_argument("--end-month",default="2024-12")
    ap.add_argument("--dry-run",action="store_true")
    ap.add_argument("--skip-source-rehash",action="store_true")
    ap.add_argument("--no-register",action="store_true")
    args=ap.parse_args()
    inputs=load_inputs()
    keys=[k for k in sorted(inputs) if args.start_month<=k<=args.end_month]
    if args.limit_months: keys=keys[:args.limit_months]
    outroot=REPORTS/"wapor_monthly_syria_archive"
    print(json.dumps({"months":len(keys),"components":COMPONENTS,"expected_outputs":len(keys)*4,"output_root":str(outroot),"dry_run":args.dry_run,"disk_free_bytes":__import__("shutil").disk_usage(REPORTS).free},ensure_ascii=False),flush=True)
    if args.dry_run:
        for k in keys[:3]: print(k,[(a["time_start"],a["time_end"]) for a in inputs[k]["AETI"]])
        return
    total=0
    for i,k in enumerate(keys,1):
        res=process_month(k,inputs[k],outroot,not args.skip_source_rehash)
        for c,(out,mp,m,status) in res.items():
            reg="not_registered"
            if not args.no_register: reg=register_month(c,k,out,m)
            print(f"[{i}/{len(keys)}] {c} {k} {status} {out.stat().st_size} bytes valid={m['valid_pixel_count']} raw={m['valid_raw_min']}..{m['valid_raw_max']} sha256={m['output_sha256'][:16]} DB={reg}",flush=True)
            total+=1
        print(f"MONTH_DONE {k}",flush=True)
    print(json.dumps({"status":"complete_for_invocation","months":len(keys),"outputs":total,"output_root":str(outroot)},ensure_ascii=False),flush=True)

if __name__=="__main__": main()
