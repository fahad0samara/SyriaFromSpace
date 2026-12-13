import pathlib,csv,json,collections,statistics,math
root=pathlib.Path(r"C:\Users\fahad\AppData\Local\Temp\sfs_chirps3_pentad_validation\esa_cci_soil_moisture_syria_national_2001_2024\national_database_v0_1")
out=root/"reports"/"wapor_admin_zonal_stats_v1"
meta=json.loads((out/"WAPOR_ADMIN_ZONAL_STATS_QA_v1.json").read_text(encoding="utf-8"))
print("META",meta["rows"],meta["unit_counts"],meta["hierarchy_area_reconciliation"],meta["fraction_diagnostics"])
for lev in ("adm1","adm2","adm3"):
 p=out/f"wapor_{lev}_monthly_2018_2024.csv"
 with p.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
 print("LEVEL",lev,"rows",len(rows),"months",len({x["month"] for x in rows}),"components",sorted({x["component"] for x in rows}),"unique units",len({x["code"] for x in rows}),"missing means",sum(not x["area_weighted_mean_mm_month"] for x in rows),"coverage min/max",min(float(x["coverage_pct"]) for x in rows),max(float(x["coverage_pct"]) for x in rows))
# Compare ADM1 rollups to independently calculated national time series.
v=[]
with (out/"wapor_adm1_rollup_validation.csv").open(encoding="utf-8-sig",newline="") as f: v=list(csv.DictReader(f))
natpath=root/"reports"/"wapor_v3_syria_monthly_national_series_v1.csv"
with natpath.open(encoding="utf-8-sig",newline="") as f: nat=list(csv.DictReader(f))
print("NATIONAL_COLUMNS",list(nat[0].keys()))
print("VALIDATION_ROWS",len(v),"NATIONAL_ROWS",len(nat))
for comp in ("AETI","E","I","T"):
 diffs=[]; adiffs=[]
 for x in v:
  if x["component"]!=comp: continue
  match=next((z for z in nat if z.get("component")==comp and z.get("month")==x["month"]),None)
  if match:
   k=next((k for k in match if "mean" in k.lower()),None)
   if k:
    diffs.append(float(x["adm1_rollup_mean_mm_month"])-float(match[k]))
    area_key=next((k for k in match if "area" in k.lower() and "km2" in k.lower()),None)
    if area_key: adiffs.append(float(x["adm1_valid_area_km2"])-float(match[area_key]))
 print("COMPARE",comp,"n",len(diffs),"mean_abs_diff",sum(abs(z) for z in diffs)/len(diffs) if diffs else None,"max_abs_diff",max(abs(z) for z in diffs) if diffs else None,"area_diff_mean",sum(adiffs)/len(adiffs) if adiffs else None,"area_diff_range",[min(adiffs),max(adiffs)] if adiffs else None)
# sample rows top and bottom AETI Jan 2018
p=out/"wapor_adm1_monthly_2018_2024.csv"
with p.open(encoding="utf-8-sig",newline="") as f: rows=[x for x in csv.DictReader(f) if x["component"]=="AETI" and x["month"]=="2018-01"]
for x in sorted(rows,key=lambda z:float(z["area_weighted_mean_mm_month"]),reverse=True)[:3]: print("ADM1_TOP",x["name"],x["area_weighted_mean_mm_month"])
for x in sorted(rows,key=lambda z:float(z["area_weighted_mean_mm_month"]))[:3]: print("ADM1_BOTTOM",x["name"],x["area_weighted_mean_mm_month"])
