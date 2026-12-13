import json, hashlib, sys
from pathlib import Path
import rasterio
root=Path(sys.argv[1])
components={'AETI':'wapor_v3_aeti_syria_archive','E':'wapor_v3_e_syria_archive','I':'wapor_v3_i_syria_archive','T':'wapor_v3_t_syria_archive'}
all_errors=[]
for comp,folder in components.items():
    d=root/folder; manifests=sorted(d.glob('*.json')); tifs=sorted(d.glob('*.tif'))
    dates=set(); hashes=set(); errors=[]; bytes_total=0; dtypes=set(); crss=set(); nodatas=set(); dims=set(); units=set(); scales=set()
    for mp in manifests:
        try:
            m=json.loads(mp.read_text(encoding='utf-8')); code=m.get('raster_code'); date=m.get('temporal_start'); out=Path(m['output_file'])
            if not out.is_absolute(): out=d/out
            if not out.exists(): errors.append(f'{mp.name}: output missing'); continue
            if date in dates: errors.append(f'{mp.name}: duplicate temporal_start {date}')
            dates.add(date)
            if code is None: errors.append(f'{mp.name}: missing raster_code')
            h=hashlib.sha256()
            with out.open('rb') as f:
                for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
            digest=h.hexdigest(); hashes.add(digest)
            if digest != m.get('output_sha256'): errors.append(f'{mp.name}: SHA256 mismatch')
            size=out.stat().st_size; bytes_total+=size
            if size != m.get('output_size_bytes'): errors.append(f'{mp.name}: file size mismatch')
            with rasterio.open(out) as ds:
                dtypes.add(ds.dtypes[0]); crss.add(str(ds.crs)); nodatas.add(ds.nodata); dims.add((ds.width,ds.height))
                if ds.width != m.get('columns') or ds.height != m.get('rows'): errors.append(f'{mp.name}: dimensions mismatch')
                if ds.nodata != m.get('nodata'): errors.append(f'{mp.name}: nodata mismatch')
                if str(ds.crs) != 'EPSG:4326': errors.append(f'{mp.name}: CRS mismatch {ds.crs}')
            units.add(m.get('source_unit')); scales.add(m.get('source_scale_factor'))
        except Exception as e: errors.append(f'{mp.name}: {type(e).__name__}: {e}')
    if len(manifests)!=252: errors.append(f'expected 252 manifests, found {len(manifests)}')
    if len(tifs)!=252: errors.append(f'expected 252 TIFFs, found {len(tifs)}')
    if len(dates)!=252: errors.append(f'expected 252 unique dates, found {len(dates)}')
    if len(hashes)!=len(manifests): errors.append(f'hash uniqueness {len(hashes)}/{len(manifests)}')
    print(json.dumps({'component':comp,'manifests':len(manifests),'tiffs':len(tifs),'unique_dates':len(dates),'unique_hashes':len(hashes),'bytes':bytes_total,'dtype':sorted(dtypes),'crs':sorted(crss),'dimensions':[list(x) for x in sorted(dims)],'nodata':sorted(str(x) for x in nodatas),'units':sorted(str(x) for x in units),'scale_factors':sorted(str(x) for x in scales),'errors':errors},ensure_ascii=False))
    all_errors += [f'{comp}: {e}' for e in errors]
print('AUDIT_STATUS='+('PASS' if not all_errors else 'FAIL'))
if all_errors: print('\n'.join(all_errors)); sys.exit(2)
