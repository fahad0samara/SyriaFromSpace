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
target_crs="EPSG:6933"
xmin,ymin,xmax,ymax=a0.total_bounds
padx=(xmax-xmin)*.035; pady=(ymax-ymin)*.035
extent=(xmin-padx,xmax+padx,ymin-pady,ymax+pady)
cmap=plt.get_cmap("YlGn"); norm=colors.Normalize(vmin=.05,vmax=.65)
fb="C:/Windows/Fonts/arialbd.ttf"; fr="C:/Windows/Fonts/arial.ttf"
def font(n,b=False): return ImageFont.truetype(fb if b else fr,n,layout_engine=ImageFont.Layout.RAQM)
label_points=[]
for _,g in a1.iterrows():
    pt=g.geometry.representative_point()
    name=lookup[seasons[-1]][g["adm1_pcode"]]["adm1_name_ar"]
    label_points.append((pt.x,pt.y,name))
frames=[]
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
    dst_transform,dw,dh=calculate_default_transform(src_crs,target_crs,clipped.shape[2],clipped.shape[1],*bounds,resolution=500)
    dest=np.full((dh,dw),-9999,dtype=np.float32)
    reproject(source=clipped[0].astype(np.float32),destination=dest,src_transform=ctrans,src_crs=src_crs,src_nodata=-9999,dst_transform=dst_transform,dst_crs=target_crs,dst_nodata=-9999,resampling=Resampling.bilinear)
    dest[(dest<-.2)|(dest>1.0)]=-9999
    fig=plt.figure(figsize=(10,12.5),dpi=120,facecolor="#f5faf6")
    gs=fig.add_gridspec(2,1,height_ratios=[1.7,1],hspace=.19,left=.09,right=.93,top=.91,bottom=.07)
    ax=fig.add_subplot(gs[0]); ax.set_facecolor("#eaf3ed")
    arr=np.ma.masked_equal(dest,-9999)
    xl=dst_transform.c; yt=dst_transform.f
    xr=xl+dw*dst_transform.a; yb=yt+dh*dst_transform.e
    ax.imshow(arr,extent=(xl,xr,yb,yt),origin="upper",cmap=cmap,norm=norm,interpolation="nearest")
    a1.boundary.plot(ax=ax,color="#ffffff",linewidth=.8,zorder=4)
    a0.boundary.plot(ax=ax,color="#173e35",linewidth=2.0,zorder=5)
    ax.set_xlim(extent[0],extent[1]); ax.set_ylim(extent[2],extent[3]); ax.set_aspect("equal"); ax.axis("off")
    sm=plt.cm.ScalarMappable(norm=norm,cmap=cmap)
    cb=fig.colorbar(sm,ax=ax,orientation="horizontal",fraction=.045,pad=.025,shrink=.65)
    cb.set_label("NDVI | fixed colour scale across all seasons",fontsize=9)
    ax2=fig.add_subplot(gs[1]); xs=np.arange(24)
    ax2.fill_between(xs,series,[min(series)-.012]*24,color="#a8d5b5",alpha=.30)
    ax2.plot(xs,series,color="#176b49",linewidth=2.3,marker="o",markersize=3.7)
    ax2.scatter([idx],[series[idx]],s=105,color="#e58b32",edgecolor="white",linewidth=1.3,zorder=6)
    imax=int(np.argmax(series)); imin=int(np.argmin(series))
    ax2.scatter([imax,imin],[series[imax],series[imin]],s=55,color=["#087443","#b54c35"],edgecolor="white",linewidth=1,zorder=5)
    ax2.set_xticks(xs); ax2.set_xticklabels([s[:4]+"/"+s[-4:] for s in seasons],rotation=55,ha="right",fontsize=6.3)
    ax2.set_ylabel("National mean NDVI",fontsize=8)
    ax2.set_title("Winter-season vegetation index | 24 seasons",fontsize=11,fontweight="bold",color="#163c32",pad=8)
    ax2.grid(axis="y",alpha=.2); ax2.spines[["top","right"]].set_visible(False)
    fig.canvas.draw()
    frame=Image.frombytes("RGB",fig.canvas.get_width_height(),fig.canvas.tostring_rgb())
    # Capture map-label coordinates before closing the figure.
    mapped=[]
    for lx,ly,label in label_points:
        px,py=ax.transData.transform((lx,ly)); mapped.append((int(px),int(frame.height-py),label))
    plt.close(fig)
    dr=ImageDraw.Draw(frame)
    dr.rounded_rectangle((24,14,frame.width-24,102),radius=17,fill="#123b32")
    dr.text((frame.width-48,27),"سوريا عبر الزمن | مراقبة الغطاء النباتي",font=font(27,True),fill="white",anchor="ra",direction="rtl",language="ar")
    dr.text((frame.width-50,66),f"الموسم الشتوي {season.replace('-', '–')}  |  {idx+1:02d}/24",font=font(17),fill="#dceee4",anchor="ra",direction="rtl",language="ar")
    for px,py,label in mapped:
        f=font(12,True); bb=dr.textbbox((px,py),label,font=f,anchor="mm",direction="rtl",language="ar")
        dr.rounded_rectangle((bb[0]-3,bb[1]-2,bb[2]+3,bb[3]+2),radius=4,fill=(255,255,255,225))
        dr.text((px,py),label,font=f,fill="#12382e",anchor="mm",direction="rtl",language="ar")
    dr.rounded_rectangle((25,frame.height-45,frame.width-25,frame.height-12),radius=9,fill="#e5efe8")
    dr.text((frame.width-40,frame.height-39),f"متوسط NDVI الوطني: {series[idx]:.3f}  |  MODIS Terra MOD13Q1.061  |  COD-AB v02",font=font(12),fill="#294d41",anchor="ra",direction="rtl",language="ar")
    frames.append(frame.convert("P",palette=Image.Palette.ADAPTIVE,colors=256))
    print("FRAME",idx+1,season,"NDVI",round(series[idx],4),flush=True)
gifpath=OUT/"06_syria_arabic_through_time_2001_2025.gif"
frames[0].save(gifpath,save_all=True,append_images=frames[1:],duration=850,loop=0,optimize=True,disposal=2)
for i,name in [(0,"06a_winter_2001_2002.png"),(imax,"06b_highest_ndvi_2018_2019.png"),(imin,"06c_lowest_ndvi_2007_2008.png"),(23,"06d_winter_2024_2025.png")]:
    frames[i].convert("RGB").save(OUT/name,optimize=True)
print("GIF_CREATED",gifpath,"FRAMES",len(frames),"SIZE",frames[0].size,"MAX",seasons[imax],series[imax],"MIN",seasons[imin],series[imin],flush=True)
