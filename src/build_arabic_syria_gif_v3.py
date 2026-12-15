from pathlib import Path
import csv
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.merge import merge
from rasterio.mask import mask
from rasterio.warp import calculate_default_transform, reproject, Resampling
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.ticker import MultipleLocator, FormatStrFormatter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs"/"social_linkedin"; OUT.mkdir(parents=True,exist_ok=True)
RAST=ROOT/"data"/"processed"/"modis_codab_winter"
REP=ROOT/"outputs"/"reports"
BOUND=ROOT/"data"/"external"/"hdx_cod_ab_syr"
a0=gpd.read_file(BOUND/"syr_admin0.geojson").to_crs("EPSG:6933")
a1=gpd.read_file(BOUND/"syr_admin1.geojson").to_crs("EPSG:6933")
with (REP/"governorate_winter_metrics.csv").open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
for r in rows:
    for k in ("ndvi_mean","modis_valid_pixel_count"): r[k]=float(r[k])
seasons=sorted({r["season"] for r in rows})
if len(seasons)!=24: raise RuntimeError(f"Expected 24 seasons, got {len(seasons)}")
series=[]
for ss in seasons:
    g=[r for r in rows if r["season"]==ss]
    if len(g)!=14: raise RuntimeError(f"{ss}: expected 14 governorates, got {len(g)}")
    n=sum(x["modis_valid_pixel_count"] for x in g)
    series.append(sum(x["ndvi_mean"]*x["modis_valid_pixel_count"] for x in g)/n)
lookup={ss:{r["adm1_pcode"]:r for r in rows if r["season"]==ss} for ss in seasons}
src_geoms=gpd.GeoSeries(a0.geometry,crs="EPSG:6933").to_crs("ESRI:54008")
geom=[g.__geo_interface__ for g in src_geoms]
xmin,ymin,xmax,ymax=a0.total_bounds
padx=(xmax-xmin)*.025; pady=(ymax-ymin)*.025
extent=(xmin-padx,xmax+padx,ymin-pady,ymax+pady)
from matplotlib.colors import LinearSegmentedColormap
cmap=LinearSegmentedColormap.from_list("ndvi_research",["#7f3b08","#c9943b","#f2e8a2","#91c77b","#238443","#004529"],N=256)
norm=colors.Normalize(vmin=.05,vmax=.65)
fb="C:/Windows/Fonts/arialbd.ttf"; fr="C:/Windows/Fonts/arial.ttf"
def font(n,b=False): return ImageFont.truetype(fb if b else fr,n,layout_engine=ImageFont.Layout.RAQM)
labels=[]
for _,g in a1.iterrows():
    pt=g.geometry.representative_point()
    labels.append((pt.x,pt.y,lookup[seasons[-1]][g["adm1_pcode"]]["adm1_name_ar"]))
frames=[]
lo=max(0.0, np.floor((min(series)-.015)*100)/100)
hi=np.ceil((max(series)+.02)*100)/100
for idx,season in enumerate(seasons):
    files=[RAST/f"NDVI_{season}_h20v5.tif",RAST/f"NDVI_{season}_h21v5.tif"]
    if not all(p.exists() for p in files): raise FileNotFoundError(files)
    with rasterio.open(files[0]) as d0, rasterio.open(files[1]) as d1:
        mosaic,trans=merge([d0,d1],nodata=-9999)
        src_crs=d0.crs; prof=d0.profile.copy()
    with rasterio.io.MemoryFile() as mem:
        prof.update(driver="GTiff",height=mosaic.shape[1],width=mosaic.shape[2],transform=trans,nodata=-9999,count=1)
        with mem.open(**prof) as ds:
            ds.write(mosaic[0],1)
            clipped,ctrans=mask(ds,geom,crop=True,nodata=-9999,filled=True)
    bounds=rasterio.transform.array_bounds(clipped.shape[1],clipped.shape[2],ctrans)
    dst_transform,dw,dh=calculate_default_transform(src_crs,"EPSG:6933",clipped.shape[2],clipped.shape[1],*bounds,resolution=400)
    dest=np.full((dh,dw),-9999,dtype=np.float32)
    reproject(source=clipped[0].astype(np.float32),destination=dest,src_transform=ctrans,src_crs=src_crs,src_nodata=-9999,dst_transform=dst_transform,dst_crs="EPSG:6933",dst_nodata=-9999,resampling=Resampling.bilinear)
    dest[(dest<-.2)|(dest>1.0)]=-9999
    fig=plt.figure(figsize=(12,14),dpi=150,facecolor="#f7faf7")
    gs=fig.add_gridspec(2,1,height_ratios=[1.48,1.05],hspace=.12,left=.105,right=.94,top=.985,bottom=.075)
    ax=fig.add_subplot(gs[0]); ax.set_facecolor("#eaf2ed")
    arr=np.ma.masked_equal(dest,-9999)
    xl=dst_transform.c; yt=dst_transform.f
    xr=xl+dw*dst_transform.a; yb=yt+dh*dst_transform.e
    ax.imshow(arr,extent=(xl,xr,yb,yt),origin="upper",cmap=cmap,norm=norm,interpolation="nearest")
    a1.boundary.plot(ax=ax,color="#ffffff",linewidth=1.05,zorder=4)
    a0.boundary.plot(ax=ax,color="#173e35",linewidth=2.3,zorder=5)
    ax.set_xlim(extent[0],extent[1]); ax.set_ylim(extent[2],extent[3]); ax.set_aspect("equal"); ax.axis("off")
    sm=plt.cm.ScalarMappable(norm=norm,cmap=cmap)
    cb=fig.colorbar(sm,ax=ax,orientation="horizontal",fraction=.035,pad=.018,shrink=.57)
    cb.set_label("")
    cb.set_ticks([.05,.15,.25,.35,.45,.55,.65])
    cb.ax.tick_params(labelsize=9, colors="#263d32", length=3)
    cb.outline.set_edgecolor("#53685a")
    # High-resolution time-series panel with a deliberately zoomed, explicitly labelled y-axis.
    ax2=fig.add_subplot(gs[1]); xs=np.arange(24)
    ax2.set_facecolor("#fbfdfb")
    # Reveal only observations up to the current map frame; never show future years.
    shown_x=xs[:idx+1]
    shown_y=np.asarray(series[:idx+1],dtype=float)
    if idx >= 1:
        ax2.fill_between(shown_x,shown_y,lo,color="#4f9b73",alpha=.16,zorder=1)
        ax2.plot(shown_x,shown_y,color="#075b3b",linewidth=3.8,
                 solid_capstyle="round",solid_joinstyle="round",zorder=3)
    ax2.scatter(shown_x,shown_y,s=27,color="#075b3b",edgecolor="#ffffff",linewidth=.8,zorder=4)
    ax2.scatter([idx],[series[idx]],s=150,color="#f28e2b",edgecolor="#ffffff",linewidth=2.2,zorder=7)
    ax2.set_xlim(-.5,23.5); ax2.set_ylim(lo,hi)
    ax2.set_xticks(np.arange(0,24,2))
    ax2.set_xticklabels([seasons[i].replace("-","/") for i in range(0,24,2)],rotation=0,ha="center",fontsize=10)
    ax2.set_ylabel("")
    ax2.set_xlabel("")
    ax2.yaxis.set_major_locator(MultipleLocator(.02))
    ax2.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    ax2.tick_params(axis="y",labelsize=10); ax2.tick_params(axis="x",pad=8)
    ax2.grid(axis="y",color="#aab9ae",alpha=.42,linewidth=.8)
    ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color("#8a9a90"); ax2.spines["bottom"].set_color("#8a9a90")
    fig.canvas.draw()
    rgba=np.asarray(fig.canvas.buffer_rgba())
    frame=Image.fromarray(rgba[:,:,:3].copy(),"RGB")
    mapped=[]
    for lx,ly,label in labels:
        px,py=ax.transData.transform((lx,ly))
        mapped.append((int(px),int(frame.height-py),label))
    plt.close(fig)
    dr=ImageDraw.Draw(frame)
    # Carefully shaped Arabic labels are overlaid only in reserved margins; no promotional banner.
    dr.text((frame.width//2, 1170), "مؤشر الغطاء النباتي NDVI | مقياس لوني موحّد لجميع المواسم",
            font=font(20), fill="#263d32", anchor="mm", direction="rtl", language="ar")
    dr.text((frame.width//2, 1230), "متوسط NDVI الوطني حسب الموسم الشتوي",
            font=font(22,True), fill="#163c32", anchor="mm", direction="rtl", language="ar")
    ylab=Image.new("RGBA",(400,46),(0,0,0,0))
    ImageDraw.Draw(ylab).text((200,23),"متوسط NDVI الوطني",font=font(19,True),fill="#263d32",
                              anchor="mm",direction="rtl",language="ar")
    ylab=ylab.rotate(90,expand=True,resample=Image.Resampling.BICUBIC)
    frame.paste(ylab,(18,1510),ylab)
    dr=ImageDraw.Draw(frame)
    dr.text((frame.width//2, 2025), "الموسم الشتوي",
            font=font(20,True), fill="#263d32", anchor="mm", direction="rtl", language="ar")
    dr.text((frame.width//2, 2070),
            f"القيمة الحالية: {series[idx]:.3f}   |   الموسم: {season.replace(chr(45), chr(47))}",
            font=font(17,True), fill="#244c38", anchor="mm", direction="rtl", language="ar")
    # No promotional title or banner: only a small season stamp inside the map margin.
    dr.rounded_rectangle((frame.width-310,24,frame.width-28,76),radius=10,fill="#ffffff",outline="#527765",width=2)
    dr.text((frame.width-45,50),f"الموسم الشتوي  \u202a{season}\u202c",font=font(19,True),fill="#173e35",anchor="ra",direction="rtl",language="ar")
    for px,py,label in mapped:
        f=font(15,True)
        bb=dr.textbbox((px,py),label,font=f,anchor="mm",direction="rtl",language="ar")
        dr.rounded_rectangle((bb[0]-4,bb[1]-3,bb[2]+4,bb[3]+3),radius=5,fill=(255,255,255,238),outline=(52,92,70,190),width=1)
        dr.text((px,py),label,font=f,fill="#12382e",anchor="mm",direction="rtl",language="ar")
    frames.append(frame.convert("RGB"))
    print("FRAME",idx+1,season,"NDVI",round(series[idx],4),flush=True)
gifpath=OUT/"08_syria_ndvi_map_chart_synchronized.gif"
frames[0].save(gifpath,save_all=True,append_images=frames[1:],duration=950,loop=0,optimize=True,disposal=2)
for i,name in [(0,"08a_2001_2002.png"),(int(np.argmax(series)),"08b_peak_2018_2019.png"),(int(np.argmin(series)),"08c_low_2007_2008.png"),(23,"08d_2024_2025.png")]:
    frames[i].save(OUT/name,optimize=True,dpi=(300,300))
print("FINAL_GIF",gifpath,"FRAMES",len(frames),"SIZE",frames[0].size,"NDVI_RANGE",lo,hi,"PEAK",seasons[int(np.argmax(series))],max(series),"LOW",seasons[int(np.argmin(series))],min(series),flush=True)
