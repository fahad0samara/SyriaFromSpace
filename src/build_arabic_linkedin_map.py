from pathlib import Path
import csv
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm, colors
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs"/"social_linkedin"; OUT.mkdir(parents=True,exist_ok=True)
B=ROOT/"data"/"external"/"hdx_cod_ab_syr"
a0=gpd.read_file(B/"syr_admin0.geojson").to_crs("EPSG:6933")
a1=gpd.read_file(B/"syr_admin1.geojson").to_crs("EPSG:6933")
with (ROOT/"outputs"/"reports"/"governorate_winter_metrics.csv").open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
for r in rows:
    for k in ("ndvi_mean","modis_valid_pixel_count"): r[k]=float(r[k])
latest=[r for r in rows if r["season"]=="2024-2025"]
if len(latest)!=14: raise RuntimeError("Expected 14 governorates")
lk={r["adm1_pcode"]:r for r in latest}
a1["ndvi"]=a1.adm1_pcode.map(lambda x:lk[x]["ndvi_mean"])
a1["ar"]=a1.adm1_pcode.map(lambda x:lk[x]["adm1_name_ar"])
seasons=sorted(set(r["season"] for r in rows)); series=[]
for ss in seasons:
    g=[r for r in rows if r["season"]==ss]; n=sum(x["modis_valid_pixel_count"] for x in g)
    series.append((ss,sum(x["ndvi_mean"]*x["modis_valid_pixel_count"] for x in g)/n))
fig=plt.figure(figsize=(12,15),dpi=180,facecolor="#f6faf7")
gs=fig.add_gridspec(2,1,height_ratios=[1.55,1],hspace=.18,left=.07,right=.93,top=.91,bottom=.07)
ax=fig.add_subplot(gs[0]); ax.set_facecolor("#edf5f0")
cmap=colors.LinearSegmentedColormap.from_list("green",["#f1f5dc","#b6d98a","#4d9b61","#075b3d"])
a1.plot(column="ndvi",ax=ax,cmap=cmap,vmin=.05,vmax=.65,edgecolor="white",linewidth=1.05)
a0.boundary.plot(ax=ax,color="#173e35",linewidth=2.1,zorder=4)
label_pos=[]
for _,g in a1.iterrows():
    pt=g.geometry.representative_point(); label_pos.append((ax.transData,pt.x,pt.y,g["ar"]))
x0,y0,x1,y1=a0.total_bounds; px=(x1-x0)*.045; py=(y1-y0)*.04
ax.set_xlim(x0-px,x1+px); ax.set_ylim(y0-py,y1+py); ax.set_aspect("equal"); ax.axis("off")
sm=cm.ScalarMappable(norm=colors.Normalize(.05,.65),cmap=cmap)
cb=fig.colorbar(sm,ax=ax,orientation="horizontal",fraction=.045,pad=.025,shrink=.62)
cb.set_label("Mean NDVI | Winter 2024–2025",fontsize=10)
ax2=fig.add_subplot(gs[1]); xs=list(range(24)); ys=[v for _,v in series]
ax2.fill_between(xs,ys,[min(ys)-.01]*24,color="#a8d5b5",alpha=.32)
ax2.plot(xs,ys,color="#176b49",linewidth=2.7,marker="o",markersize=5)
imax=max(range(24),key=lambda i:ys[i]); imin=min(range(24),key=lambda i:ys[i])
for i,tag,col,offset in [(imax,"Highest","#087443",16),(imin,"Lowest","#b54c35",-28)]:
    ax2.scatter([i],[ys[i]],s=100,color=col,zorder=5,edgecolor="white",linewidth=1.2)
    ax2.annotate(f"{tag}: {series[i][0]} ({ys[i]:.3f})",(i,ys[i]),xytext=(0,offset),textcoords="offset points",ha="center",fontsize=9,fontweight="bold",color=col)
ax2.set_xticks(xs); ax2.set_xticklabels([s.replace("-","/") for s,_ in series],rotation=55,ha="right",fontsize=7.5)
ax2.set_ylabel("Pixel-count weighted mean NDVI",fontsize=10)
ax2.set_title("National winter vegetation trajectory",fontsize=15,fontweight="bold",pad=15,color="#163c32")
ax2.grid(axis="y",alpha=.22); ax2.spines[["top","right"]].set_visible(False)
path=OUT/"05_syria_arabic_governorates_and_seasonal_chart.png"
fig.savefig(path,dpi=180,facecolor=fig.get_facecolor()); plt.close(fig)
im=Image.open(path).convert("RGB"); d=ImageDraw.Draw(im)
fb="C:/Windows/Fonts/arialbd.ttf"; fr="C:/Windows/Fonts/arial.ttf"
def font(n,b=False): return ImageFont.truetype(fb if b else fr,n,layout_engine=ImageFont.Layout.RAQM)
# Accurate Arabic labels rendered with Pillow's RTL shaping, not Matplotlib's unshaped Arabic.
for trans,x,y,label in label_pos:
    xx,yy=trans.transform((x,y)); xx=int(xx); yy=int(im.height-yy)
    f=font(19,True); box=d.textbbox((xx,yy),label,font=f,anchor="mm",direction="rtl",language="ar")
    d.rounded_rectangle((box[0]-5,box[1]-3,box[2]+5,box[3]+3),radius=6,fill=(255,255,255,225))
    d.text((xx,yy),label,font=f,fill="#12382e",anchor="mm",direction="rtl",language="ar")
d.rounded_rectangle((48,22,im.width-48,142),radius=25,fill="#123b32")
d.text((im.width-78,43),"سوريا عبر الزمن | مراقبة الغطاء النباتي",font=font(39,True),fill="white",anchor="ra",direction="rtl",language="ar")
d.text((im.width-80,96),"24 موسمًا شتويًا • 2001–2002 إلى 2024–2025",font=font(22),fill="#dceee4",anchor="ra",direction="rtl",language="ar")
d.rounded_rectangle((42,im.height-54,im.width-42,im.height-14),radius=12,fill="#e6efe9")
d.text((im.width-60,im.height-46),"المصادر: MODIS Terra MOD13Q1.061 | الحدود الإدارية: COD-AB v02 | المؤشرات وصفية",
       font=font(13),fill="#294d41",anchor="ra",direction="rtl",language="ar")
im.save(path,optimize=True)
print("CREATED",path,"SIZE",im.size,"GOVS",len(latest),"SEASONS",len(series),"MIN",series[imin],"MAX",series[imax])
