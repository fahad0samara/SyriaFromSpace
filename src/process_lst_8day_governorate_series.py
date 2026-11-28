import argparse, csv, datetime as dt, json, re, tempfile, time
from collections import defaultdict
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import keyring
import requests
from pyhdf.SD import SD, SDC
from rasterio.features import geometry_mask
from rasterio.transform import from_origin
from pyproj import CRS

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / 'outputs/reports/mod11a2_laads_inventory_2001_2025.csv'
BOUNDARY = ROOT / 'data/external/hdx_cod_ab_syr/syr_admin1.geojson'
RAW_ROOT = ROOT / 'data/raw/modis_lst_laads'
STREAM_ROOT = RAW_ROOT / 'streaming'
OUT_ROOT = ROOT / 'outputs/reports'
CACHE = OUT_ROOT / 'modis_lst_8day_governorate_metrics_cache.csv'
FINAL = OUT_ROOT / 'modis_lst_8day_governorate_metrics.csv'
MANIFEST = OUT_ROOT / 'modis_lst_8day_governorate_metrics_manifest.json'
SERVICE, USERNAME = 'SyriaFromSpace-LAADS', 'EDL_BEARER_TOKEN'
TILES = ('h20v05', 'h21v05')
SINUSOIDAL = CRS.from_proj4('+proj=sinu +R=6371007.181 +nadgrids=@null +wktext +units=m +no_defs')
BITCOUNT = np.array([int(i).bit_count() for i in range(256)], dtype=np.uint8)

FIELDS = [
 'winter_season','composite_start','adm1_name','adm1_pcode','source_status','tile_granule_count','inside_pixel_count',
 'day_lst_valid_count','day_lst_valid_pct_inside','day_strict_qa_count','day_strict_qa_pct_of_valid','day_detailed_review_count','day_detailed_review_pct_of_valid','day_qa01_review_recovered_count','day_lst_strict_mean_c','day_lst_strict_median_c','day_lst_review_mean_c','day_lst_review_median_c','day_clear_sky_flagged_count','day_clear_sky_mean_days',
 'night_lst_valid_count','night_lst_valid_pct_inside','night_strict_qa_count','night_strict_qa_pct_of_valid','night_detailed_review_count','night_detailed_review_pct_of_valid','night_qa01_review_recovered_count','night_lst_strict_mean_c','night_lst_strict_median_c','night_lst_review_mean_c','night_lst_review_median_c','night_clear_sky_flagged_count','night_clear_sky_mean_nights'
]

def parse_transform(hdf_path):
    h = SD(str(hdf_path), SDC.READ)
    try:
        meta = h.attributes()['StructMetadata.0']
        ul = re.search(r'UpperLeftPointMtrs=\(([^)]+)\)', meta)
        lr = re.search(r'LowerRightMtrs=\(([^)]+)\)', meta)
        if not ul or not lr:
            raise ValueError('HDF4 StructMetadata lacks tile corner coordinates')
        ulx, uly = [float(x.strip()) for x in ul.group(1).split(',')[:2]]
        lrx, lry = [float(x.strip()) for x in lr.group(1).split(',')[:2]]
        xres=(lrx-ulx)/1200.0; yres=(uly-lry)/1200.0
        if not (xres > 0 and yres > 0): raise ValueError('Invalid MODIS sinusoidal pixel resolution')
        return from_origin(ulx, uly, xres, yres)
    finally:
        h.end()

def build_masks():
    gdf=gpd.read_file(BOUNDARY)
    if gdf.crs is None: raise ValueError('COD-AB boundary CRS is undefined')
    gdf=gdf.to_crs(SINUSOIDAL)
    if len(gdf)!=14: raise ValueError(f'Expected 14 COD-AB governorates, found {len(gdf)}')
    masks={}
    for tile, upper_left in {'h20v05':(2223901.039533,4447802.079066),'h21v05':(3335851.559300,4447802.079066)}.items():
        transform=from_origin(upper_left[0],upper_left[1],926.6254331392,926.6254331392)
        for _,row in gdf.iterrows():
            m=geometry_mask([row.geometry],out_shape=(1200,1200),transform=transform,invert=True,all_touched=False)
            masks[(row['adm1_name'],tile)]=m
    return gdf,masks

def download_granule(session, row, dest):
    expected=int(row['bytes']); url=row['archive_url']; last=None
    for attempt in range(4):
        try:
            with session.get(url,stream=True,timeout=(30,120),allow_redirects=True) as r:
                r.raise_for_status()
                first=True; total=0
                with dest.open('wb') as f:
                    for chunk in r.iter_content(1024*1024):
                        if not chunk: continue
                        if first:
                            if not chunk.startswith(bytes.fromhex('0e031301')): raise RuntimeError('Response is not HDF4')
                            first=False
                        f.write(chunk); total+=len(chunk)
                if total!=expected:
                    raise RuntimeError(f'Byte count mismatch: expected {expected}, received {total}')
            return total
        except Exception as e:
            last=e
            try: dest.unlink(missing_ok=True)
            except Exception: pass
            time.sleep(2*(attempt+1))
    raise RuntimeError(f'Download failed for {row["filename"]}: {type(last).__name__}: {last}')

def read_tile(path, tile, date_acc, masks, adm1_names):
    h=SD(str(path),SDC.READ)
    try:
        if len(h.datasets())!=12: raise RuntimeError(f'Unexpected SDS count in {path.name}: {len(h.datasets())}')
        names=['LST_Day_1km','QC_Day','LST_Night_1km','QC_Night','Clear_sky_days','Clear_sky_nights']
        a={name:h.select(name).get() for name in names}
        if any(x.shape!=(1200,1200) for x in a.values()): raise RuntimeError(f'Unexpected raster dimensions in {path.name}')
        for adm in adm1_names:
            inside=masks[(adm,tile)]
            acc=date_acc[adm]
            for period,lst_name,qc_name,clear_name in [
                ('day','LST_Day_1km','QC_Day','Clear_sky_days'),
                ('night','LST_Night_1km','QC_Night','Clear_sky_nights')]:
                raw=a[lst_name]; qc=a[qc_name]; clear=a[clear_name]
                valid=inside & (raw>=7500) & (raw<=65535)
                nvalid=int(np.count_nonzero(valid)); acc[f'{period}_valid']+=nvalid
                if nvalid:
                    mandatory=qc & 3
                    data_quality=(qc>>2)&3
                    emissivity_error=(qc>>4)&3
                    lst_error=(qc>>6)&3
                    other=(data_quality==0)&(emissivity_error<=1)&(lst_error<=1)
                    strict=valid & (mandatory==0) & other
                    review=valid & (mandatory<=1) & other
                    qa01=valid & (mandatory==1) & other
                    ns=int(np.count_nonzero(strict)); nr=int(np.count_nonzero(review)); nq=int(np.count_nonzero(qa01))
                    acc[f'{period}_strict']+=ns; acc[f'{period}_review']+=nr; acc[f'{period}_qa01']+=nq
                    if ns:
                        vals=raw[strict].astype(np.float32)*0.02-273.15
                        acc[f'{period}_strict_values'].append(vals)
                    if nr:
                        vals=raw[review].astype(np.float32)*0.02-273.15
                        acc[f'{period}_review_values'].append(vals)
                    flagged=valid & (clear>0)
                    nf=int(np.count_nonzero(flagged))
                    if nf:
                        acc[f'{period}_clear_flagged']+=nf
                        acc[f'{period}_clear_sum']+=int(BITCOUNT[clear[flagged]].sum(dtype=np.uint64))
    finally:
        h.end()

def mean_median(chunks, which):
    if not chunks: return None,None
    vals=np.concatenate(chunks)
    return float(vals.mean()),float(np.median(vals))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--season',action='append',default=[],help='Winter label, e.g. 2024-25; repeat for multiple seasons')
    ap.add_argument('--all',action='store_true',help='Process all inventoried winters')
    ap.add_argument('--rebuild',action='store_true',help='Ignore completed-date cache and rebuild selected seasons')
    args=ap.parse_args()
    OUT_ROOT.mkdir(parents=True,exist_ok=True); STREAM_ROOT.mkdir(parents=True,exist_ok=True)
    token=keyring.get_password(SERVICE,USERNAME)
    if not token: raise SystemExit('LAADS_EDL_TOKEN_NOT_CONFIGURED')
    inventory=list(csv.DictReader(INVENTORY.open(encoding='utf-8')))
    seasons=sorted(set(r['winter_season'] for r in inventory))
    selected=set(seasons if args.all else (args.season or [seasons[-1]]))
    unknown=selected-set(seasons)
    if unknown: raise SystemExit(f'Unknown season(s): {sorted(unknown)}')
    grouped={}
    for r in inventory:
        if r['winter_season'] in selected: grouped.setdefault(r['composite_start'],[]).append(r)
    completed=set()
    if CACHE.exists() and not args.rebuild:
        try:
            completed=set(pd.read_csv(CACHE,usecols=['composite_start'])['composite_start'].astype(str).unique())
        except Exception: completed=set()
    gdf,masks=build_masks(); adm_names=gdf['adm1_name'].tolist()
    session=requests.Session(); session.headers.update({'Authorization':'Bearer '+token,'User-Agent':'SyriaFromSpace-MOD11A2-processor/1.0'})
    print('SEASONS',','.join(sorted(selected)),'DATES',len(grouped),'ALREADY_DONE',len(completed),'GOVERNORATES',len(adm_names),flush=True)
    write_header=not CACHE.exists() or args.rebuild
    if args.rebuild and CACHE.exists():
        old=pd.read_csv(CACHE); old=old[~old['winter_season'].isin(selected)]; old.to_csv(CACHE,index=False); write_header=not CACHE.exists()
    with CACHE.open('a',newline='',encoding='utf-8') as out:
        writer=csv.DictWriter(out,fieldnames=FIELDS)
        if write_header: writer.writeheader()
        processed=0
        for date in sorted(grouped):
            if date in completed and not args.rebuild: continue
            date_rows=grouped[date]
            found={r['tile']:r for r in date_rows if r['status']=='FOUND'}
            missing=[t for t in TILES if t not in found]
            acc=defaultdict(lambda:{'inside':0,**{f'{p}_{k}':0 for p in ('day','night') for k in ('valid','strict','review','qa01','clear_flagged','clear_sum')},**{f'{p}_{k}_values':[] for p in ('day','night') for k in ('strict','review')}})
            for adm in adm_names:
                acc[adm]['inside']=sum(int(np.count_nonzero(masks[(adm,tile)])) for tile in TILES)
            if found:
                with tempfile.TemporaryDirectory(prefix=date.replace('-','')+'_',dir=STREAM_ROOT) as td:
                    for tile in TILES:
                        if tile not in found: continue
                        row=found[tile]; dest=Path(td)/row['filename']
                        download_granule(session,row,dest)
                        # Validate HDF4 georeferencing against the known MODIS tile grid.
                        htransform=parse_transform(dest)
                        exp={'h20v05':(2223901.039533,4447802.079066),'h21v05':(3335851.559300,4447802.079066)}[tile]
                        if abs(htransform.c-exp[0])>0.01 or abs(htransform.f-exp[1])>0.01:
                            raise RuntimeError(f'Unexpected tile georeferencing for {row["filename"]}')
                        read_tile(dest,tile,acc,masks,adm_names)
            # One output row per governorate/date, including explicit missing-data rows.
            for adm in adm_names:
                a=acc[adm]; inside=a['inside']; row={'winter_season':date_rows[0]['winter_season'],'composite_start':date,'adm1_name':adm,'adm1_pcode':str(gdf.loc[gdf['adm1_name']==adm,'adm1_pcode'].iloc[0]),'source_status':'MISSING_BOTH_TILES' if not found else ('PARTIAL_TILE_COVERAGE' if missing else 'COMPLETE'),'tile_granule_count':len(found),'inside_pixel_count':inside}
                for period in ('day','night'):
                    valid=a[f'{period}_valid']; strict=a[f'{period}_strict']; review=a[f'{period}_review']; qa01=a[f'{period}_qa01']; flagged=a[f'{period}_clear_flagged']; clear_sum=a[f'{period}_clear_sum']
                    sm,sd=mean_median(a[f'{period}_strict_values'],'strict'); rm,rd=mean_median(a[f'{period}_review_values'],'review')
                    row.update({f'{period}_lst_valid_count':valid,f'{period}_lst_valid_pct_inside':(100*valid/inside if inside else None),f'{period}_strict_qa_count':strict,f'{period}_strict_qa_pct_of_valid':(100*strict/valid if valid else None),f'{period}_detailed_review_count':review,f'{period}_detailed_review_pct_of_valid':(100*review/valid if valid else None),f'{period}_qa01_review_recovered_count':qa01,f'{period}_lst_strict_mean_c':sm,f'{period}_lst_strict_median_c':sd,f'{period}_lst_review_mean_c':rm,f'{period}_lst_review_median_c':rd,f'{period}_clear_sky_flagged_count':flagged,f'{period}_clear_sky_mean_days' if period=='day' else f'{period}_clear_sky_mean_nights':(clear_sum/flagged if flagged else None)})
                writer.writerow(row)
            out.flush(); processed+=1
            if processed%5==0 or processed==len(grouped)-len(completed): print('DATES_PROCESSED',processed,'/',len(grouped),'LAST',date,flush=True)
    df=pd.read_csv(CACHE)
    df.to_csv(FINAL,index=False)
    selected_df=df[df['winter_season'].isin(selected)]
    manifest={'product':'MOD11A2.061','periods':sorted(selected),'dates_in_selected_inventory':len(grouped),'governorates':len(adm_names),'rows_in_selected_cache':int(len(selected_df)),'complete_dates':int(selected_df.groupby('composite_start')['source_status'].first().eq('COMPLETE').sum()),'partial_or_missing_dates':int(selected_df.groupby('composite_start')['source_status'].first().ne('COMPLETE').sum()),'output_csv':str(FINAL),'cache_csv':str(CACHE),'method':'Per-date streaming HDF4 download; pixel-center zonal masks in MODIS sinusoidal CRS; raw QA read without masking; strict and detailed-review QA kept separate; 0 clear-sky flags treated as fill.'}
    MANIFEST.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('PROCESSING_SUMMARY',json.dumps(manifest),flush=True)

if __name__=='__main__': main()
