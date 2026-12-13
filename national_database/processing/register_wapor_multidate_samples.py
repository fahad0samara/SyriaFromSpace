from pathlib import Path
import json, hashlib, subprocess, csv
R=Path(__file__).resolve().parent; ROOT=R.parent; PILOT=R/'wapor_v3_source_pilot'
BOUNDARY=ROOT/'admin_boundaries'/'extracted'/'syr_admin0.geojson'; SCRIPT=R/'wapor_v3_syria_source_pilot.py'; CSV=R/'wapor_aeti_multidate_clip_metrics_v1.csv'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def q(s): return "'"+str(s).replace("'","''")+"'"
def j(v): return q(json.dumps(v,ensure_ascii=False,separators=(',',':')))+'::jsonb'
def execute(sql):
 p=subprocess.run(['psql','-X','-v','ON_ERROR_STOP=1','-h','127.0.0.1','-p','55440','-U','postgres','-d','syria_national_dev','-At','-c',sql],capture_output=True,text=True,encoding='utf-8')
 if p.returncode: raise RuntimeError(p.stderr or p.stdout)
 return p.stdout.strip()
with CSV.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
for row in rows:
 date=row['date']
 if date=='2018-01-01': continue
 tif=Path(row['raster']); manifest=tif.with_suffix('.json')
 if not all(p.is_file() for p in (tif,manifest,BOUNDARY,SCRIPT)): raise FileNotFoundError(date)
 m=json.loads(manifest.read_text(encoding='utf-8')); digest=sha(tif)
 if digest!=row['sha256'] or digest!=m['output_sha256'] or tif.stat().st_size!=int(row['clip_bytes']): raise RuntimeError('Hash/size mismatch: '+date)
 code=row['code']; run_code='WAPOR_V3_SYRIA_ADMIN0_CLIP_'+date.replace('-','')+'D1_V1'
 params={'layer':'L2-AETI-D','raster_code':code,'date':date,'clip_method':'exact Syria Admin0 polygon mask','raw_values_preserved':True,'scale_factor':m['source_scale_factor'],'unit':m['source_unit'],'valid_pixels':m['valid_pixel_count'],'raw_min':m['valid_raw_min'],'raw_max':m['valid_raw_max'],'output_sha256':digest}
 env={'database':'loopback development PostgreSQL 17/PostGIS','runner':'register_wapor_multidate_samples.py'}
 sql='''DO $$ DECLARE rid bigint; BEGIN
 INSERT INTO platform.processing_run (run_code,pipeline_name,pipeline_version,parameters,environment_json,started_at,completed_at,status,operator_label,log_uri)
 VALUES ('''+','.join([q(run_code),q('wapor_v3_syria_admin0_clip'),q('1.0'),j(params),j(env),'now()','now()',q('succeeded'),q('local development workflow'),q(manifest.resolve().as_uri())])+''') RETURNING run_id INTO rid;
 '''
 ios=[('input',m['source_url'],'remote_cog',None,None,None,'Official FAO WaPOR v3 global COG source',{'code':code}),('input',BOUNDARY.resolve().as_uri(),'file',sha(BOUNDARY),BOUNDARY.stat().st_size,None,'OCHA Syria Admin0 boundary GeoJSON',{'adm0_pcode':'SYR'}),('input',SCRIPT.resolve().as_uri(),'file',sha(SCRIPT),SCRIPT.stat().st_size,None,'Exact polygon clipping script',{}),('output',tif.resolve().as_uri(),'geotiff',digest,tif.stat().st_size,int(m['valid_pixel_count']),'Syria Admin0 polygon-clipped AETI dekadal raster',{'width':m['columns'],'height':m['rows'],'crs':m['source_raster']['crs'],'nodata':m['nodata'],'scale_factor':m['source_scale_factor'],'unit':m['source_unit']})]
 for role,uri,typ,h,size,count,desc,meta in ios:
  sql+='INSERT INTO platform.processing_run_io (run_id,io_role,resource_uri,resource_type,sha256,size_bytes,record_count,description,metadata) VALUES (rid,'+','.join([q(role),q(uri),q(typ),q(h) if h else 'NULL',str(size) if size is not None else 'NULL',str(count) if count is not None else 'NULL',q(desc),j(meta)])+');\n'
 assetmeta={'provider':'FAO WaPOR v3','layer':'L2-AETI-D','raster_code':code,'source_url':m['source_url'],'boundary_adm0_pcode':'SYR','boundary_sha256':m['boundary_sha256'],'clip_method':m['clip_method'],'valid_pixel_count':m['valid_pixel_count'],'raw_min':m['valid_raw_min'],'raw_max':m['valid_raw_max'],'raw_values_preserved':True}
 sql+="INSERT INTO platform.source_asset (version_id,run_id,asset_role,asset_uri,media_type,file_format,file_size_bytes,sha256,crs,width_px,height_px,nodata_value,scale_factor,add_offset,time_start,time_end,metadata) VALUES (6,rid,"+','.join([q('intermediate'),q(tif.resolve().as_uri()),q('image/tiff'),q('GeoTIFF'),str(tif.stat().st_size),q(digest),q(m['source_raster']['crs']),str(m['columns']),str(m['rows']),'-9999','0.1','0',q(m['temporal_start']+'T00:00:00Z')+'::timestamptz',q(m['temporal_end']+'T23:59:59Z')+'::timestamptz',j(assetmeta)])+");\n END $$; SELECT run_id,run_code,status FROM platform.processing_run WHERE run_code="+q(run_code)+';'
 print(execute('BEGIN;\n'+sql+'\nCOMMIT;'))
print('REGISTRATION_COMPLETE')

