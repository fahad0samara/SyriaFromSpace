import os, glob, json
import numpy as np
import rasterio
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.transform import array_bounds

root=os.path.join('outputs','sentinel2_validation_2024_25','full_polygon_top3')
clusters=[('Al-Hasakeh_C017','Al-Hasakeh'),('Aleppo_C002','Aleppo'),('Hama_C003','Hama')]
rows=[]
fig,axs=plt.subplots(1,3,figsize=(18,7), constrained_layout=True)
for ax,(cid,gov) in zip(axs,clusters):
    paths=sorted(glob.glob(os.path.join(root,cid,f'{cid}_seasonal_median_NDVI_delta_*.tif')))
    vals=[]
    for path in paths:
        with rasterio.open(path) as src:
            a=src.read(1,masked=True).compressed().astype('float32')
            a=a[np.isfinite(a)]
            if a.size: vals.append(a)
    if not vals:
        ax.set_title(gov+' (no data)'); continue
    allv=np.concatenate(vals)
    row={'cluster_id':cid,'governorate':gov,'tiles':len(paths),'valid_pixels':int(allv.size),'median':float(np.median(allv)),'q25':float(np.percentile(allv,25)),'q75':float(np.percentile(allv,75)),'below_m005_pct':float(np.mean(allv < -0.05)*100),'below_m002_pct':float(np.mean(allv < -0.02)*100),'above_p002_pct':float(np.mean(allv > 0.02)*100)}
    rows.append(row)
    # Reproject each tile to geographic coordinates for a common map panel.
    for path in paths:
        with rasterio.open(path) as src:
            if src.crs is None: continue
            dst_crs='EPSG:4326'
            transform,w,h=calculate_default_transform(src.crs,dst_crs,src.width,src.height,*src.bounds,resolution=0.00035)
            if w*h>18000000:
                scale=(18000000/(w*h))**0.5
                w=max(1,int(w*scale)); h=max(1,int(h*scale))
                transform,w,h=calculate_default_transform(src.crs,dst_crs,src.width,src.height,*src.bounds,width=w,height=h)
            dst=np.full((h,w),np.nan,dtype='float32')
            reproject(source=rasterio.band(src,1),destination=dst,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=transform,dst_crs=dst_crs,dst_nodata=np.nan,resampling=Resampling.nearest)
            left,bottom,right,top=array_bounds(h,w,transform)
            ax.imshow(dst,extent=(left,right,bottom,top),origin='upper',vmin=-0.5,vmax=0.5,cmap='RdYlGn',interpolation='nearest')
    ax.set_title(f'{gov}\nmedian {row["median"]:+.3f} | {row["below_m002_pct"]:.1f}% below −0.02',fontsize=11)
    ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.grid(alpha=.2)
fig.suptitle('Sentinel-2 NDVI change | 2024–25 minus 2023–24\nPer-pixel median of paired seasonal phases; 30 m analysis grid',fontsize=14)
fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(-0.5,0.5),cmap='RdYlGn'),ax=axs,shrink=.75,label='NDVI difference')
figpath=os.path.join('outputs','figures','syria_top3_sentinel2_NDVI_delta_comparison.png')
os.makedirs(os.path.dirname(figpath),exist_ok=True); fig.savefig(figpath,dpi=180,bbox_inches='tight'); plt.close(fig)
import csv
csvpath=os.path.join(root,'syria_top3_full_polygon_pixelwise_summary.csv')
with open(csvpath,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('PIXELWISE SUMMARY')
for r in rows: print(json.dumps(r,ensure_ascii=False))
print('MAP',os.path.abspath(figpath))
print('CSV',os.path.abspath(csvpath))
