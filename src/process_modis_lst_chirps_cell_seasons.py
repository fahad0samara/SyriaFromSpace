"""Stream MOD11A2 1-km granules into CHIRPS 0.05-degree cell-season LST means."""
from __future__ import annotations
import argparse,csv,json,sys,tempfile
from collections import defaultdict
from pathlib import Path
import numpy as np,pandas as pd,requests,keyring
from pyhdf.SD import SD,SDC
from rasterio.features import rasterize
from rasterio.transform import from_origin
from pyproj import CRS,Transformer
from shapely.geometry import Polygon
ROOT=Path(__file__).resolve().parents[1]
INVENTORY=ROOT/'outputs/reports/mod11a2_laads_inventory_2001_2025.csv'
GRID=ROOT/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv'
RAW=ROOT/'data/raw/modis_lst_laads';STREAM=RAW/'streaming'
OUT=ROOT/'outputs/reports/chirps_v3_rnl_daily_events'
CSV=OUT/'modis_lst_cell_season.csv';MANIFEST=OUT/'modis_lst_cell_season_manifest.json'
SIN=CRS.from_proj4('+proj=sinu +R=6371007.181 +nadgrids=@null +wktext +units=m +no_defs')
TILES={'h20v05':(2223901.039533,4447802.079066),'h21v05':(3335851.559300,4447802.079066)}
PIX=926.6254331392;N=1200
SERVICE,USERNAME='SyriaFromSpace-LAADS','EDL_BEARER_TOKEN'

def cell_map(grid,tile):
    ulx,uly=TILES[tile];transform=from_origin(ulx,uly,PIX,PIX)
    project=Transformer.from_crs('EPSG:4326',SIN,always_xy=True).transform
    def footprint(lon,lat):
        pts=[]
        for i in range(9):pts.append((lon-.025+.05*i/8,lat-.025))
        for i in range(1,9):pts.append((lon+.025,lat-.025+.05*i/8))
        for i in range(1,9):pts.append((lon+.025-.05*i/8,lat+.025))
        for i in range(1,9):pts.append((lon-.025,lat+.025-.05*i/8))
        return Polygon([project(x,y) for x,y in pts])
    shapes=((footprint(float(r.longitude),float(r.latitude)),int(r.cell_id)+1) for r in grid.itertuples())
    ids=rasterize(shapes,out_shape=(N,N),transform=transform,fill=0,dtype='int32',all_touched=False)
    return ids,transform

def strict_values(raw,qc):
    valid=(raw>=7500)&(raw<=65535)
    mandatory=qc&3;data_quality=(qc>>2)&3;emissivity=(qc>>4)&3;lst_error=(qc>>6)&3
    strict=valid&(mandatory==0)&(data_quality==0)&(emissivity<=1)&(lst_error<=1)
    return strict

def aggregate_one(raw,qc,ids,ncells):
    m=(ids>0)&strict_values(raw,qc)
    if not m.any():return np.zeros(ncells+1,dtype='float64'),np.zeros(ncells+1,dtype='uint32')
    cell=ids[m].astype('int64');values=raw[m].astype('float64')*.02-273.15
    sums=np.bincount(cell,weights=values,minlength=ncells+1)
    counts=np.bincount(cell,minlength=ncells+1).astype('uint32')
    return sums,counts

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--season',action='append',default=[]);ap.add_argument('--force',action='store_true');args=ap.parse_args()
    OUT.mkdir(parents=True,exist_ok=True);STREAM.mkdir(parents=True,exist_ok=True)
    token=keyring.get_password(SERVICE,USERNAME)
    if not token:raise SystemExit('LAADS_EDL_TOKEN_NOT_CONFIGURED')
    grid=pd.read_csv(GRID).sort_values('cell_id').reset_index(drop=True);ncells=len(grid)
    if not np.array_equal(grid.cell_id.to_numpy(),np.arange(ncells)):raise ValueError('CHIRPS cell IDs must be contiguous')
    maps={t:cell_map(grid,t)[0] for t in TILES};pixels={t:np.bincount(maps[t].ravel(),minlength=ncells+1)[1:] for t in TILES}
    inventory=pd.read_csv(INVENTORY).fillna({'status':'MISSING'});all_seasons=sorted(inventory.winter_season.unique())
    selected=sorted(set(args.season or all_seasons));unknown=set(selected)-set(all_seasons)
    if unknown:raise SystemExit(f'Unknown season(s): {sorted(unknown)}')
    done=set()
    if CSV.exists() and not args.force:
        try:done=set(pd.read_csv(CSV,usecols=['season']).season.astype(str).unique())
        except Exception:done=set()
    if args.force and CSV.exists():CSV.unlink();done=set()
    import importlib.util
    sys.path.insert(0,str(ROOT/'src'))
    from process_lst_8day_governorate_series import download_granule,parse_transform
    session=requests.Session();session.headers.update({'Authorization':'Bearer '+token,'User-Agent':'SyriaFromSpace-MOD11A2-CHIRPS-cell-processor/1.0'})
    manifest={'product':'MOD11A2.061','grid':'CHIRPS v3 RNL 0.05-degree cell footprints','cell_count':ncells,'tiles':list(TILES),'tile_pixel_size_m':PIX,'qa':'Same strict QA definition as governorate MOD11A2 analysis','scale':'raw LST * 0.02 - 273.15 C','seasons':{},'resampling':'MODIS 1-km pixel centres assigned to densified CHIRPS cell footprints; all_touched=False','seasonal_temporal_aggregation':'Compute each 8-day composite mean per CHIRPS cell, then average valid composite means equally within season; pixel observation counts retained separately','interpretation':'Cell-level seasonal clear-sky LST summaries; not 2-m air temperature'}
    if MANIFEST.exists() and not args.force:
        try:manifest=json.loads(MANIFEST.read_text(encoding='utf-8'))
        except Exception:pass
    for season in selected:
        if season in done:print('SKIP_COMPLETED',season,flush=True);continue
        inv=inventory[inventory.winter_season.eq(season)]
        grouped={date:list(g.itertuples(index=False)) for date,g in inv.groupby('composite_start',sort=True)}
        if len(grouped)!=27:raise ValueError(f'{season}: expected 27 8-day composites, got {len(grouped)}')
        sums={p:np.zeros(ncells+1,dtype='float64') for p in ('day','night')};counts={p:np.zeros(ncells+1,dtype='uint64') for p in ('day','night')};valid_dates={p:np.zeros(ncells+1,dtype='uint16') for p in ('day','night')}
        processed_dates=0;missing_dates=[]
        print('SEASON_START',season,'DATES',len(grouped),flush=True)
        for date,records in sorted(grouped.items()):
            found={r.tile:r for r in records if r.status=='FOUND'}
            if not found:missing_dates.append(date);continue
            date_counts={p:np.zeros(ncells+1,dtype='uint32') for p in ('day','night')};date_sums={p:np.zeros(ncells+1,dtype='float64') for p in ('day','night')}
            with tempfile.TemporaryDirectory(prefix=date.replace('-','')+'_',dir=STREAM) as td:
                for tile in TILES:
                    if tile not in found:continue
                    row=found[tile];dest=Path(td)/row.filename
                    download_granule(session,{'bytes':int(row.bytes),'archive_url':row.archive_url,'filename':row.filename},dest)
                    transform=parse_transform(dest);expected=TILES[tile]
                    if abs(transform.c-expected[0])>.01 or abs(transform.f-expected[1])>.01:raise RuntimeError(f'Unexpected MODIS tile georeferencing: {row.filename}')
                    h=SD(str(dest),SDC.READ)
                    try:
                        if len(h.datasets())!=12:raise RuntimeError(f'Unexpected SDS count in {row.filename}')
                        ids=maps[tile]
                        for period,lstname,qcname in [('day','LST_Day_1km','QC_Day'),('night','LST_Night_1km','QC_Night')]:
                            raw=h.select(lstname).get();qc=h.select(qcname).get()
                            if raw.shape!=(N,N) or qc.shape!=(N,N):raise RuntimeError(f'Unexpected array shape: {row.filename}')
                            ss,cc=aggregate_one(raw,qc,ids,ncells);date_sums[period]+=ss;date_counts[period]+=cc;counts[period]+=cc
                    finally:h.end()
            for period in ('day','night'):
                present=date_counts[period]>0;date_mean=np.divide(date_sums[period],date_counts[period],out=np.zeros(ncells+1,dtype='float64'),where=present)
                sums[period]+=date_mean;valid_dates[period]+=present.astype('uint16')
            processed_dates+=1
            if processed_dates%5==0:print('DATES',season,processed_dates,'/',len(grouped),'last',date,flush=True)
        day=np.divide(sums['day'][1:],valid_dates['day'][1:],out=np.full(ncells,np.nan),where=valid_dates['day'][1:]>0)
        night=np.divide(sums['night'][1:],valid_dates['night'][1:],out=np.full(ncells,np.nan),where=valid_dates['night'][1:]>0)
        frame=pd.DataFrame({'season':season,'cell_id':grid.cell_id.to_numpy(),'longitude':grid.longitude.to_numpy(),'latitude':grid.latitude.to_numpy(),'day_lst_strict_mean_c':day,'night_lst_strict_mean_c':night,'day_night_strict_difference_c':day-night,'day_valid_pixel_observations':counts['day'][1:],'night_valid_pixel_observations':counts['night'][1:],'day_valid_dates':valid_dates['day'][1:],'night_valid_dates':valid_dates['night'][1:],'modis_pixels_in_cell':pixels['h20v05']+pixels['h21v05'],'composite_dates_processed':processed_dates,'composite_dates_expected':len(grouped)})
        frame.to_csv(CSV,mode='a',header=not CSV.exists(),index=False,float_format='%.8f')
        summary={'composite_dates_expected':len(grouped),'composite_dates_processed':processed_dates,'missing_dates':missing_dates,'cells_with_day_lst':int(frame.day_lst_strict_mean_c.notna().sum()),'cells_with_night_lst':int(frame.night_lst_strict_mean_c.notna().sum()),'median_day_valid_dates':float(frame.day_valid_dates.median()),'median_night_valid_dates':float(frame.night_valid_dates.median()),'median_day_valid_pixel_observations':float(frame.day_valid_pixel_observations.median()),'median_night_valid_pixel_observations':float(frame.night_valid_pixel_observations.median())}
        manifest['seasons'][season]=summary;MANIFEST.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        print('SEASON_DONE',season,json.dumps(summary),flush=True)
    print('ALL_DONE',json.dumps({'seasons_completed':len(manifest['seasons']),'csv':str(CSV),'manifest':str(MANIFEST)}),flush=True)
if __name__=='__main__':main()
