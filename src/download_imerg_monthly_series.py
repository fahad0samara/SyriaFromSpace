"""Download and integrity-check the continuous monthly GPM IMERG Final V07B series."""
from __future__ import annotations
import argparse, calendar, concurrent.futures, hashlib, json, time
from pathlib import Path
import h5py, requests

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/"data/external/gpm_imerg_final_v07b"
MANIFEST=ROOT/"outputs/reports/imerg_v07b_download_manifest_full_period.json"
BASE="https://mghpcc-cache.nationalresearchplatform.org:8443/ncar/gdex/d736000/gpm_3imergm_v07"
START=(2001,10); END=(2025,4)

def months_between(start=START,end=END):
    y,m=start
    while (y,m)<=end:
        yield y,m
        m+=1
        if m==13: y,m=y+1,1

def expected_name(y,m): return f"IMERG_{y:04d}-{m:02d}_V07B.HDF5"
def source_url(y,m):
    fn=f"3B-MO.MS.MRG.3IMERG.{y:04d}{m:02d}01-S000000-E235959.{m:02d}.V07B.HDF5"
    return f"{BASE}/{y:04d}/{fn}"

def inspect_file(path):
    with path.open("rb") as f:
        if f.read(8)!=bytes.fromhex("894844460d0a1a0a"):
            raise ValueError(f"not an HDF5 file: {path}")
    with h5py.File(path,"r") as h:
        g=h["Grid"]
        required=("lon","lat","precipitation","gaugeRelativeWeighting","randomError","precipitationQualityIndex","time_bnds")
        for key in required:
            if key not in g: raise ValueError(f"missing Grid/{key}: {path}")
        if g["lon"].shape!=(3600,) or g["lat"].shape!=(1800,):
            raise ValueError(f"unexpected coordinate dimensions: {path}")
        if g["precipitation"].shape!=(1,3600,1800):
            raise ValueError(f"unexpected precipitation dimensions: {path}")
    digest=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): digest.update(chunk)
    return path.stat().st_size,digest.hexdigest()

def download_one(item):
    y,m=item; dest=DEST/expected_name(y,m); url=source_url(y,m)
    if dest.exists():
        try:
            size,sha=inspect_file(dest)
            return {"year":y,"month":m,"path":str(dest.relative_to(ROOT)).replace("\\","/"),"size_bytes":size,"sha256":sha,"source_url":url,"status":"verified_existing"}
        except Exception:
            dest.unlink(missing_ok=True)
    part=dest.with_suffix(dest.suffix+".part")
    last=None
    for attempt in range(1,5):
        try:
            with requests.get(url,stream=True,timeout=(20,60),allow_redirects=True) as response:
                response.raise_for_status()
                expected=int(response.headers.get("Content-Length",0))
                written=0
                with part.open("wb") as f:
                    for chunk in response.iter_content(chunk_size=1024*1024):
                        if chunk: f.write(chunk); written+=len(chunk)
                if expected and written!=expected: raise IOError(f"size mismatch expected={expected} actual={written}")
            size,sha=inspect_file(part)
            part.replace(dest)
            return {"year":y,"month":m,"path":str(dest.relative_to(ROOT)).replace("\\","/"),"size_bytes":size,"sha256":sha,"source_url":url,"status":"downloaded"}
        except Exception as exc:
            last=repr(exc); part.unlink(missing_ok=True)
            if attempt<4: time.sleep(attempt*3)
    raise RuntimeError(f"{y:04d}-{m:02d} failed after retries: {last}")

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--workers",type=int,default=4); parser.add_argument("--start",default="2001-10"); parser.add_argument("--end",default="2025-04"); args=parser.parse_args()
    sy,sm=map(int,args.start.split("-")); ey,em=map(int,args.end.split("-"))
    chirps_dir=ROOT/"data/processed/chirps_codab_monthly"
    available=sorted({x.stem.split("_")[1] for x in chirps_dir.glob("CHIRPS_*.tif")})
    selected=[x for x in available if (sy,sm)<=tuple(map(int,x.split("-")))<=(ey,em)]
    items=[tuple(map(int,x.split("-"))) for x in selected]
    if not items: raise RuntimeError("No CHIRPS months found in requested date range")
    DEST.mkdir(parents=True,exist_ok=True); MANIFEST.parent.mkdir(parents=True,exist_ok=True)
    results=[]; failures=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures={pool.submit(download_one,x):x for x in items}
        for i,future in enumerate(concurrent.futures.as_completed(futures),1):
            item=futures[future]
            try:
                result=future.result(); results.append(result)
                print(f"[{i}/{len(items)}] {result['year']:04d}-{result['month']:02d} {result['status']} {result['size_bytes']:,} bytes",flush=True)
            except Exception as exc:
                failures.append({"month":f"{item[0]:04d}-{item[1]:02d}","error":str(exc)})
                print(f"[{i}/{len(items)}] FAILED {item}: {exc}",flush=True)
    results.sort(key=lambda r:(r["year"],r["month"]))
    payload={"dataset":"GPM IMERG Final Precipitation L3 1 month 0.1 degree V07B","dataset_doi":"10.5067/GPM/IMERG/3B-MONTH/07","archive":"NSF NCAR Geoscience Data Exchange (GDEX), dataset d736000","archive_doi":"10.5065/KRNV-Y644","access_method":"Open Science Data Federation HTTPS","retrieval_date":time.strftime("%Y-%m-%d"),"requested_period":{"start":selected[0],"end":selected[-1],"expected_months":len(items),"months":selected,"selection_rule":"exactly the months for which local CHIRPS monthly rasters exist"},"variable":"Grid/precipitation","native_units":"mm/hr","monthly_conversion":"mean rate x exact number of hours in Gregorian calendar month","grid_dimensions":"time, lon, lat; 3600 x 1800 at 0.1 degree","files":results,"failures":failures,"complete":len(results)==len(items) and not failures}
    tmp=MANIFEST.with_suffix(".json.tmp"); tmp.write_text(json.dumps(payload,indent=2),encoding="utf-8"); tmp.replace(MANIFEST)
    print(f"MANIFEST {MANIFEST.relative_to(ROOT)} verified={len(results)}/{len(items)} failures={len(failures)} bytes={sum(x['size_bytes'] for x in results):,}",flush=True)
    if failures: raise SystemExit(2)
if __name__=="__main__": main()
