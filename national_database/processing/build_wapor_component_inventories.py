import json,sys
from pathlib import Path
root=Path(sys.argv[1])
for comp in ['AETI','E','I','T']:
    mapset={'AETI':'L2-AETI-D','E':'L2-E-D','I':'L2-I-D','T':'L2-T-D'}[comp]
    folder=root/f'wapor_v3_{comp.lower()}_syria_archive'
    assets=[]
    for mp in sorted(folder.glob('*.json')):
        m=json.loads(mp.read_text(encoding='utf-8')); out=Path(m['output_file'])
        start=m['temporal_start']; end=m['temporal_end']
        assets.append({'dataset_code':'FAO_WAPOR_V3_L2','version_id':6,'asset_role':'intermediate','mapset':mapset,'raster_code':m['raster_code'],'time_start':start,'time_end':end,'asset_uri':out.as_uri(),'local_path':str(out),'manifest_path':str(mp),'media_type':'image/tiff','file_format':'GeoTIFF','file_size_bytes':m['output_size_bytes'],'sha256':m['output_sha256'],'crs':m['source_raster']['crs'],'width_px':m['columns'],'height_px':m['rows'],'dtype':m['source_raster']['dtype'],'nodata':m['nodata'],'scale_factor':m['source_scale_factor'],'add_offset':m['source_offset'],'unit':m['source_unit'],'valid_pixel_count':m['valid_pixel_count'],'valid_raw_min':m['valid_raw_min'],'valid_raw_max':m['valid_raw_max'],'source_url':m['source_url'],'source_size_bytes':m['source_size_bytes'],'source_version_hash':m['source_version_hash'],'boundary_sha256':m['boundary_sha256'],'processing_note':m['note']})
    assets.sort(key=lambda x:x['time_start'])
    if len(assets)!=252: raise SystemExit(f'{comp}: expected 252 assets, got {len(assets)}')
    if len({x['time_start'] for x in assets})!=252: raise SystemExit(f'{comp}: duplicate dates')
    total=sum(x['file_size_bytes'] for x in assets)
    max_scaled=max(x['valid_raw_max']*x['scale_factor']+x['add_offset'] for x in assets)
    display_max=max(0.5,round(max_scaled*2+0.499999)/2)
    doc={'inventory_version':'1.0','created_utc':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'dataset_code':'FAO_WAPOR_V3_L2','dataset_version_id':6,'dataset_version_label':'v3-L2','product':f'FAO WaPOR v3 Level 2 {mapset} dekadal','component':comp,'mapset':mapset,'period':[assets[0]['time_start'],assets[-1]['time_start']],'catalog_scene_count':252,'local_scene_count':len(assets),'unique_temporal_starts':len({x['time_start'] for x in assets}),'asset_role':'intermediate','boundary_source':'OCHA COD-AB Syria Admin0 polygon (adm0_pcode=SYR)','boundary_sha256':assets[0]['boundary_sha256'],'crs':assets[0]['crs'],'dimensions':[assets[0]['width_px'],assets[0]['height_px']],'dtype':assets[0]['dtype'],'nodata':assets[0]['nodata'],'scale_factor':assets[0]['scale_factor'],'offset':assets[0]['add_offset'],'unit':assets[0]['unit'],'raw_values_preserved':True,'display_min':0.0,'display_max':display_max,'total_local_bytes':total,'unique_sha256_count':len({x['sha256'] for x in assets}),'assets':assets,'limitations':['National polygon-clipped derivatives of official global FAO WaPOR COG assets; not original global rasters.','Raw source values are retained; scale factor and offset must be applied for physical units.','Dekadal product; each scene temporal_end follows provider catalog metadata.']}
    target=root/f'wapor_{comp.lower()}_syria_archive_inventory_v1.json'
    target.write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'component':comp,'assets':len(assets),'bytes':total,'dtype':doc['dtype'],'nodata':doc['nodata'],'scale':doc['scale_factor'],'unit':doc['unit'],'display_max':display_max,'inventory':str(target)}))
