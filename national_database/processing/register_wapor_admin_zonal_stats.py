import pathlib,json,hashlib,subprocess,sys,importlib.metadata,platform
ROOT=pathlib.Path(r"C:\Users\fahad\AppData\Local\Temp\sfs_chirps3_pentad_validation\esa_cci_soil_moisture_syria_national_2001_2024\national_database_v0_1")
R=ROOT/"reports"; OUT=R/"wapor_admin_zonal_stats_v1"
RUN="WAPOR_V3_SYRIA_ADMIN_ZONAL_2018_2024_V1"
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def uri(p): return pathlib.Path(p).resolve().as_uri()
def q(v):
    if v is None: return "NULL"
    return "'"+str(v).replace("'","''")+"'"
def jb(v): return q(json.dumps(v,ensure_ascii=False,separators=(",",":")))+"::jsonb"
def file_record(p,role,typ,description,record_count=None,metadata=None,sha_override=None,size_override=None):
    p=pathlib.Path(p); return {"io_role":role,"uri":uri(p),"type":typ,"sha":sha_override or sha(p),"size":size_override if size_override is not None else p.stat().st_size,"records":record_count,"description":description,"metadata":metadata or {}}

# Collect every actual monthly raster used by the zonal calculation.
inputs=[]
for comp in ("aeti","e","i","t"):
    invp=R/f"wapor_{comp}_syria_monthly_inventory_v1.json"
    inv=json.loads(invp.read_text(encoding="utf-8"))
    for a in inv["assets"]:
        p=pathlib.Path(a["local_path"])
        if not p.exists(): raise FileNotFoundError(p)
        actual=sha(p)
        if actual!=a["sha256"]: raise RuntimeError(f"SHA256 mismatch for {p}")
        inputs.append({"io_role":"input","uri":a["asset_uri"],"type":"raster","sha":actual,"size":a["file_size_bytes"],"records":a["valid_pixel_count"],"description":f"WaPOR v3 monthly {comp.upper()} {a['month']} Syria national clipped raster","metadata":{"component":comp.upper(),"month":a["month"],"unit":a["unit"],"crs":a["crs"],"scale_factor":a["scale_factor"]}})
    inputs.append(file_record(invp,"input","json",f"WaPOR {comp.upper()} monthly inventory manifest",84,{"component":comp.upper(),"period":"2018-01/2024-12"}))
for lev in (0,1,2,3):
    p=ROOT/"admin_boundaries"/"extracted"/f"syr_admin{lev}.geojson"
    inputs.append(file_record(p,"input","geojson",f"OCHA COD-AB Syria ADM{lev} boundary polygons",None,{"level":f"ADM{lev}"}))
inputs.append(file_record(R/"wapor_v3_syria_monthly_national_series_v1.csv","input","csv","Independent national WaPOR monthly series used for roll-up validation",336,{"purpose":"national cross-check"}))
script=R/"build_wapor_admin_zonal_stats_v1.py"
inputs.append(file_record(script,"input","python","Exact fractional-area ADM3 zonal statistics pipeline",None,{"script_version":"1.0"}))
outputs=[]
for lev,count in (("ADM1",4704),("ADM2",20832),("ADM3",91392)):
    p=OUT/f"wapor_{lev.lower()}_monthly_2018_2024.csv"
    outputs.append(file_record(p,"output","csv",f"WaPOR {lev} monthly area-weighted zonal statistics 2018-2024",count,{"level":lev,"components":4,"months":84}))
for fname,typ,desc,count in (
("WAPOR_ADMIN_ZONAL_STATS_QA_v1.json","json","WaPOR administrative zonal statistics QA and checks",None),
("wapor_adm1_rollup_validation.csv","csv","ADM1 roll-up validation against independent national series",336),
("admin_hierarchy_area_reconciliation.csv","csv","ADM3-to-ADM2-to-ADM1 polygon area reconciliation",76)):
    outputs.append(file_record(OUT/fname,"output",typ,desc,count,{}))
all_io=inputs+outputs
params={"components":["AETI","E","I","T"],"period_start":"2018-01","period_end":"2024-12","months_per_component":84,"admin_unit_counts":{"ADM1":14,"ADM2":62,"ADM3":272},"method":"native WaPOR grid; EPSG:6933 equal-area cell weighting; exact fractional polygon-cell intersection for boundary pixels; ADM2/ADM1 are roll-ups of child weighted sums and areas","output_rows":116928,"source_dataset_version_id":6}
env={"python":platform.python_version(),"numpy":importlib.metadata.version("numpy"),"rasterio":importlib.metadata.version("rasterio"),"shapely":importlib.metadata.version("shapely"),"pyproj":importlib.metadata.version("pyproj"),"platform":platform.platform()}
sql=[]
sql.append("BEGIN;")
sql.append(f"""WITH r AS (
 INSERT INTO platform.processing_run(run_code,pipeline_name,pipeline_version,code_repository,code_commit,parameters,environment_json,started_at,completed_at,status,operator_label,log_uri)
 VALUES ({q(RUN)},'wapor_admin_zonal_statistics','1.0.0',{q(str(ROOT.parent.parent))},NULL,{jb(params)},{jb(env)},now(),now(),'succeeded','Authorized project workflow',{q(str(OUT/'WAPOR_ADMIN_ZONAL_STATS_QA_v1.json'))})
 ON CONFLICT(run_code) DO UPDATE SET pipeline_version=EXCLUDED.pipeline_version,parameters=EXCLUDED.parameters,environment_json=EXCLUDED.environment_json,completed_at=now(),status='succeeded',log_uri=EXCLUDED.log_uri
 RETURNING run_id
)
INSERT INTO platform.processing_run_io(run_id,io_role,resource_uri,resource_type,sha256,size_bytes,record_count,description,metadata)
SELECT r.run_id,v.io_role,v.resource_uri,v.resource_type,v.sha256,v.size_bytes,v.record_count,v.description,v.metadata
FROM r CROSS JOIN (VALUES
""")
vals=[]
for x in all_io:
    vals.append("("+",".join([q(x["io_role"]),q(x["uri"]),q(x["type"]),q(x["sha"]),str(x["size"]),("NULL" if x["records"] is None else str(x["records"])),q(x["description"]),jb(x["metadata"])])+")")
sql.append(",\n".join(vals))
sql.append(""") AS v(io_role,resource_uri,resource_type,sha256,size_bytes,record_count,description,metadata)
ON CONFLICT(run_id,io_role,resource_uri) DO UPDATE SET resource_type=EXCLUDED.resource_type,sha256=EXCLUDED.sha256,size_bytes=EXCLUDED.size_bytes,record_count=EXCLUDED.record_count,description=EXCLUDED.description,metadata=EXCLUDED.metadata;
""")
sql.append(f"""WITH r AS (SELECT run_id FROM platform.processing_run WHERE run_code={q(RUN)})
INSERT INTO platform.source_asset(version_id,run_id,asset_role,asset_uri,media_type,file_format,file_size_bytes,sha256,crs,resolution_text,time_start,time_end,metadata)
SELECT 6,r.run_id,'intermediate',v.asset_uri,'text/csv','CSV',v.file_size_bytes,v.sha256,'EPSG:4326','0.0009765625 degree native WaPOR grid; EPSG:6933 equal-area weighting',TIMESTAMPTZ '2018-01-01 00:00:00+00',TIMESTAMPTZ '2024-12-31 23:59:59+00',v.metadata
FROM r CROSS JOIN (VALUES
""")
asset_vals=[]
for lev in ("ADM1","ADM2","ADM3"):
    p=OUT/f"wapor_{lev.lower()}_monthly_2018_2024.csv"
    m={"derived_product":"WaPOR v3 monthly administrative zonal statistics","admin_level":lev,"period":"2018-01/2024-12","components":["AETI","E","I","T"],"months_per_component":84,"row_count":{"ADM1":4704,"ADM2":20832,"ADM3":91392}[lev],"method_version":"1.0","weighting":"EPSG:6933 equal-area area weighting; exact boundary cell fractions"}
    asset_vals.append("("+",".join([q(uri(p)),str(p.stat().st_size),q(sha(p)),jb(m)])+")")
sql.append(",\n".join(asset_vals))
sql.append(""") AS v(asset_uri,file_size_bytes,sha256,metadata)
ON CONFLICT(version_id,asset_uri) DO UPDATE SET run_id=EXCLUDED.run_id,asset_role=EXCLUDED.asset_role,media_type=EXCLUDED.media_type,file_format=EXCLUDED.file_format,file_size_bytes=EXCLUDED.file_size_bytes,sha256=EXCLUDED.sha256,crs=EXCLUDED.crs,resolution_text=EXCLUDED.resolution_text,time_start=EXCLUDED.time_start,time_end=EXCLUDED.time_end,metadata=EXCLUDED.metadata;
""")
sql.append("""
CREATE TABLE IF NOT EXISTS platform.wapor_admin_monthly_stats (
 run_id bigint NOT NULL REFERENCES platform.processing_run(run_id),
 source_version_id bigint NOT NULL REFERENCES platform.dataset_version(version_id),
 component text NOT NULL CHECK (component IN ('AETI','E','I','T')),
 month date NOT NULL,
 admin_level text NOT NULL CHECK (admin_level IN ('ADM1','ADM2','ADM3')),
 admin_code text NOT NULL,
 admin_name text NOT NULL,
 parent_code text,
 unit text NOT NULL,
 area_weighted_mean_mm_month double precision,
 admin_area_km2 double precision NOT NULL CHECK (admin_area_km2>0),
 valid_area_km2 double precision NOT NULL CHECK (valid_area_km2>=0),
 coverage_pct double precision NOT NULL CHECK (coverage_pct>=0 AND coverage_pct<=100),
 fractional_pixel_equivalents double precision NOT NULL CHECK (fractional_pixel_equivalents>=0),
 method_version text NOT NULL DEFAULT '1.0',
 created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(component,month,admin_level,admin_code)
);
CREATE INDEX IF NOT EXISTS idx_wapor_admin_monthly_lookup ON platform.wapor_admin_monthly_stats(admin_level,admin_code,component,month);
CREATE INDEX IF NOT EXISTS idx_wapor_admin_monthly_parent ON platform.wapor_admin_monthly_stats(parent_code,component,month);
COMMENT ON TABLE platform.wapor_admin_monthly_stats IS 'WaPOR v3 2018-2024 monthly area-weighted administrative statistics, derived from national clipped monthly rasters. ADM2/ADM1 are roll-ups from ADM3; boundary pixels use fractional cell intersection in EPSG:6933.';
CREATE TEMP TABLE wapor_admin_stage (
 component text, month text, level text, code text, name text, parent_code text, unit text,
 area_weighted_mean_mm_month double precision, admin_area_km2 double precision, valid_area_km2 double precision,
 coverage_pct double precision, fractional_pixel_equivalents double precision
);
""")
for lev in ("adm1","adm2","adm3"):
    p=OUT/f"wapor_{lev}_monthly_2018_2024.csv"
    sql.append(f"\\copy wapor_admin_stage(component,month,level,code,name,parent_code,unit,area_weighted_mean_mm_month,admin_area_km2,valid_area_km2,coverage_pct,fractional_pixel_equivalents) FROM '{str(p)}' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')")
sql.append(f"""
INSERT INTO platform.wapor_admin_monthly_stats(run_id,source_version_id,component,month,admin_level,admin_code,admin_name,parent_code,unit,area_weighted_mean_mm_month,admin_area_km2,valid_area_km2,coverage_pct,fractional_pixel_equivalents,method_version)
SELECT (SELECT run_id FROM platform.processing_run WHERE run_code={q(RUN)}),6,component,to_date(month||'-01','YYYY-MM-DD'),level,code,name,parent_code,unit,area_weighted_mean_mm_month,admin_area_km2,valid_area_km2,coverage_pct,fractional_pixel_equivalents,'1.0'
FROM wapor_admin_stage
ON CONFLICT(component,month,admin_level,admin_code) DO UPDATE SET run_id=EXCLUDED.run_id,source_version_id=EXCLUDED.source_version_id,admin_name=EXCLUDED.admin_name,parent_code=EXCLUDED.parent_code,unit=EXCLUDED.unit,area_weighted_mean_mm_month=EXCLUDED.area_weighted_mean_mm_month,admin_area_km2=EXCLUDED.admin_area_km2,valid_area_km2=EXCLUDED.valid_area_km2,coverage_pct=EXCLUDED.coverage_pct,fractional_pixel_equivalents=EXCLUDED.fractional_pixel_equivalents,method_version=EXCLUDED.method_version,created_at=now();
GRANT SELECT ON platform.wapor_admin_monthly_stats TO syria_api_readonly;
COMMIT;
""")
sqlpath=R/"register_wapor_admin_zonal_stats_v1.sql"
sqlpath.write_text("\n".join(sql),encoding="utf-8")
psql=r"C:\Program Files\PostgreSQL\17\bin\psql.exe"
res=subprocess.run([psql,"-h","127.0.0.1","-p","55440","-U","postgres","-d","syria_national_dev","-X","-v","ON_ERROR_STOP=1","-f",str(sqlpath)],capture_output=True,text=True,encoding="utf-8")
print("PSQL_RC",res.returncode); print(res.stdout[-6000:]); print(res.stderr[-3000:])
if res.returncode: sys.exit(res.returncode)
check="select (select count(*) from platform.wapor_admin_monthly_stats) stats_rows,(select count(*) from platform.processing_run_io where run_id=(select run_id from platform.processing_run where run_code='"+RUN+"')) io_records,(select count(*) from platform.source_asset where run_id=(select run_id from platform.processing_run where run_code='"+RUN+"')) output_assets,(select status from platform.processing_run where run_code='"+RUN+"') status;"
res=subprocess.run([psql,"-h","127.0.0.1","-p","55440","-U","postgres","-d","syria_national_dev","-X","-A","-F","|","-c",check],capture_output=True,text=True,encoding="utf-8")
print("DB_CHECK",res.stdout,res.stderr)
