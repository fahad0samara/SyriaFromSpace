from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import json, subprocess, re, os, io
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
WAPOR_INVENTORY_DIR = Path(os.environ.get("SFS_WAPOR_INVENTORY_DIR", PACKAGE_ROOT / "data" / "catalog"))
WAPOR_ASSET_ROOT = Path(os.environ.get("SFS_WAPOR_ASSET_ROOT", PACKAGE_ROOT / "data" / "rasters"))
WAPOR_INVENTORY = WAPOR_INVENTORY_DIR / "wapor_aeti_syria_archive_inventory_v1.json"
WAPOR_MONTHLY_INVENTORY = WAPOR_INVENTORY_DIR / "wapor_v3_syria_monthly_archive_inventory_v1.json"
WAPOR_MONTHLY_DISPLAY = {"AETI":100.0,"E":30.0,"I":2.0,"T":70.0}
WAPOR_COMPONENTS = {"AETI":"wapor_aeti_syria_archive_inventory_v1.json","E":"wapor_e_syria_archive_inventory_v1.json","I":"wapor_i_syria_archive_inventory_v1.json","T":"wapor_t_syria_archive_inventory_v1.json"}
PG = os.environ.get("SFS_PSQL_EXE", r"C:\Program Files\PostgreSQL\17\bin\psql.exe")
CONN = ["-h",os.environ.get("SFS_PGHOST","127.0.0.1"),"-p",os.environ.get("SFS_PGPORT","55440"),"-U",os.environ.get("SFS_PGUSER","syria_api_readonly"),"-d",os.environ.get("SFS_PGDATABASE","syria_national_dev"),"-X","-q","-t","-A","-v","ON_ERROR_STOP=1"]
HOST, PORT = os.environ.get("SFS_API_HOST","127.0.0.1"), int(os.environ.get("SFS_API_PORT","8008"))

def resolve_asset_path(scene):
    raw = Path(str(scene["local_path"]).replace("/", os.sep))
    if raw.is_absolute() and raw.exists():
        return raw
    candidate = WAPOR_ASSET_ROOT / raw
    if candidate.exists():
        return candidate
    raise FileNotFoundError(f"WaPOR raster not found: {candidate}. Set SFS_WAPOR_ASSET_ROOT to the directory containing the archive folders.")

def query(sql):
    p = subprocess.run([PG,*CONN,"-c",sql],capture_output=True,text=True,encoding="utf-8",timeout=60)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or "Database query failed")
    out=p.stdout.strip()
    return json.loads(out) if out else []

def send_json(h, status, payload):
    raw=json.dumps(payload,ensure_ascii=False).encode("utf-8")
    h.send_response(status); h.send_header("Content-Type","application/json; charset=utf-8")
    h.send_header("Content-Length",str(len(raw))); h.send_header("Access-Control-Allow-Origin","http://127.0.0.1:8009")
    h.end_headers(); h.wfile.write(raw)

def send_png(h, status, raw):
    h.send_response(status); h.send_header("Content-Type","image/png")
    h.send_header("Content-Length",str(len(raw)))
    h.send_header("Access-Control-Allow-Origin","http://127.0.0.1:8009")
    h.send_header("Cache-Control","no-store")
    h.end_headers(); h.wfile.write(raw)

def load_wapor_inventory(component="AETI"):
    component=str(component).upper()
    if component not in WAPOR_COMPONENTS:
        raise ValueError("component must be AETI, E, I, or T")
    inventory=WAPOR_INVENTORY_DIR/WAPOR_COMPONENTS[component]
    doc=json.loads(inventory.read_text(encoding="utf-8"))
    return doc, {x["time_start"]:x for x in doc["assets"]}

def load_wapor_monthly_inventory(component="AETI"):
    component=str(component).upper()
    if component not in WAPOR_COMPONENTS:
        raise ValueError("component must be AETI, E, I, or T")
    doc=json.loads(WAPOR_MONTHLY_INVENTORY.read_text(encoding="utf-8"))
    row=doc["components"][component]
    inv=json.loads((WAPOR_INVENTORY_DIR/row["inventory_json"]).read_text(encoding="utf-8")) if row.get("inventory_json") else None
    if inv is None:
        inv=json.loads((WAPOR_INVENTORY_DIR/f"wapor_{component.lower()}_syria_monthly_inventory_v1.json").read_text(encoding="utf-8"))
    return inv, {x["month"]:x for x in inv["assets"]}

def load_wapor_monthly_series(component="AETI"):
    import csv
    component=str(component).upper()
    if component not in WAPOR_COMPONENTS:
        raise ValueError("component must be AETI, E, I, or T")
    path=WAPOR_INVENTORY_DIR/f"wapor_{component.lower()}_syria_monthly_national_series_v1.csv"
    with path.open("r",encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=84 or rows[0]["month"]!="2018-01" or rows[-1]["month"]!="2024-12":
        raise RuntimeError("National monthly summary series is incomplete")
    return [{"month":x["month"],"area_weighted_mean":float(x["area_weighted_mean_mm_month"]),"valid_pixels":int(x["valid_pixels"]),"valid_area_km2":float(x["valid_area_km2"])} for x in rows]

def load_wapor_admin_series(level,code,component):
    component=str(component).upper()
    if component not in WAPOR_COMPONENTS:
        raise ValueError("component must be AETI, E, I, or T")
    sql=f"""SELECT coalesce(json_agg(row_to_json(x) ORDER BY x."month"),'[]'::json)
    FROM (
      SELECT to_char(month,'YYYY-MM') AS "month",
        area_weighted_mean_mm_month area_weighted_mean,
        admin_area_km2,valid_area_km2,coverage_pct,
        fractional_pixel_equivalents,admin_name AS name,parent_code,unit
      FROM platform.wapor_admin_monthly_stats
      WHERE admin_level='{level}' AND admin_code='{code}' AND component='{component}'
    ) x"""
    rows=query(sql)
    if len(rows)!=84 or rows[0]["month"]!="2018-01" or rows[-1]["month"]!="2024-12":
        raise RuntimeError(f"Missing or incomplete WaPOR series for {level} {code} {component}")
    return rows


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))
    def do_GET(self):
        u=urlparse(self.path); path=u.path; q=parse_qs(u.query)
        try:
            if path=="/api/wapor/national-anomaly-area":
                component=q.get("component",["AETI"])[0].upper()
                if component not in WAPOR_COMPONENTS: raise ValueError("component must be AETI, E, I, or T")
                sql=f"""WITH current_data AS (
                    SELECT admin_code,month,area_weighted_mean_mm_month AS current_value,
                           valid_area_km2,coverage_pct
                    FROM platform.wapor_admin_monthly_stats
                    WHERE source_version_id=6 AND admin_level='ADM3' AND component='{component}'
                ), reference AS (
                    SELECT c.admin_code,c.month,count(b.*) AS baseline_n,
                           avg(b.area_weighted_mean_mm_month) AS baseline_mean
                    FROM current_data c
                    JOIN platform.wapor_admin_monthly_stats b
                      ON b.source_version_id=6 AND b.admin_level='ADM3' AND b.component='{component}'
                     AND b.admin_code=c.admin_code
                     AND extract(month FROM b.month)=extract(month FROM c.month)
                     AND extract(year FROM b.month)<>extract(year FROM c.month)
                    GROUP BY c.admin_code,c.month
                ), classified AS (
                    SELECT c.month,c.valid_area_km2,c.coverage_pct,
                           c.current_value-r.baseline_mean AS anomaly
                    FROM current_data c JOIN reference r USING(admin_code,month)
                    WHERE r.baseline_n=6
                ), monthly AS (
                    SELECT month,count(*) AS unit_count,sum(valid_area_km2) AS classified_area_km2,
                           sum(valid_area_km2) FILTER(WHERE anomaly < -0.000001) AS below_area_km2,
                           sum(valid_area_km2) FILTER(WHERE anomaly > 0.000001) AS above_area_km2,
                           sum(valid_area_km2) FILTER(WHERE abs(anomaly)<=0.000001) AS near_normal_area_km2,
                           avg(coverage_pct) AS mean_unit_coverage_pct
                    FROM classified GROUP BY month
                )
                SELECT coalesce(json_agg(json_build_object(
                    'month',to_char(month,'YYYY-MM'),'unit_count',unit_count,
                    'classified_area_km2',classified_area_km2,
                    'below_area_km2',coalesce(below_area_km2,0),
                    'above_area_km2',coalesce(above_area_km2,0),
                    'near_normal_area_km2',coalesce(near_normal_area_km2,0),
                    'below_pct',100*coalesce(below_area_km2,0)/nullif(classified_area_km2,0),
                    'above_pct',100*coalesce(above_area_km2,0)/nullif(classified_area_km2,0),
                    'near_normal_pct',100*coalesce(near_normal_area_km2,0)/nullif(classified_area_km2,0),
                    'mean_unit_coverage_pct',mean_unit_coverage_pct
                ) ORDER BY month),'[]'::json)
                FROM monthly"""
                rows=query(sql)
                if len(rows)!=84: raise RuntimeError(f"Expected 84 monthly summaries, got {len(rows)}")
                data={"component":component,"period":["2018-01","2024-12"],"count":len(rows),
                      "classification_level":"ADM3","rows":rows,
                      "method":"area of ADM3 units classified by the sign of each unit's leave-one-year-out same-calendar-month anomaly; weighted by valid_area_km2",
                      "caution":"This is the area of administrative units whose zonal mean is below/above its reference, not the fraction of individual raster pixels below/above reference."}
            elif path=="/api/wapor/admin-series":
                level=q.get("level",["ADM1"])[0]
                code=q.get("code",[""])[0]
                component=q.get("component",["AETI"])[0].upper()
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if not re.fullmatch(r"SYR(?:\.\d{3}){1,3}",code): raise ValueError("Choose a valid administrative code")
                rows=load_wapor_admin_series(level,code,component)
                data={"component":component,"level":level,"code":code,"name":rows[0]["name"],"period":["2018-01","2024-12"],"count":len(rows),"unit":"mm/month","spatial_statistic":"fractional-area-weighted mean on native WaPOR grid","weighting":"EPSG:6933 equal-area cell area × exact administrative polygon-cell fraction","rows":rows}
            elif path=="/api/wapor/admin-anomaly":
                level=q.get("level",["ADM1"])[0]
                component=q.get("component",["AETI"])[0].upper()
                month=q.get("month",[""])[0]
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if component not in WAPOR_COMPONENTS: raise ValueError("component must be AETI, E, I, or T")
                if not re.fullmatch(r"2018-(0[1-9]|1[0-2])|2019-(0[1-9]|1[0-2])|202[0-4]-(0[1-9]|1[0-2])",month):
                    raise ValueError("WaPOR monthly anomaly supports 2018-01 through 2024-12")
                digit=level[-1]
                code_col=f"adm{digit}_pcode"
                name_col=f"adm{digit}_name"
                parent_col="adm1_pcode" if level=="ADM2" else ("adm2_pcode" if level=="ADM3" else "adm0_pcode")
                parent_expr=f"a.{parent_col}" if level!="ADM1" else "NULL::text"
                sql=f"""WITH current_data AS (
                    SELECT admin_code,admin_name,parent_code,area_weighted_mean_mm_month AS current_value,
                           admin_area_km2,valid_area_km2,coverage_pct,month
                    FROM platform.wapor_admin_monthly_stats
                    WHERE source_version_id=6 AND admin_level='{level}' AND component='{component}'
                      AND month='{month}-01'::date
                ), reference AS (
                    SELECT b.admin_code,count(*) AS baseline_n,
                           avg(b.area_weighted_mean_mm_month) AS baseline_mean,
                           stddev_samp(b.area_weighted_mean_mm_month) AS baseline_sd
                    FROM platform.wapor_admin_monthly_stats b
                    JOIN current_data c ON c.admin_code=b.admin_code
                    WHERE b.source_version_id=6 AND b.admin_level='{level}' AND b.component='{component}'
                      AND extract(month FROM b.month)=extract(month FROM c.month)
                      AND extract(year FROM b.month)<>extract(year FROM c.month)
                    GROUP BY b.admin_code
                )
                SELECT coalesce(json_agg(json_build_object(
                    'type','Feature','geometry',ST_AsGeoJSON(a.geom_valid)::json,
                    'properties',json_build_object(
                        'code',a.{code_col},'name',a.{name_col},'parent_code',{parent_expr},
                        'value',CASE WHEN '{component}'='I' THEN c.current_value-r.baseline_mean
                                     WHEN r.baseline_sd>0 THEN (c.current_value-r.baseline_mean)/r.baseline_sd
                                     WHEN c.current_value=r.baseline_mean THEN 0 ELSE NULL END,
                        'current_value',c.current_value,'baseline_mean',r.baseline_mean,
                        'baseline_sd',r.baseline_sd,'anomaly_mm',c.current_value-r.baseline_mean,
                        'zscore',CASE WHEN '{component}'='I' THEN NULL
                                      WHEN r.baseline_sd>0 THEN (c.current_value-r.baseline_mean)/r.baseline_sd
                                      WHEN c.current_value=r.baseline_mean THEN 0 ELSE NULL END,
                        'pct_anomaly',CASE WHEN abs(r.baseline_mean)>0.000001
                                           THEN 100.0*(c.current_value-r.baseline_mean)/r.baseline_mean ELSE NULL END,
                        'baseline_n',r.baseline_n,'unit','mm/month',
                        'coverage_pct',c.coverage_pct,'valid_area_km2',c.valid_area_km2,
                        'admin_area_km2',c.admin_area_km2
                    )
                ) ORDER BY a.{code_col}),'[]'::json)
                FROM admin_ref.syria_adm{digit} a
                LEFT JOIN current_data c ON c.admin_code=a.{code_col}
                LEFT JOIN reference r ON r.admin_code=c.admin_code
                WHERE a.geom_valid IS NOT NULL"""
                features=query(sql)
                vals=[float(f["properties"]["value"]) for f in features if f["properties"]["value"] is not None]
                zs=[float(f["properties"]["zscore"]) for f in features if f["properties"]["zscore"] is not None]
                data={"type":"FeatureCollection","features":features,"level":level,"component":component,"month":month,
                      "unit":"mm/month","anomaly_unit":"mm/month" if component=="I" else "standard deviations",
                      "display_metric":"absolute_anomaly_mm" if component=="I" else "standardized_anomaly_zscore",
                      "unit_count":len(features),"valid_units":len(vals),"missing_units":len(features)-len(vals),
                      "baseline":{"method":"leave-one-year-out calendar-month climatology; current year excluded",
                                  "period":"2018-2024","years_used":6,"baseline_month":"same calendar month in the other six years"},
                      "value_range":[min(vals),max(vals)] if vals else None,
                      "zscore_range":[min(zs),max(zs)] if zs else None,
                      "source":"WaPOR v3 L2 monthly derivatives; fractional-area-weighted administrative statistics"}
            elif path=="/api/wapor/admin-choropleth":
                level=q.get("level",["ADM1"])[0]
                component=q.get("component",["AETI"])[0].upper()
                month=q.get("month",[""])[0]
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if component not in WAPOR_COMPONENTS: raise ValueError("component must be AETI, E, I, or T")
                if not re.fullmatch(r"2018-(0[1-9]|1[0-2])|2019-(0[1-9]|1[0-2])|202[0-4]-(0[1-9]|1[0-2])",month):
                    raise ValueError("WaPOR monthly choropleth supports 2018-01 through 2024-12")
                digit=level[-1]
                code_col=f"adm{digit}_pcode"
                name_col=f"adm{digit}_name"
                parent_col="adm1_pcode" if level=="ADM2" else ("adm2_pcode" if level=="ADM3" else "adm0_pcode")
                parent_expr=f"a.{parent_col}" if level!="ADM1" else "NULL::text"
                sql=f"""SELECT coalesce(json_agg(json_build_object(
                    'type','Feature',
                    'geometry',ST_AsGeoJSON(a.geom_valid)::json,
                    'properties',json_build_object(
                        'code',a.{code_col},'name',a.{name_col},'parent_code',{parent_expr},
                        'value',s.area_weighted_mean_mm_month,'unit',coalesce(s.unit,'mm/month'),
                        'coverage_pct',s.coverage_pct,'valid_area_km2',s.valid_area_km2,
                        'admin_area_km2',s.admin_area_km2,'fractional_pixel_equivalents',s.fractional_pixel_equivalents,
                        'component','{component}','month','{month}'
                    )
                ) ORDER BY a.{code_col}),'[]'::json)
                FROM admin_ref.syria_adm{digit} a
                LEFT JOIN platform.wapor_admin_monthly_stats s
                  ON s.admin_level='{level}' AND s.admin_code=a.{code_col}
                 AND s.source_version_id=6 AND s.component='{component}' AND s.month='{month}-01'::date
                WHERE a.geom_valid IS NOT NULL"""
                features=query(sql)
                values=[float(f["properties"]["value"]) for f in features if f["properties"]["value"] is not None]
                reference=query(f"""SELECT json_build_object(
                    'min',min(area_weighted_mean_mm_month),
                    'breaks',to_json(percentile_cont(ARRAY[0.2,0.4,0.6,0.8]) WITHIN GROUP (ORDER BY area_weighted_mean_mm_month)),
                    'max',max(area_weighted_mean_mm_month),'count',count(*),
                    'period_start','2018-01','period_end','2024-12'
                ) FROM platform.wapor_admin_monthly_stats
                WHERE source_version_id=6 AND admin_level='{level}' AND component='{component}'""")
                data={"type":"FeatureCollection","features":features,"level":level,"component":component,"month":month,
                      "unit":"mm/month","unit_count":len(features),"valid_units":len(values),"missing_units":len(features)-len(values),
                      "min":min(values) if values else None,"max":max(values) if values else None,
                      "temporal_reference":reference,
                      "classification":"fixed temporal quantiles (2018-2024) or current-month quantiles; selected by UI",
                      "source":"WaPOR v3 L2 monthly derivatives; platform.wapor_admin_monthly_stats"}
            elif path=="/api/wapor/monthly/series":
                component=q.get("component",["AETI"])[0].upper()
                rows=load_wapor_monthly_series(component)
                data={"component":component,"period":["2018-01","2024-12"],"count":len(rows),"unit":"mm/month","spatial_statistic":"national area-weighted mean","weighting":"WGS84 geodesic area per EPSG:4326 raster pixel","valid_pixels":rows[0]["valid_pixels"],"valid_area_km2":rows[0]["valid_area_km2"],"rows":rows}
            elif path=="/api/wapor/monthly/scenes":
                component=q.get("component",["AETI"])[0].upper()
                doc,by_month=load_wapor_monthly_inventory(component)
                assets=doc["assets"]
                data={"summary":{"dataset":doc["product"],"component":component,"scene_count":len(assets),"first_date":doc["period"][0],"last_date":doc["period"][1],"total_bytes":doc["summary"]["bytes"],"crs":doc["crs"],"dimensions":doc["dimensions"],"scale_factor":doc["scale_factor"],"unit":doc["unit"],"dtype":doc["dtype"],"display_min":0,"display_max":WAPOR_MONTHLY_DISPLAY[component],"raw_values_preserved":True,"sample_p98":doc["summary"]["sample_p98"],"sample_p99":doc["summary"]["sample_p99"]},"scenes":[{"date":x["month"],"end_date":x["temporal_end"],"file_size_bytes":x["file_size_bytes"],"valid_pixel_count":x["valid_pixel_count"],"raw_min":x["raw_min"],"raw_max":x["raw_max"]} for x in assets]}
            elif path=="/api/wapor/monthly/info":
                component=q.get("component",["AETI"])[0].upper()
                month=q.get("month",[""])[0]
                if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",month): raise ValueError("Use month in YYYY-MM format")
                doc,by_month=load_wapor_monthly_inventory(component)
                scene=by_month.get(month)
                if not scene: raise ValueError("No "+component+" monthly scene for "+month)
                import rasterio
                with rasterio.open(resolve_asset_path(scene)) as src:
                    b=src.bounds; bounds=[float(b.left),float(b.bottom),float(b.right),float(b.top)]
                data={"component":component,"month":month,"date":month,"end_date":scene["temporal_end"],"bounds":bounds,"coordinates":[[bounds[0],bounds[3]],[bounds[2],bounds[3]],[bounds[2],bounds[1]],[bounds[0],bounds[1]]],"valid_pixel_count":scene["valid_pixel_count"],"raw_min":scene["raw_min"],"raw_max":scene["raw_max"],"scale_factor":0.1,"add_offset":0,"unit":"mm/month","dtype":"int16","display_min":0,"display_max":WAPOR_MONTHLY_DISPLAY[component],"display_note":"Display upper bound is rounded from the component's national sampled 98th percentile; values above it are saturated for display only. Raw raster values are unchanged.","aggregation":"sum(dekadal mean daily rate × actual dekad days)"}
            elif path=="/api/wapor/monthly/image":
                component=q.get("component",["AETI"])[0].upper()
                month=q.get("month",[""])[0]
                if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",month): raise ValueError("Use month in YYYY-MM format")
                doc,by_month=load_wapor_monthly_inventory(component)
                scene=by_month.get(month)
                if not scene: raise ValueError("No "+component+" monthly scene for "+month)
                import numpy as np
                import rasterio
                from rasterio.enums import Resampling
                from PIL import Image
                with rasterio.open(resolve_asset_path(scene)) as src:
                    width=1800; height=max(1,round(width*src.height/src.width))
                    band=src.read(1,out_shape=(height,width),resampling=Resampling.bilinear,masked=True)
                values=band.data.astype(np.float32)*0.1
                invalid=np.ma.getmaskarray(band)|~np.isfinite(values)
                top=WAPOR_MONTHLY_DISPLAY[component]
                stops=np.linspace(0.0,top,6,dtype=np.float32)
                colors=np.array([[248,249,230],[217,240,163],[120,198,121],[35,132,67],[8,104,72],[8,48,107]],dtype=np.float32)
                rgba=np.zeros((height,width,4),dtype=np.uint8)
                for channel in range(3): rgba[:,:,channel]=np.interp(values,stops,colors[:,channel]).astype(np.uint8)
                rgba[:,:,3]=np.where(invalid,0,225).astype(np.uint8)
                buffer=io.BytesIO(); Image.fromarray(rgba).save(buffer,format="PNG",optimize=True)
                return send_png(self,200,buffer.getvalue())
            elif path in ("/api/wapor/aeti/scenes","/api/wapor/scenes"):
                component=(q.get("component",["AETI"])[0] if path=="/api/wapor/scenes" else "AETI").upper()
                doc, by_date = load_wapor_inventory(component)
                data={
                    "summary":{
                        "dataset":doc["product"],
                        "component":component,
                        "scene_count":len(doc["assets"]),
                        "first_date":doc["period"][0],
                        "last_date":doc["period"][1],
                        "total_bytes":doc["total_local_bytes"],
                        "crs":doc["crs"],
                        "dimensions":doc["dimensions"],
                        "scale_factor":doc["scale_factor"],
                        "unit":doc["unit"],
                        "raw_values_preserved":doc["raw_values_preserved"],
                        "dtype":doc["dtype"],
                        "display_min":doc["display_min"],
                        "display_max":doc["display_max"]
                    },
                    "scenes":[{
                        "date":x["time_start"],
                        "end_date":x["time_end"],
                        "raster_code":x["raster_code"],
                        "file_size_bytes":x["file_size_bytes"],
                        "valid_pixel_count":x["valid_pixel_count"],
                        "raw_min":x["valid_raw_min"],
                        "raw_max":x["valid_raw_max"]
                    } for x in doc["assets"]]
                }
            elif path in ("/api/wapor/aeti/info","/api/wapor/info"):
                component=(q.get("component",["AETI"])[0] if path=="/api/wapor/info" else "AETI").upper()
                date=q.get("date",[""])[0]
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}",date):
                    raise ValueError("Use a scene date in YYYY-MM-DD format")
                doc, by_date = load_wapor_inventory(component)
                scene=by_date.get(date)
                if not scene:
                    raise ValueError("No "+component+" scene for the selected date")
                import rasterio
                with rasterio.open(resolve_asset_path(scene)) as src:
                    b=src.bounds
                    bounds=[float(b.left),float(b.bottom),float(b.right),float(b.top)]
                data={
                    "component":component,
                    "date":date,"end_date":scene["time_end"],
                    "raster_code":scene["raster_code"],
                    "bounds":bounds,
                    "coordinates":[[bounds[0],bounds[3]],[bounds[2],bounds[3]],[bounds[2],bounds[1]],[bounds[0],bounds[1]]],
                    "valid_pixel_count":scene["valid_pixel_count"],
                    "raw_min":scene["valid_raw_min"],
                    "raw_max":scene["valid_raw_max"],
                    "scale_factor":scene["scale_factor"],
                    "add_offset":scene["add_offset"],
                    "unit":scene["unit"],
                    "dtype":scene["dtype"],
                    "display_min":doc["display_min"],"display_max":doc["display_max"],
                    "display_note":"Fixed component-specific stretch for comparison across dates; values above the upper limit are saturated."
                }
            elif path in ("/api/wapor/aeti/image","/api/wapor/image"):
                component=(q.get("component",["AETI"])[0] if path=="/api/wapor/image" else "AETI").upper()
                date=q.get("date",[""])[0]
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}",date):
                    raise ValueError("Use a scene date in YYYY-MM-DD format")
                doc, by_date = load_wapor_inventory(component)
                scene=by_date.get(date)
                if not scene:
                    raise ValueError("No "+component+" scene for the selected date")
                import numpy as np
                import rasterio
                from rasterio.enums import Resampling
                from PIL import Image
                with rasterio.open(resolve_asset_path(scene)) as src:
                    width=1800
                    height=max(1,round(width*src.height/src.width))
                    band=src.read(1,out_shape=(height,width),resampling=Resampling.bilinear,masked=True)
                values=band.data.astype(np.float32)*scene["scale_factor"]+scene["add_offset"]
                invalid=np.ma.getmaskarray(band) | ~np.isfinite(values)
                stops=np.linspace(float(doc["display_min"]),float(doc["display_max"]),6,dtype=np.float32)
                colors=np.array([[248,249,230],[217,240,163],[120,198,121],[35,132,67],[8,104,72],[8,48,107]],dtype=np.float32)
                rgba=np.zeros((height,width,4),dtype=np.uint8)
                for channel in range(3):
                    rgba[:,:,channel]=np.interp(values,stops,colors[:,channel]).astype(np.uint8)
                rgba[:,:,3]=np.where(invalid,0,225).astype(np.uint8)
                buffer=io.BytesIO()
                Image.fromarray(rgba).save(buffer,format="PNG",optimize=True)
                return send_png(self,200,buffer.getvalue())
            elif path=="/api/health":
                data=query("SELECT json_build_object('status','ok','database',current_database(),'postgres',current_setting('server_version'),'postgis',postgis_lib_version(),'observation_count',(SELECT count(*) FROM platform.observation),'server_time',now())::text")
            elif path=="/api/catalog":
                data=query("""SELECT coalesce(json_agg(row_to_json(x) ORDER BY x.theme_code,x.dataset_code),'[]'::json) FROM (SELECT d.dataset_code,d.title,d.theme_code,d.description,d.citation,d.landing_page_url,d.license_code,v.version_label,v.release_date,v.access_date,v.documentation_url,v.processing_notes,v.is_preferred FROM platform.dataset d LEFT JOIN platform.dataset_version v USING(dataset_id)) x""")
            elif path=="/api/provenance":
                data=query("""SELECT coalesce(json_agg(row_to_json(x) ORDER BY x.dataset_code),'[]'::json) FROM (
                    SELECT d.dataset_code,d.title,v.version_label,
                    count(a.asset_id)::int AS asset_count,
                    count(a.asset_id) FILTER (WHERE a.asset_role='original')::int AS original_assets,
                    count(a.asset_id) FILTER (WHERE a.asset_role='intermediate')::int AS intermediate_assets,
                    count(a.asset_id) FILTER (WHERE a.asset_role='metadata')::int AS metadata_assets,
                    count(a.asset_id) FILTER (WHERE a.sha256 IS NOT NULL)::int AS hashed_assets,
                    coalesce(json_agg(json_build_object('role',a.asset_role,'name',regexp_replace(a.asset_uri,'^.*/',''),'sha256',a.sha256,'note',a.metadata->>'inventory_note')) FILTER (WHERE a.asset_id IS NOT NULL),'[]'::json) AS assets
                    FROM platform.dataset d JOIN platform.dataset_version v USING(dataset_id)
                    LEFT JOIN platform.source_asset a USING(version_id)
                    GROUP BY d.dataset_code,d.title,v.version_label
                ) x""")
            elif path=="/api/lineage":
                data=query("""SELECT coalesce(json_agg(row_to_json(x) ORDER BY x.run_id,x.io_role),'[]'::json) FROM (
                    SELECT pr.run_id,pr.run_code,pr.pipeline_name,pr.pipeline_version,pr.status,pr.started_at,pr.completed_at,
                    io.io_role,io.resource_uri,io.resource_type,io.sha256,io.size_bytes,io.record_count,io.description,io.metadata
                    FROM platform.processing_run pr LEFT JOIN platform.processing_run_io io USING(run_id)
                    ORDER BY pr.run_id,io.io_role
                ) x""")
            elif path=="/api/governance":
                data=query("""SELECT coalesce(json_agg(row_to_json(x) ORDER BY x.dataset_code,x.version_label),'[]'::json) FROM (
                    SELECT d.dataset_code,d.title,d.theme_code,d.license_code,d.landing_page_url,d.citation,
                    v.version_id,v.version_label,v.release_date,v.access_date,v.documentation_url,v.is_preferred,
                    CASE WHEN nullif(trim(d.citation),'') IS NULL THEN 'missing' ELSE 'registered' END citation_status,
                    CASE WHEN nullif(trim(d.license_code),'') IS NULL THEN 'missing' ELSE 'registered' END license_status,
                    CASE WHEN nullif(trim(d.landing_page_url),'') IS NULL THEN 'missing' ELSE 'registered' END landing_page_status,
                    CASE WHEN v.version_id IS NULL THEN 'no_version' WHEN v.release_date IS NULL THEN 'release_date_missing' ELSE 'registered' END release_date_status,
                    CASE WHEN v.version_id IS NULL THEN 'no_version' WHEN v.access_date IS NULL THEN 'access_date_missing' ELSE 'registered' END access_date_status,
                    CASE WHEN v.version_id IS NULL THEN 'no_version' WHEN nullif(trim(v.documentation_url),'') IS NULL THEN 'missing' ELSE 'registered' END documentation_status,
                    coalesce(a.asset_count,0) asset_count,coalesce(a.assets_with_sha256,0) assets_with_sha256,a.last_asset_added,
                    coalesce(a.processing_runs,0) processing_runs,coalesce(a.successful_runs,0) successful_runs,
                    coalesce(c.coverage_records,0) coverage_records,coalesce(c.complete_coverage_records,0) complete_coverage_records,
                    coalesce(c.partial_coverage_records,0) partial_coverage_records,c.first_coverage_period,c.last_coverage_period,
                    c.min_expected_units,c.max_observed_units
                    FROM platform.dataset d LEFT JOIN platform.dataset_version v USING(dataset_id)
                    LEFT JOIN LATERAL (SELECT count(*) asset_count,count(*) FILTER(WHERE nullif(trim(sa.sha256::text),'') IS NOT NULL) assets_with_sha256,max(sa.created_at) last_asset_added,
                        count(DISTINCT sa.run_id) FILTER(WHERE sa.run_id IS NOT NULL) processing_runs,
                        count(DISTINCT sa.run_id) FILTER(WHERE sa.run_id IS NOT NULL AND pr.status='succeeded') successful_runs
                        FROM platform.source_asset sa LEFT JOIN platform.processing_run pr USING(run_id) WHERE sa.version_id=v.version_id) a ON true
                    LEFT JOIN LATERAL (SELECT count(*) coverage_records,count(*) FILTER(WHERE coverage_status='complete') complete_coverage_records,
                        count(*) FILTER(WHERE coverage_status='partial') partial_coverage_records,min(t.start_at) first_coverage_period,max(t.end_at) last_coverage_period,
                        min(expected_units) min_expected_units,max(observed_units) max_observed_units
                        FROM platform.dataset_coverage dc LEFT JOIN platform.time_interval t USING(time_id) WHERE dc.version_id=v.version_id) c ON true
                ) x""")
            elif path=="/api/indicators":
                theme=q.get("theme",[""])[0]
                if theme and not re.fullmatch(r"[a-z_]{2,30}",theme): raise ValueError("Invalid theme")
                where=("WHERE i.theme_code='"+theme+"'" if theme else "")
                data=query(f"""SELECT coalesce(json_agg(row_to_json(x) ORDER BY x.theme_code,x.indicator_code),'[]'::json) FROM (SELECT i.indicator_code,i.indicator_name,i.theme_code,i.description,iv.definition_version,iv.unit_code,iv.value_type,iv.temporal_statistic,iv.spatial_statistic,iv.formula_text,iv.valid_min,iv.valid_max,iv.baseline_start,iv.baseline_end,iv.qa_method,iv.uncertainty_notes,d.dataset_code,d.title AS dataset_title,v.version_label,v.processing_notes AS dataset_processing_notes FROM platform.indicator i JOIN platform.indicator_version iv USING(indicator_id) LEFT JOIN platform.indicator_dataset_support ids USING(indicator_id) LEFT JOIN platform.dataset d USING(dataset_id) LEFT JOIN platform.dataset_version v USING(dataset_id) {where}) x""")
            elif path=="/api/periods":
                data=query("""SELECT coalesce(json_agg(row_to_json(x) ORDER BY x.start_at),'[]'::json) FROM (SELECT interval_code,interval_type,start_at,end_at,calendar_year,calendar_month FROM platform.time_interval WHERE interval_type IN ('month','year')) x""")
            elif path=="/api/summary":
                indicator=q.get("indicator",[""])[0]
                if indicator and not re.fullmatch(r"[A-Z0-9_]{2,80}",indicator): raise ValueError("Invalid indicator")
                filt=("WHERE i.indicator_code='"+indicator+"'" if indicator else "")
                data=query(f"""SELECT coalesce(json_agg(row_to_json(x)),'[]'::json) FROM (SELECT i.indicator_code,i.indicator_name,i.theme_code,iv.unit_code,iv.temporal_statistic,count(o.observation_id) records,count(o.value_numeric) valid_values,count(*) FILTER(WHERE o.qa_status='missing') missing_values,count(DISTINCT o.spatial_unit_id) spatial_units,min(t.start_at) first_period,max(t.start_at) last_period,round(100.0*count(o.value_numeric)/nullif(count(o.observation_id),0),2) valid_pct FROM platform.indicator i JOIN platform.indicator_version iv USING(indicator_id) LEFT JOIN platform.observation o USING(indicator_version_id) LEFT JOIN platform.time_interval t USING(time_id) {filt} GROUP BY i.indicator_code,i.indicator_name,i.theme_code,iv.unit_code,iv.temporal_statistic ORDER BY i.theme_code,i.indicator_code) x""")
            elif path=="/api/series":
                indicator=q.get("indicator",[""])[0]
                start=q.get("start",["2001-01"])[0]
                end=q.get("end",["2024-12"])[0]
                if not re.fullmatch(r"[A-Z0-9_]{2,80}",indicator): raise ValueError("Choose a valid indicator")
                if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",start) or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",end) or start>end: raise ValueError("Use valid start/end months (YYYY-MM)")
                sql=f"""SELECT coalesce(json_agg(row_to_json(x) ORDER BY x."month"_label),'[]'::json) FROM (
                    SELECT to_char(t.start_at AT TIME ZONE 'UTC','YYYY-MM') AS month_label,
                    round((sum(o.value_numeric*su.area_km2) FILTER (WHERE o.value_numeric IS NOT NULL AND su.area_km2>0) /
                    nullif(sum(su.area_km2) FILTER (WHERE o.value_numeric IS NOT NULL AND su.area_km2>0),0))::numeric,4) area_weighted_mean,
                    count(*) FILTER (WHERE o.value_numeric IS NOT NULL) valid_cells,
                    count(*) FILTER (WHERE o.value_numeric IS NULL) missing_cells,
                    count(*) records, max(iv.unit_code) unit_code
                    FROM platform.observation o JOIN platform.indicator_version iv USING(indicator_version_id)
                    JOIN platform.indicator i USING(indicator_id) JOIN platform.spatial_unit su USING(spatial_unit_id)
                    JOIN platform.spatial_unit_set ss USING(unit_set_id) JOIN platform.time_interval t USING(time_id)
                    WHERE i.indicator_code='{indicator}' AND t.interval_type='month'
                    AND to_char(t.start_at AT TIME ZONE 'UTC','YYYY-MM') BETWEEN '{start}' AND '{end}'
                    AND ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
                    GROUP BY t.start_at
                ) x"""
                data=query(sql)
            elif path=="/api/grid.geojson":
                indicator=q.get("indicator",[""])[0]
                month=q.get("month",[""])[0]
                year=q.get("year",[""])[0]
                if not re.fullmatch(r"[A-Z0-9_]{2,80}",indicator): raise ValueError("Choose a valid indicator")
                if year:
                    if not re.fullmatch(r"20\d{2}",year): raise ValueError("Year must be YYYY")
                    period_filter=f"t.interval_type='year' AND t.calendar_year={int(year)}"
                else:
                    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",month): raise ValueError("Month must be YYYY-MM")
                    period_filter=f"t.interval_type='month' AND to_char(t.start_at AT TIME ZONE 'UTC','YYYY-MM')='{month}'"
                sql=f"""SELECT coalesce(json_agg(json_build_object('type','Feature','geometry',ST_AsGeoJSON(ST_Intersection(ST_Transform(su.geom,4326),(SELECT ST_Union(geom_valid) FROM admin_ref.syria_adm1)))::json,'properties',json_build_object('cell',su.unit_code,'indicator',i.indicator_code,'value',o.value_numeric,'unit',iv.unit_code,'qa_status',o.qa_status,'valid_area_fraction',o.valid_area_fraction))),'[]'::json) FROM platform.observation o JOIN platform.indicator_version iv USING(indicator_version_id) JOIN platform.indicator i USING(indicator_id) JOIN platform.spatial_unit su USING(spatial_unit_id) JOIN platform.spatial_unit_set ss USING(unit_set_id) JOIN platform.time_interval t USING(time_id) WHERE i.indicator_code='{indicator}' AND {period_filter} AND ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'"""
                data=query(sql)
            elif path=="/api/admin/units":
                level=q.get("level",["ADM1"])[0]
                parent=q.get("parent",[""])[0]
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if parent and not re.fullmatch(r"[A-Z0-9.]{1,40}",parent): raise ValueError("Invalid parent code")
                digit=level[-1]
                parent_filter=("AND p.unit_code='"+parent+"'" if parent else "")
                data=query(f"""SELECT coalesce(json_agg(row_to_json(x) ORDER BY x.code),'[]'::json) FROM (SELECT su.unit_code code,su.unit_name name,p.unit_code parent_code FROM platform.spatial_unit_set ss JOIN platform.spatial_unit su USING(unit_set_id) LEFT JOIN platform.spatial_unit p ON p.spatial_unit_id=su.parent_spatial_unit_id WHERE ss.unit_set_code='SYR_ADMIN{digit}_CODAB_CANDIDATE' {parent_filter}) x""")
            elif path=="/api/admin.geojson":
                level=q.get("level",["ADM1"])[0]; code=q.get("code",[""])[0]
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if not re.fullmatch(r"SYR(?:\.\d{3}){0,3}",code): raise ValueError("Choose a valid administrative code")
                digit=level[-1]; code_col=f"adm{digit}_pcode"; name_col=f"adm{digit}_name"
                
                data=query(f"""SELECT coalesce(json_agg(json_build_object('type','Feature','geometry',ST_AsGeoJSON(geom_valid)::json,'properties',json_build_object('code',{code_col},'name',{name_col},'bbox',ARRAY[ST_XMin(ST_Envelope(geom_valid)),ST_YMin(ST_Envelope(geom_valid)),ST_XMax(ST_Envelope(geom_valid)),ST_YMax(ST_Envelope(geom_valid))]))),'[]'::json) FROM admin_ref.syria_adm{digit} WHERE {code_col}='{code}'""")
            elif path=="/api/admin/series":
                level=q.get("level",["ADM1"])[0]; code=q.get("code",[""])[0]; indicator=q.get("indicator",[""])[0]
                start=q.get("start",["2001-01"])[0]; end=q.get("end",["2024-12"])[0]
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if not re.fullmatch(r"SYR(?:\.\d{3}){0,3}",code): raise ValueError("Choose a valid administrative code")
                if not re.fullmatch(r"[A-Z0-9_]{2,80}",indicator): raise ValueError("Choose a valid indicator")
                if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",start) or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",end) or start>end: raise ValueError("Use valid start/end months (YYYY-MM)")
                digit=level[-1]; code_col=f"adm{digit}_pcode"; name_col=f"adm{digit}_name"
                sql=f"""WITH a AS (
                    SELECT {code_col} code,{name_col} name,ST_Area(geom_valid::geography)/1000000.0 area_km2 FROM admin_ref.syria_adm{digit} WHERE {code_col}='{code}'
                ), cells AS (
                    SELECT w.grid_unit_code,w.intersection_area_km2,su.spatial_unit_id FROM admin_ref.grid_admin_area_weights w
                    JOIN a ON w.admin_pcode=a.code AND w.admin_level='{level}'
                    JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
                    JOIN platform.spatial_unit su ON su.unit_set_id=ss.unit_set_id AND su.unit_code=w.grid_unit_code
                ), periods AS (
                    SELECT time_id,start_at,to_char(start_at AT TIME ZONE 'UTC','YYYY-MM') month_label
                    FROM platform.time_interval WHERE interval_type='month' AND to_char(start_at AT TIME ZONE 'UTC','YYYY-MM') BETWEEN '{start}' AND '{end}'
                ), obs AS (
                    SELECT c.grid_unit_code,c.intersection_area_km2,p.month_label,o.value_numeric,iv.unit_code
                    FROM cells c CROSS JOIN periods p
                    LEFT JOIN platform.observation o ON o.spatial_unit_id=c.spatial_unit_id AND o.time_id=p.time_id
                      AND o.indicator_version_id=(SELECT iv2.indicator_version_id FROM platform.indicator_version iv2 JOIN platform.indicator i2 USING(indicator_id) WHERE i2.indicator_code='{indicator}' ORDER BY iv2.indicator_version_id DESC LIMIT 1)
                    LEFT JOIN platform.indicator_version iv ON iv.indicator_version_id=o.indicator_version_id
                )
                SELECT coalesce(json_agg(row_to_json(x) ORDER BY x."month"_label),'[]'::json) FROM (
                    SELECT o.month_label,round((sum(o.value_numeric*o.intersection_area_km2) FILTER(WHERE o.value_numeric IS NOT NULL)/nullif(sum(o.intersection_area_km2) FILTER(WHERE o.value_numeric IS NOT NULL),0))::numeric,4) area_weighted_mean,
                    count(*) FILTER(WHERE o.value_numeric IS NOT NULL) valid_cells,count(*) FILTER(WHERE o.value_numeric IS NULL) missing_cells,
                    round((100.0*sum(o.intersection_area_km2) FILTER(WHERE o.value_numeric IS NOT NULL)/nullif(a.area_km2,0))::numeric,2) coverage_pct,
                    round(coalesce(sum(o.intersection_area_km2) FILTER(WHERE o.value_numeric IS NOT NULL),0)::numeric,3) valid_intersection_km2,
                    max(o.unit_code) unit_code,a.name admin_name,a.area_km2 admin_area_km2
                    FROM obs o CROSS JOIN a GROUP BY o.month_label,a.name,a.area_km2 ORDER BY o.month_label
                ) x"""
                data=query(sql)
            elif path=="/api/admin/annual-series":
                level=q.get("level",["ADM1"])[0]; code=q.get("code",[""])[0]; indicator=q.get("indicator",[""])[0]
                start=q.get("start",["2001"])[0]; end=q.get("end",["2024"])[0]
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if not re.fullmatch(r"SYR(?:\.\d{3}){0,3}",code): raise ValueError("Choose a valid administrative code")
                if not re.fullmatch(r"[A-Z0-9_]{2,80}",indicator): raise ValueError("Choose a valid indicator")
                if not re.fullmatch(r"20\d{2}",start) or not re.fullmatch(r"20\d{2}",end) or start>end: raise ValueError("Use valid start/end years (YYYY)")
                digit=level[-1]; code_col=f"adm{digit}_pcode"; name_col=f"adm{digit}_name"
                sql=f"""WITH a AS (
                    SELECT {code_col} code,{name_col} name,ST_Area(geom_valid::geography)/1000000.0 area_km2 FROM admin_ref.syria_adm{digit} WHERE {code_col}='{code}'
                ), cells AS (
                    SELECT w.grid_unit_code,w.intersection_area_km2,su.spatial_unit_id FROM admin_ref.grid_admin_area_weights w
                    JOIN a ON w.admin_pcode=a.code AND w.admin_level='{level}'
                    JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
                    JOIN platform.spatial_unit su ON su.unit_set_id=ss.unit_set_id AND su.unit_code=w.grid_unit_code
                ), periods AS (
                    SELECT time_id,calendar_year year_label FROM platform.time_interval WHERE interval_type='year' AND calendar_year BETWEEN {int(start)} AND {int(end)}
                ), obs AS (
                    SELECT c.grid_unit_code,c.intersection_area_km2,p.year_label,o.value_numeric,iv.unit_code
                    FROM cells c CROSS JOIN periods p
                    LEFT JOIN platform.observation o ON o.spatial_unit_id=c.spatial_unit_id AND o.time_id=p.time_id
                      AND o.indicator_version_id=(SELECT iv2.indicator_version_id FROM platform.indicator_version iv2 JOIN platform.indicator i2 USING(indicator_id) WHERE i2.indicator_code='{indicator}' ORDER BY iv2.indicator_version_id DESC LIMIT 1)
                    LEFT JOIN platform.indicator_version iv ON iv.indicator_version_id=o.indicator_version_id
                )
                SELECT coalesce(json_agg(row_to_json(x) ORDER BY x.year_label),'[]'::json) FROM (
                    SELECT o.year_label,round((sum(o.value_numeric*o.intersection_area_km2) FILTER(WHERE o.value_numeric IS NOT NULL)/nullif(sum(o.intersection_area_km2) FILTER(WHERE o.value_numeric IS NOT NULL),0))::numeric,4) area_weighted_mean,
                    count(*) FILTER(WHERE o.value_numeric IS NOT NULL) valid_cells,count(*) FILTER(WHERE o.value_numeric IS NULL) missing_cells,
                    round((100.0*sum(o.intersection_area_km2) FILTER(WHERE o.value_numeric IS NOT NULL)/nullif(a.area_km2,0))::numeric,2) coverage_pct,
                    round(coalesce(sum(o.intersection_area_km2) FILTER(WHERE o.value_numeric IS NOT NULL),0)::numeric,3) valid_intersection_km2,
                    max(o.unit_code) unit_code,a.name admin_name,a.area_km2 admin_area_km2
                    FROM obs o CROSS JOIN a GROUP BY o.year_label,a.name,a.area_km2 ORDER BY o.year_label
                ) x"""
                data=query(sql)
            elif path=="/api/admin/summary":
                level=q.get("level",["ADM1"])[0]; code=q.get("code",[""])[0]; indicator=q.get("indicator",[""])[0]
                month=q.get("month",[""])[0]; year=q.get("year",[""])[0]
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if not re.fullmatch(r"SYR(?:\.\d{3}){0,3}",code): raise ValueError("Choose a valid administrative code")
                if not re.fullmatch(r"[A-Z0-9_]{2,80}",indicator): raise ValueError("Choose a valid indicator")
                if year:
                    if not re.fullmatch(r"20\d{2}",year): raise ValueError("Year must be YYYY")
                    period_pred=f"t.interval_type='year' AND t.calendar_year={int(year)}"
                else:
                    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",month): raise ValueError("Month must be YYYY-MM")
                    period_pred=f"t.interval_type='month' AND to_char(t.start_at AT TIME ZONE 'UTC','YYYY-MM')='{month}'"
                digit=level[-1]; code_col=f"adm{digit}_pcode"; name_col=f"adm{digit}_name"
                sql=f"""WITH a AS (SELECT {code_col} code,{name_col} name,ST_Area(geom_valid::geography)/1000000.0 area_km2 FROM admin_ref.syria_adm{digit} WHERE {code_col}='{code}'), x AS (
                    SELECT w.grid_unit_code,w.intersection_area_km2,o.value_numeric,o.qa_status,iv.unit_code
                    FROM admin_ref.grid_admin_area_weights w JOIN a ON w.admin_pcode=a.code AND w.admin_level='{level}'
                    JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
                    JOIN platform.spatial_unit su ON su.unit_set_id=ss.unit_set_id AND su.unit_code=w.grid_unit_code
                    LEFT JOIN platform.observation o ON o.spatial_unit_id=su.spatial_unit_id
                      AND o.indicator_version_id=(SELECT iv2.indicator_version_id FROM platform.indicator_version iv2 JOIN platform.indicator i2 USING(indicator_id) WHERE i2.indicator_code='{indicator}' ORDER BY iv2.indicator_version_id DESC LIMIT 1)
                      AND o.time_id=(SELECT t.time_id FROM platform.time_interval t WHERE {period_pred} LIMIT 1)
                    LEFT JOIN platform.indicator_version iv ON iv.indicator_version_id=o.indicator_version_id
                )
                SELECT json_build_object('level','{level}','code',a.code,'name',a.name,'indicator','{indicator}','unit_code',max(x.unit_code),'period', '{year or month}',
                  'admin_area_km2',round(a.area_km2::numeric,3),'intersecting_cells',count(x.grid_unit_code),
                  'valid_cells',count(*) FILTER(WHERE x.value_numeric IS NOT NULL),'missing_cells',count(x.grid_unit_code) FILTER(WHERE x.value_numeric IS NULL),
                  'valid_intersection_km2',round(coalesce(sum(x.intersection_area_km2) FILTER(WHERE x.value_numeric IS NOT NULL),0)::numeric,3),
                  'coverage_pct',round((100.0*coalesce(sum(x.intersection_area_km2) FILTER(WHERE x.value_numeric IS NOT NULL),0)/nullif(a.area_km2,0))::numeric,2),
                  'area_weighted_mean',round((sum(x.value_numeric*x.intersection_area_km2) FILTER(WHERE x.value_numeric IS NOT NULL)/nullif(sum(x.intersection_area_km2) FILTER(WHERE x.value_numeric IS NOT NULL),0))::numeric,4))::text
                FROM a LEFT JOIN x ON true GROUP BY a.code,a.name,a.area_km2"""
                data=query(sql)
            elif path=="/api/admin/compare":
                level=q.get("level",["ADM1"])[0]; indicator=q.get("indicator",[""])[0]
                month=q.get("month",[""])[0]; year=q.get("year",[""])[0]
                if level not in ("ADM1","ADM2","ADM3"): raise ValueError("Level must be ADM1, ADM2, or ADM3")
                if not re.fullmatch(r"[A-Z0-9_]{2,80}",indicator): raise ValueError("Choose a valid indicator")
                if year:
                    if not re.fullmatch(r"20\d{2}",year): raise ValueError("Year must be YYYY")
                    period_pred=f"t.interval_type='year' AND t.calendar_year={int(year)}"
                    period_label=year
                else:
                    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])",month): raise ValueError("Month must be YYYY-MM")
                    period_pred=f"t.interval_type='month' AND to_char(t.start_at AT TIME ZONE 'UTC','YYYY-MM')='{month}'"
                    period_label=month
                digit=level[-1]; code_col=f"adm{digit}_pcode"; name_col=f"adm{digit}_name"
                sql=f"""WITH a AS (
                    SELECT {code_col} code,{name_col} name,ST_Area(geom_valid::geography)/1000000.0 area_km2
                    FROM admin_ref.syria_adm{digit}
                ), x AS (
                    SELECT w.admin_pcode code,w.grid_unit_code,w.intersection_area_km2,o.value_numeric,o.qa_status,iv.unit_code
                    FROM admin_ref.grid_admin_area_weights w
                    JOIN platform.spatial_unit_set ss ON ss.unit_set_code='SYR_GRID_025DEG_CANDIDATE'
                    JOIN platform.spatial_unit su ON su.unit_set_id=ss.unit_set_id AND su.unit_code=w.grid_unit_code
                    LEFT JOIN platform.observation o ON o.spatial_unit_id=su.spatial_unit_id
                      AND o.indicator_version_id=(SELECT iv2.indicator_version_id FROM platform.indicator_version iv2 JOIN platform.indicator i2 USING(indicator_id) WHERE i2.indicator_code='{indicator}' ORDER BY iv2.indicator_version_id DESC LIMIT 1)
                      AND o.time_id=(SELECT t.time_id FROM platform.time_interval t WHERE {period_pred} LIMIT 1)
                    LEFT JOIN platform.indicator_version iv ON iv.indicator_version_id=o.indicator_version_id
                    WHERE w.admin_level='{level}'
                )
                SELECT coalesce(json_agg(row_to_json(z) ORDER BY z.name),'[]'::json) FROM (
                  SELECT a.code,a.name,round(a.area_km2::numeric,3) admin_area_km2,
                    count(x.grid_unit_code) intersecting_cells,
                    count(x.grid_unit_code) FILTER(WHERE x.value_numeric IS NOT NULL) valid_cells,
                    count(x.grid_unit_code) FILTER(WHERE x.value_numeric IS NULL) missing_cells,
                    round(coalesce(sum(x.intersection_area_km2) FILTER(WHERE x.value_numeric IS NOT NULL),0)::numeric,3) valid_intersection_km2,
                    round((100.0*coalesce(sum(x.intersection_area_km2) FILTER(WHERE x.value_numeric IS NOT NULL),0)/nullif(a.area_km2,0))::numeric,2) coverage_pct,
                    round((sum(x.value_numeric*x.intersection_area_km2) FILTER(WHERE x.value_numeric IS NOT NULL)/nullif(sum(x.intersection_area_km2) FILTER(WHERE x.value_numeric IS NOT NULL),0))::numeric,4) area_weighted_mean,
                    max(x.unit_code) unit_code,'{indicator}' indicator,'{period_label}' period,'{level}' level
                  FROM a LEFT JOIN x ON x.code=a.code GROUP BY a.code,a.name,a.area_km2
                ) z"""
                data=query(sql)
            else:
                return send_json(self,404,{"error":"Not found"})
            return send_json(self,200,{"data":data})
        except (ValueError,RuntimeError,subprocess.TimeoutExpired) as e:
            return send_json(self,400,{"error":str(e)})
        except Exception as e:
            return send_json(self,500,{"error":"Internal API error","detail":str(e)})

if __name__=="__main__":
    print(f"Syria National Data API listening on http://{HOST}:{PORT}")
    ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()


