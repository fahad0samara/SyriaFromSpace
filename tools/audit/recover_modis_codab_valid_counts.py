"""Recover only missing MOD13Q1 VALID_COUNT rasters; never overwrite NDVI outputs."""
from pathlib import Path
import sys, argparse, csv, json, datetime, hashlib, os, tempfile, collections
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import geopandas as gpd
import rasterio
from pystac_client import Client
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from src.build_modis_codab_winter import process_scene, BOUNDARY_PATH
SCENE_CSV=ROOT/'outputs/reports/modis_codab_winter_acquisition_manifest.csv'
PROCESSING_JSON=ROOT/'outputs/reports/modis_codab_winter_processing.json'
HISTORICAL_CSV=ROOT/'outputs/reports/master_data_inventory.csv'
PROGRESS=ROOT/'outputs/reports/modis_codab_winter_count_recovery_progress.json'
OUT=ROOT/'data/processed/modis_codab_winter'
def sha256(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def read_rows(path):
    with open(path,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def write_progress(records):
    payload={'updated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_manifest':SCENE_CSV.relative_to(ROOT).as_posix(),'mode':'count_only_no_ndvi_overwrite','records':records}
    PROGRESS.write_text(json.dumps(payload,indent=2),encoding='utf-8')
def select_items():
    cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
    search=cat.search(collections=['modis-13Q1-061'],bbox=[35.0,32.0,43.0,38.0],datetime='2001-10-01/2025-04-30',limit=500)
    items=list(search.items()); selected={}
    for item in items:
        if not item.id.startswith('MOD13Q1.'): continue
        tile=(item.properties.get('modis:horizontal-tile'),item.properties.get('modis:vertical-tile'))
        if tile not in {(20,5),(21,5)}: continue
        start=item.properties.get('start_datetime')
        if not start: continue
        dt=datetime.datetime.fromisoformat(start.replace('Z','+00:00'))
        if dt.month not in (10,11,12,1,2,3,4): continue
        season=f'{dt.year}-{dt.year+1}' if dt.month>=10 else f'{dt.year-1}-{dt.year}'
        if season not in {f'{y}-{y+1}' for y in range(2001,2025)}: continue
        key=(season,tile,dt.strftime('%Y-%m-%d'))
        old=selected.get(key)
        if old is None or item.properties.get('created','')>old.properties.get('created',''): selected[key]=item
    return selected

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--dry-run',action='store_true',help='show the recovery plan without querying or downloading COGs')
    ap.add_argument('--limit-groups',type=int,default=0,help='process only the first N missing groups (0 = all)')
    ap.add_argument('--workers',type=int,default=6,help='parallel COG reads within each tile-season group')
    args=ap.parse_args()
    scene_rows=read_rows(SCENE_CSV)
    proc=json.load(open(PROCESSING_JSON,encoding='utf-8'))
    historical={r['path'].replace('\\','/'):r for r in read_rows(HISTORICAL_CSV)}
    by_group=collections.defaultdict(list)
    for r in scene_rows: by_group[(r['season'],r['tile'])].append(r)
    expected={(r['season'],r['tile']):r['selected_acquisitions'] for r in proc}
    actual={k:len(v) for k,v in by_group.items()}
    if actual!=expected or len(scene_rows)!=620: raise RuntimeError('Scene manifest does not match the existing 48-group processing manifest')
    missing=[]
    for (season,tile),rows in sorted(by_group.items()):
        dest=OUT/f'VALID_COUNT_{season}_h{tile[1:]}.tif'
        if not dest.exists(): missing.append((season,tile,rows,dest))
    print('RECOVERY_PLAN',json.dumps({'scene_rows':len(scene_rows),'groups':len(by_group),'missing_count_rasters':len(missing),'limit_groups':args.limit_groups,'workers':args.workers,'ndvi_outputs_will_be_modified':False},ensure_ascii=True),flush=True)
    if args.dry_run: return
    selected=select_items()
    item_by_id={item.id:item for item in selected.values()}
    manifest_ids={r['item_id'] for r in scene_rows}
    if manifest_ids!=set(item_by_id): raise RuntimeError(f'STAC selection differs from captured manifest: missing={len(manifest_ids-set(item_by_id))}, extra={len(set(item_by_id)-manifest_ids)}')
    boundary=gpd.read_file(BOUNDARY_PATH).to_crs('EPSG:4326'); geom=boundary.geometry.iloc[0]
    prior=json.load(open(PROGRESS,encoding='utf-8-sig')).get('records',[]) if PROGRESS.exists() else []
    progress=list(prior)
    prior_keys={(r.get('season'),tuple(r.get('tile')) if isinstance(r.get('tile'),list) else r.get('tile')) for r in prior}
    work=missing[:args.limit_groups] if args.limit_groups>0 else missing
    for group_index,(season,tile,rows,dest) in enumerate(work,1):
        if dest.exists():
            progress.append({'season':season,'tile':tile,'status':'already_present_not_overwritten','path':dest.relative_to(ROOT).as_posix()}); write_progress(progress); continue
        group_items=[item_by_id[r['item_id']] for r in rows]
        results=[]
        print('GROUP_START',group_index,len(work),season,tile,'scenes',len(group_items),flush=True)
        pool=ThreadPoolExecutor(max_workers=args.workers)
        futures={pool.submit(process_scene,item,geom):item.id for item in group_items}
        for n,future in enumerate(as_completed(futures),1):
            result=future.result(); results.append(result)
            print('SCENE_DONE',season,tile,n,len(group_items),result.get('item_id'), 'ERROR' if result.get('error') else 'OK',flush=True)
        # Do not block the main thread on GDAL worker shutdown after all futures
        # have returned. The result arrays are already materialized in memory.
        pool.shutdown(wait=False)
        print('SCENE_POOL_RELEASED',season,tile,flush=True)
        errors=[r for r in results if r.get('error')]
        if errors:
            record={'season':season,'tile':tile,'status':'failed_scene_errors','errors':errors}; progress.append(record); write_progress(progress); continue
        profile=None; transform=None; crs=None; arrays=[]
        for result in results:
            if profile is None: profile=result['profile']; transform=result['transform']; crs=result['crs']
            elif result['array'].shape!=arrays[0].shape or result['transform']!=transform: raise RuntimeError(f'Grid mismatch in {season} {tile}')
            arrays.append(result['array'])
        print('SCENE_ARRAYS_READY',season,tile,'arrays',len(arrays),'shape',arrays[0].shape,flush=True)
        print('COUNT_ACCUMULATION_STARTED',season,tile,flush=True)
        count=np.zeros(arrays[0].shape,dtype='uint16')
        for array in arrays: count += np.isfinite(array)
        print('COUNT_ACCUMULATION_COMPLETE',season,tile,'valid_pixels',int(np.count_nonzero(count)),flush=True)
        profile.update(driver='GTiff',height=count.shape[0],width=count.shape[1],count=1,dtype='float32',nodata=-9999,transform=transform,crs=crs,compress='deflate',predictor=3,tiled=True)
        count_profile=profile.copy(); count_profile.update(dtype='uint16',nodata=0,predictor=2)
        fd,tmp_name=tempfile.mkstemp(prefix=dest.stem+'_',suffix='.tmp.tif',dir=OUT); os.close(fd); tmp=Path(tmp_name)
        try:
            print('COUNT_WRITE_STARTED',season,tile,'temporary',tmp.name,flush=True)
            with rasterio.open(tmp,'w',**count_profile) as dst: dst.write(count,1)
            print('COUNT_WRITE_COMPLETE',season,tile,'bytes',tmp.stat().st_size,flush=True)
            if dest.exists(): raise FileExistsError(f'Refusing to overwrite existing file: {dest}')
            os.replace(tmp,dest)
        finally:
            if tmp.exists(): tmp.unlink()
        digest=sha256(dest); old=historical.get(dest.relative_to(ROOT).as_posix(),{})
        record={'season':season,'tile':tile,'status':'restored_exact_historical_hash' if digest==old.get('sha256') else 'restored_hash_differs_from_historical','path':dest.relative_to(ROOT).as_posix(),'size_bytes':dest.stat().st_size,'sha256':digest,'historical_sha256':old.get('sha256',''),'selected_acquisitions':len(group_items),'valid_pixel_count':int(np.count_nonzero(count)),'median_valid_observations':float(np.median(count[count>0])) if np.any(count>0) else 0}
        progress.append(record); write_progress(progress)
        print('GROUP_COMPLETE',json.dumps(record,ensure_ascii=True),flush=True)
    print('RECOVERY_FINISHED',json.dumps({'processed_groups':len(progress),'exact_historical_hashes':sum(x.get('status')=='restored_exact_historical_hash' for x in progress),'progress_file':PROGRESS.relative_to(ROOT).as_posix()},ensure_ascii=True),flush=True)
if __name__=='__main__': main()
