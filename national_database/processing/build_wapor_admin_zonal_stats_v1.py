import json,csv,pathlib,time,hashlib,warnings
warnings.filterwarnings("ignore",category=DeprecationWarning)
import numpy as np
import rasterio
from rasterio.features import rasterize,geometry_window
from shapely.geometry import shape,Polygon,mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer,Geod

ROOT=pathlib.Path(r"C:\Users\fahad\AppData\Local\Temp\sfs_chirps3_pentad_validation\esa_cci_soil_moisture_syria_national_2001_2024\national_database_v0_1")
ADMIN=ROOT/"admin_boundaries"/"extracted"; REPORTS=ROOT/"reports"
INV_PATHS={c:REPORTS/f"wapor_{c.lower()}_syria_monthly_inventory_v1.json" for c in ("AETI","E","I","T")}
OUT=REPORTS/"wapor_admin_zonal_stats_v1"; OUT.mkdir(exist_ok=True)
geod=Geod(ellps="WGS84")
to6933=Transformer.from_crs("EPSG:4326","EPSG:6933",always_xy=True).transform
t0=time.time()

# ADM3 is the finest administrative partition. ADM2 and ADM1 results are exact hierarchical sums of ADM3 children.
gj=json.loads((ADMIN/"syr_admin3.geojson").read_text(encoding="utf-8"))
features=gj["features"]
units=[]
for f in features:
    p=f["properties"]; geom=shape(f["geometry"])
    if not geom.is_valid: geom=geom.buffer(0)
    area=shp_transform(to6933,geom).area
    units.append({"level":"ADM3","code":p["adm3_pcode"],"name":p["adm3_name"],"adm2_code":p["adm2_pcode"],"adm1_code":p["adm1_pcode"],"geometry":f["geometry"],"geom":geom,"admin_area_km2":area/1e6})
adm2_units={}
adm1_units={}
for lev,filename in ((2,"syr_admin2.geojson"),(1,"syr_admin1.geojson")):
    d=json.loads((ADMIN/filename).read_text(encoding="utf-8"))
    target=adm2_units if lev==2 else adm1_units
    for f in d["features"]:
        p=f["properties"]; geom=shape(f["geometry"])
        if not geom.is_valid: geom=geom.buffer(0)
        area=shp_transform(to6933,geom).area
        code=p[f"adm{lev}_pcode"]
        target[code]={"level":f"ADM{lev}","code":code,"name":p[f"adm{lev}_name"],"admin_area_km2":area/1e6}
print("ADMIN_COUNTS",{"ADM1":len(adm1_units),"ADM2":len(adm2_units),"ADM3":len(units)},flush=True)
missing2=sorted({u["adm2_code"] for u in units}-set(adm2_units))
missing1=sorted({u["adm1_code"] for u in units}-set(adm1_units))
if missing2 or missing1: raise RuntimeError(f"Missing hierarchy parents ADM2={missing2} ADM1={missing1}")
if len({u["code"] for u in units})!=len(units): raise RuntimeError("Duplicate ADM3 pcode")

first_inv=json.loads(INV_PATHS["AETI"].read_text(encoding="utf-8")); first=first_inv["assets"][0]
with rasterio.open(first["local_path"]) as src0:
    width,height=src0.width,src0.height; transform=src0.transform; crs=src0.crs; nodata=src0.nodata
    profile={"width":width,"height":height,"transform":list(transform),"crs":str(crs),"nodata":nodata}
    row_area=np.empty(height,dtype=np.float64)
    for r in range(height):
        x0,y0=transform*(0,r); x1,y1=transform*(1,r+1)
        cell=Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
        row_area[r]=shp_transform(to6933,cell).area
print("GRID",profile,flush=True)

pix_parts=[]; unit_parts=[]; frac_parts=[]
with rasterio.open(first["local_path"]) as src:
    for ui,u in enumerate(units):
        win=geometry_window(src,[u["geometry"]],boundless=False).round_offsets().round_lengths()
        r0,c0=int(win.row_off),int(win.col_off); h,w=int(win.height),int(win.width); tr=src.window_transform(win)
        center=rasterize([(u["geometry"],1)],out_shape=(h,w),transform=tr,fill=0,dtype="uint8").astype(bool)
        boundary_band=u["geom"].boundary.buffer(max(abs(transform.a),abs(transform.e))*0.75)
        boundary=rasterize([(mapping(boundary_band),1)],out_shape=(h,w),transform=tr,fill=0,all_touched=True,dtype="uint8").astype(bool)
        inside=center & ~boundary
        lr,lc=np.where(inside)
        if len(lr):
            pix_parts.append(((lr+r0)*width+(lc+c0)).astype(np.int32))
            unit_parts.append(np.full(len(lr),ui,dtype=np.uint16))
            frac_parts.append(np.ones(len(lr),dtype=np.float32))
        br,bc=np.where(boundary)
        geom6933=shp_transform(to6933,u["geom"])
        bp=[]; bf=[]
        for rr,cc in zip(br.tolist(),bc.tolist()):
            gr=r0+rr; gc=c0+cc
            x0,y0=transform*(gc,gr); x1,y1=transform*(gc+1,gr+1)
            cell=Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
            cell6933=shp_transform(to6933,cell)
            if cell6933.area<=0: continue
            inter=geom6933.intersection(cell6933)
            if inter.is_empty: continue
            fraction=max(0.0,min(1.0,inter.area/cell6933.area))
            if fraction>1e-10: bp.append(gr*width+gc); bf.append(fraction)
        if bp:
            pix_parts.append(np.asarray(bp,dtype=np.int32)); unit_parts.append(np.full(len(bp),ui,dtype=np.uint16)); frac_parts.append(np.asarray(bf,dtype=np.float32))
        if (ui+1)%25==0 or ui+1==len(units): print("ADM3_WEIGHTS",ui+1,"/",len(units),"elapsed_s",round(time.time()-t0,1),flush=True)

pixel_index=np.concatenate(pix_parts); unit_index=np.concatenate(unit_parts); fraction=np.concatenate(frac_parts)
area_weight=fraction*row_area[pixel_index//width]
print("WEIGHTS",len(pixel_index),"unique_pixels",len(np.unique(pixel_index)),"elapsed_s",round(time.time()-t0,1),flush=True)
fraction_sum=np.bincount(pixel_index,weights=fraction,minlength=width*height); used=fraction_sum>0
diag={"mapped_pixels":int(used.sum()),"fraction_sum_min":float(fraction_sum[used].min()),"fraction_sum_p01":float(np.quantile(fraction_sum[used],.01)),"fraction_sum_median":float(np.median(fraction_sum[used])),"fraction_sum_p99":float(np.quantile(fraction_sum[used],.99)),"fraction_sum_max":float(fraction_sum[used].max()),"fraction_sum_gt_1_001":int(np.sum(fraction_sum>1.001)),"fraction_sum_lt_0_999":int(np.sum((fraction_sum>0)&(fraction_sum<.999)))}
print("FRACTION_DIAGNOSTICS",diag,flush=True)
del fraction_sum,used

all_rows=[]
for comp in ("AETI","E","I","T"):
    inv=json.loads(INV_PATHS[comp].read_text(encoding="utf-8")); assets=sorted(inv["assets"],key=lambda x:x["month"])
    if len(assets)!=84: raise RuntimeError(f"{comp} expected 84 months, found {len(assets)}")
    for mi,asset in enumerate(assets):
        with rasterio.open(asset["local_path"]) as src:
            if src.width!=width or src.height!=height or src.transform!=transform or src.crs!=crs: raise RuntimeError("Raster grid mismatch")
            vals=src.read(1).ravel()[pixel_index]; valid=vals!=src.nodata
            if not np.any(valid): raise RuntimeError("No valid data "+comp+" "+asset["month"])
            ids=unit_index[valid]; weights=area_weight[valid]; fractions=fraction[valid]
            values=vals[valid].astype(np.float64)*float(inv["scale_factor"])
            area3=np.bincount(ids,weights=weights,minlength=len(units))
            sum3=np.bincount(ids,weights=values*weights,minlength=len(units))
            px3=np.bincount(ids,weights=fractions,minlength=len(units))
        # ADM3 rows
        for ui,u in enumerate(units):
            a=float(area3[ui]); all_rows.append({"component":comp,"month":asset["month"],"level":"ADM3","code":u["code"],"name":u["name"],"parent_code":u["adm2_code"],"unit":"mm/month","area_weighted_mean_mm_month":float(sum3[ui]/a) if a>0 else None,"admin_area_km2":u["admin_area_km2"],"valid_area_km2":a/1e6,"coverage_pct":min(100.0,100*a/(u["admin_area_km2"]*1e6)) if u["admin_area_km2"]>0 else None,"fractional_pixel_equivalents":float(px3[ui])})
        # Roll up sums and support, not means, to parent polygons.
        ix2={k:i for i,k in enumerate(adm2_units)}; ix1={k:i for i,k in enumerate(adm1_units)}
        child2=np.array([ix2[u["adm2_code"]] for u in units],dtype=np.int16)
        child1=np.array([ix1[u["adm1_code"]] for u in units],dtype=np.int16)
        area2=np.bincount(child2,weights=area3,minlength=len(adm2_units)); sum2=np.bincount(child2,weights=sum3,minlength=len(adm2_units)); px2=np.bincount(child2,weights=px3,minlength=len(adm2_units))
        area1=np.bincount(child1,weights=area3,minlength=len(adm1_units)); sum1=np.bincount(child1,weights=sum3,minlength=len(adm1_units)); px1=np.bincount(child1,weights=px3,minlength=len(adm1_units))
        for i,(code,u) in enumerate(adm2_units.items()):
            a=float(area2[i]); all_rows.append({"component":comp,"month":asset["month"],"level":"ADM2","code":code,"name":u["name"],"parent_code":next((v["adm1_code"] for v in units if v["adm2_code"]==code),None),"unit":"mm/month","area_weighted_mean_mm_month":float(sum2[i]/a) if a>0 else None,"admin_area_km2":u["admin_area_km2"],"valid_area_km2":a/1e6,"coverage_pct":min(100.0,100*a/(u["admin_area_km2"]*1e6)) if u["admin_area_km2"]>0 else None,"fractional_pixel_equivalents":float(px2[i])})
        for i,(code,u) in enumerate(adm1_units.items()):
            a=float(area1[i]); all_rows.append({"component":comp,"month":asset["month"],"level":"ADM1","code":code,"name":u["name"],"parent_code":"SYR","unit":"mm/month","area_weighted_mean_mm_month":float(sum1[i]/a) if a>0 else None,"admin_area_km2":u["admin_area_km2"],"valid_area_km2":a/1e6,"coverage_pct":min(100.0,100*a/(u["admin_area_km2"]*1e6)) if u["admin_area_km2"]>0 else None,"fractional_pixel_equivalents":float(px1[i])})
        if (mi+1)%12==0 or mi+1==84: print("AGGREGATED",comp,mi+1,"/84","elapsed_s",round(time.time()-t0,1),flush=True)

fields=list(all_rows[0].keys()); file_meta={}
for level in ("ADM1","ADM2","ADM3"):
    p=OUT/f"wapor_{level.lower()}_monthly_2018_2024.csv"
    with p.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(x for x in all_rows if x["level"]==level)
    file_meta[p.name]={"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
    print("OUTPUT",level,p.stat().st_size,file_meta[p.name]["sha256"],flush=True)

checks=[]
for comp in ("AETI","E","I","T"):
    for month in sorted({x["month"] for x in all_rows if x["component"]==comp}):
        rr=[x for x in all_rows if x["component"]==comp and x["month"]==month and x["level"]=="ADM1"]
        area=sum(x["valid_area_km2"] for x in rr); weighted=sum((x["area_weighted_mean_mm_month"] or 0)*x["valid_area_km2"] for x in rr)
        checks.append({"component":comp,"month":month,"adm1_valid_area_km2":area,"adm1_rollup_mean_mm_month":weighted/area if area else None,"adm1_unit_count":len(rr)})
checkpath=OUT/"wapor_adm1_rollup_validation.csv"
with checkpath.open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(checks[0])); w.writeheader(); w.writerows(checks)
# Hierarchy geometry reconciliation: child polygon areas against parent polygon areas.
hier=[]
for code,u in adm2_units.items():
    child=sum(x["admin_area_km2"] for x in units if x["adm2_code"]==code)
    hier.append({"level":"ADM2","code":code,"parent_area_km2":u["admin_area_km2"],"child_area_km2":child,"difference_km2":child-u["admin_area_km2"]})
for code,u in adm1_units.items():
    child=sum(x["admin_area_km2"] for x in adm2_units.values() if any(z["adm2_code"]==x["code"] and z["adm1_code"]==code for z in units))
    hier.append({"level":"ADM1","code":code,"parent_area_km2":u["admin_area_km2"],"child_area_km2":child,"difference_km2":child-u["admin_area_km2"]})
hierpath=OUT/"admin_hierarchy_area_reconciliation.csv"
with hierpath.open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(hier[0])); w.writeheader(); w.writerows(hier)
meta={"version":"1.0","period":["2018-01","2024-12"],"months_per_component":84,"components":["AETI","E","I","T"],"unit_counts":{"ADM1":len(adm1_units),"ADM2":len(adm2_units),"ADM3":len(units)},"rows":len(all_rows),"grid":profile,"method":"ADM3 native-grid area-weighted zonal statistics using EPSG:6933 equal-area pixel weights. Interior pixels use full equal-area cell area; boundary-touched pixels use exact polygon-cell intersection area in the same equal-area CRS. ADM2/ADM1 values are hierarchical sums of child weighted sums and valid areas, never averages of child means. No centroid-only assignment.","fraction_diagnostics":diag,"hierarchy_area_reconciliation":{"max_abs_difference_km2":max(abs(x["difference_km2"]) for x in hier),"sum_abs_difference_km2":sum(abs(x["difference_km2"]) for x in hier)},"elapsed_seconds":round(time.time()-t0,1),"files":file_meta,"validation_file":checkpath.name,"hierarchy_file":hierpath.name}
(OUT/"WAPOR_ADMIN_ZONAL_STATS_QA_v1.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
print("COMPLETE",json.dumps(meta,ensure_ascii=True),flush=True)
