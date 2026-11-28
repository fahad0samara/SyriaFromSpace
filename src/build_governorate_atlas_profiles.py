"""Build 14 governorate profile sheets for the Syria Climate Atlas."""
from pathlib import Path
import json, hashlib
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Image, PageBreak, Paragraph, Spacer, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs"/"atlas"/"governorate_profiles"
OUT.mkdir(parents=True,exist_ok=True)
REPORTS=ROOT/"outputs"/"reports"
geo=gpd.read_file(ROOT/"data"/"external"/"hdx_cod_ab_syr"/"syr_admin1.geojson")
winter=pd.read_csv(REPORTS/"governorate_winter_metrics.csv")
lst=pd.read_csv(REPORTS/"modis_lst_governorate_winter_summary.csv")
trends=pd.read_csv(REPORTS/"modis_lst_governorate_trends.csv")
anoms=pd.read_csv(REPORTS/"governorate_winter_anomalies.csv")
names=sorted(winter.adm1_name.unique())
assert len(names)==14, f"Expected 14 governorates, got {len(names)}"
assert set(names)==set(geo.adm1_name.unique()), "Boundary/metrics governorate mismatch"
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name="ProfileTitle",parent=styles["Title"],fontName="Helvetica-Bold",fontSize=18,leading=21,textColor=colors.HexColor("#173F35"),spaceAfter=4))
styles.add(ParagraphStyle(name="ProfileSub",parent=styles["Normal"],fontSize=8.5,leading=11,textColor=colors.HexColor("#56665F")))
pdf=ROOT/"outputs"/"atlas"/"Syria_Climate_Atlas_Governorate_Profiles.pdf"
story=[]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"axes.titlesize":10,"axes.labelsize":8})
for idx,name in enumerate(names,1):
    w=winter[winter.adm1_name==name].copy()
    l=lst[lst.adm1_name==name].copy()
    t=trends[trends.adm1_name==name].copy()
    a=anoms[anoms.adm1_name==name].copy()
    w["year"]=w.season.str[:4].astype(int)
    l["year"]=l.winter_season.str[:4].astype(int)
    w=w.sort_values("year"); l=l.sort_values("year")
    latest_w=w[w.season=="2024-2025"]
    latest_l=l[l.winter_season=="2024-25"]
    latest_a=a[a.winter_season=="2024-2025"]
    feature=geo[geo.adm1_name==name]
    fig=plt.figure(figsize=(11.7,8.0),constrained_layout=True)
    gs=GridSpec(2,2,figure=fig,height_ratios=[0.88,1.12],width_ratios=[0.9,1.5])
    axmap=fig.add_subplot(gs[0,0])
    geo.plot(ax=axmap,color="#E5ECE8",edgecolor="#FFFFFF",linewidth=.55)
    feature.plot(ax=axmap,color="#4D9A7B",edgecolor="#153D33",linewidth=1.1)
    axmap.set_title("Governorate locator | COD-AB v02")
    axmap.set_axis_off()
    axmap.set_aspect("equal")
    axtext=fig.add_subplot(gs[0,1]); axtext.axis("off")
    def val(df,col,fmt=".3f"):
        if df.empty or col not in df: return "n/a"
        x=df.iloc[0][col]
        return "n/a" if pd.isna(x) else format(float(x),fmt)
    dtrend=t[t.metric=="day_lst_strict_mean_c"]
    ntrend=t[t.metric=="night_lst_strict_mean_c"]
    qa_d=val(latest_l,"day_strict_qa_pct_of_valid",".1f")
    qa_n=val(latest_l,"night_strict_qa_pct_of_valid",".1f")
    status="INCOMPLETE" if not latest_l.empty and latest_l.iloc[0].season_data_status=="INCOMPLETE" else "COMPLETE"
    rows=[
        ("Latest winter","2024–25"),
        ("Winter NDVI",val(latest_w,"ndvi_mean")),
        ("Winter precipitation (mm)",val(latest_w,"chirps_area_weighted_mean_mm",".1f")),
        ("Day LST strict mean (°C)",val(latest_l,"day_lst_strict_mean_c",".2f")),
        ("Night LST strict mean (°C)",val(latest_l,"night_lst_strict_mean_c",".2f")),
        ("Strict QA acceptance day / night",f"{qa_d}% / {qa_n}%"),
        ("LST season status",status),
        ("Day LST Theil–Sen (°C/decade)",val(dtrend,"theil_sen_slope_per_decade",".3f")),
        ("Night LST Theil–Sen (°C/decade)",val(ntrend,"theil_sen_slope_per_decade",".3f")),
        ("Latest NDVI anomaly",val(latest_a,"ndvi_anomaly_mean")),
        ("Latest precipitation anomaly (mm)",val(latest_a,"precipitation_anomaly_mm_mean",".1f")),
    ]
    axtext.text(0,1.0,name,fontsize=17,fontweight="bold",color="#173F35",va="top")
    y=.84
    for k,v in rows:
        color="#9A3E32" if (k=="LST season status" and v=="INCOMPLETE") or (k.startswith("Strict QA") and name=="Damascus") else "#26352F"
        axtext.text(.01,y,k,fontsize=8.3,color="#586760",va="top")
        axtext.text(.99,y,v,fontsize=8.8,color=color,ha="right",va="top",fontweight="bold")
        y-=.075
    axtext.text(.01,.015,"Descriptive observations • no causal inference",fontsize=7,color="#69776F")
    axnd=fig.add_subplot(gs[1,0])
    axnd.plot(w.year,w.ndvi_mean,marker="o",markersize=3,linewidth=1.25,color="#32805E")
    axnd.set_title("Winter vegetation index (NDVI)")
    axnd.set_ylabel("Mean NDVI")
    axnd.set_xlabel("Winter start year")
    axnd.grid(alpha=.25)
    axnd.set_xlim(2000,2025)
    axp=axnd.twinx()
    axp.plot(w.year,w.chirps_area_weighted_mean_mm,marker="s",markersize=2.5,linewidth=1,color="#3979A8",alpha=.75)
    axp.set_ylabel("Precipitation (mm)",color="#3979A8")
    axlst=fig.add_subplot(gs[1,1])
    complete=l[l.season_data_status=="COMPLETE"]
    axlst.plot(complete.year,complete.day_lst_strict_mean_c,marker="o",markersize=3,linewidth=1.2,label="Day Strict QA (complete)",color="#C46C35")
    axlst.plot(complete.year,complete.night_lst_strict_mean_c,marker="o",markersize=3,linewidth=1.2,label="Night Strict QA (complete)",color="#456E9A")
    incomplete=l[l.season_data_status=="INCOMPLETE"]
    if not incomplete.empty:
        axlst.scatter(incomplete.year,incomplete.day_lst_strict_mean_c,marker="x",s=55,color="#B52B27",zorder=5,label="Incomplete season (not joined)")
    axlst.set_title("MODIS land-surface temperature (Strict QA)")
    axlst.set_ylabel("LST (°C)")
    axlst.set_xlabel("Winter start year")
    axlst.grid(alpha=.25); axlst.legend(loc="best",fontsize=7,frameon=False)
    axlst.set_xlim(2000,2025)
    fig.suptitle(f"SYRIA CLIMATE ATLAS  |  GOVERNORATE PROFILE {idx:02d}/14",fontsize=9,fontweight="bold",color="#64736C")
    slug=name.lower().replace(' ','_').replace(chr(39),'')
    png=OUT/f"{idx:02d}_{slug}.png"
    fig.savefig(png,dpi=190,bbox_inches="tight",facecolor="white")
    plt.close(fig)
    story.append(Paragraph(f"{idx:02d}  {name}",styles["ProfileTitle"]))
    story.append(Paragraph("Governorate profile • winter vegetation and precipitation • MODIS land-surface temperature",styles["ProfileSub"]))
    story.append(Spacer(1,3*mm))
    story.append(Image(str(png),width=248*mm,height=145*mm))
    if idx<len(names): story.append(PageBreak())

def footer(canvas,doc):
    canvas.saveState()
    w,h=landscape(A4)
    canvas.setStrokeColor(colors.HexColor("#D6E0DA"))
    canvas.line(15*mm,11*mm,w-15*mm,11*mm)
    canvas.setFont("Helvetica",7); canvas.setFillColor(colors.HexColor("#65746D"))
    canvas.drawString(15*mm,6*mm,"SYRIA FROM SPACE | GOVERNORATE PROFILES | COD-AB v02 ANALYTICAL BOUNDARIES")
    canvas.drawRightString(w-15*mm,6*mm,str(doc.page))
    canvas.restoreState()
doc=SimpleDocTemplate(str(pdf),pagesize=landscape(A4),rightMargin=15*mm,leftMargin=15*mm,topMargin=12*mm,bottomMargin=16*mm,title="Syria Climate Atlas — Governorate Profiles",author="Syria From Space")
doc.build(story,onFirstPage=footer,onLaterPages=footer)
manifest={"profiles":len(names),"governorates":names,"pdf":str(pdf),"bytes":pdf.stat().st_size,
          "sha256":hashlib.sha256(pdf.read_bytes()).hexdigest(),"seasonal_rows":len(winter),"lst_rows":len(lst),
          "incomplete_lst_rows":int((lst.season_data_status=="INCOMPLETE").sum()),
          "boundary_source":"HDX/OCHA Syria COD-AB v02 ADM1; analytical reference only"}
(OUT/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
print(json.dumps(manifest,ensure_ascii=False,indent=2))
