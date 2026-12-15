from pathlib import Path
import json,hashlib,sys,numpy as np,pandas as pd,rasterio
from rasterio.merge import merge
from rasterio.mask import mask
from rasterio.warp import transform_geom
from types import SimpleNamespace
from datetime import datetime,timezone
root=Path.cwd(); mod=root/'data/processed/modis_codab_winter'; out=root/'outputs/work/chirps_v3_rnl_rebuild_20261215'
sys.path.insert(0,str(root/'src')); import analyze_chirps_v3_rnl_event_spatial_ndvi as spatial
seasons=[f'{y}-{y+1}' for y in range(2001,2025)]
old=pd.read_csv(root/'outputs/reports/chirps_v3_rnl_daily_events/spatial_modis_cell_coverage.csv').set_index('season')
grid=pd.read_csv(root/'data/external/chirps_v3_daily_rnl_syria/grid_cells.csv').sort_values('cell_id').reset_index(drop=True)
geom=json.loads((root/'data/external/syria_boundary.geojson').read_text(encoding='utf-8'))['features'][0]['geometry']
rows=[]; first_ref=None; first_cg=None; geom_proj=None; tile_checks=[]; validcount_checks=[]
for i,season in enumerate(seasons):
 paths=[mod/f'NDVI_{season}_h20v5.tif',mod/f'NDVI_{season}_h21v5.tif']
 cpaths=[mod/f'VALID_COUNT_{season}_h20v5.tif',mod/f'VALID_COUNT_{season}_h21v5.tif']
 with rasterio.open(paths[0]) as a,rasterio.open(paths[1]) as b:
  assert a.crs==b.crs and a.height==b.height and a.transform.e==b.transform.e and a.transform.f==b.transform.f and abs(a.bounds.right-b.bounds.left)<.01
  mosaic,tr=merge(paths,nodata=-9999); prof=a.profile.copy(); prof.update(driver='GTiff',height=mosaic.shape[1],width=mosaic.shape[2],transform=tr,count=1,nodata=-9999)
  if i==0: geom_proj=transform_geom('EPSG:4326',a.crs,geom,precision=2)
  with rasterio.io.MemoryFile() as mem:
   with mem.open(**prof) as ds: ds.write(mosaic[0],1); clipped,ct=mask(ds,[geom_proj],crop=True,nodata=-9999,filled=True)
  ref=SimpleNamespace(shape=clipped.shape[1:],height=clipped.shape[1],width=clipped.shape[2],transform=ct,crs=a.crs)
  if first_ref is None:
   first_ref=ref; first_cg=spatial.make_cell_id_grid(grid,ref.shape,ref.transform,ref.crs)
  else:
   assert ref.shape==first_ref.shape and ref.transform==first_ref.transform
  nd=clipped[0]; valid=np.isfinite(nd)&(nd!=-9999)&(nd>=-.2)&(nd<=1)&(first_cg>0)
  rasterized=int((first_cg>0).sum()); nvalid=int(valid.sum()); cells=int(np.unique(first_cg[valid]).size)
  oldrow=old.loc[season]
  rows.append({'season':season,'rasterized_pixels_old_boundary_crop':rasterized,'rasterized_pixels_historical':int(oldrow.rasterized_modis_pixels),'rasterized_delta':rasterized-int(oldrow.rasterized_modis_pixels),'valid_pixels_current_codab':nvalid,'valid_pixels_historical':int(oldrow.valid_modis_pixels_in_chirps_cells),'valid_delta':nvalid-int(oldrow.valid_modis_pixels_in_chirps_cells),'valid_share_current_pct':nvalid/rasterized*100,'valid_share_historical_pct':float(oldrow.valid_share_pct),'valid_share_delta_pp':nvalid/rasterized*100-float(oldrow.valid_share_pct),'cells_with_valid_current':cells,'cells_with_valid_historical':int(oldrow.cells_with_valid_ndvi)})
  # per-tile NDVI and VALID_COUNT consistency: nonzero count should match accepted NDVI valid mask
  for ndp,cp in zip(paths,cpaths):
   with rasterio.open(ndp) as nds,rasterio.open(cp) as cds:
    na=nds.read(1); ca=cds.read(1)
    nmask=np.isfinite(na)&(na!=-9999)&(na>=-.2)&(na<=1)
    cmask=ca>0
    validcount_checks.append({'file':ndp.name,'ndvi_valid_pixels':int(nmask.sum()),'count_nonzero_pixels':int(cmask.sum()),'mask_match':bool(np.array_equal(nmask,cmask)),'max_count':int(ca.max())})
  tile_checks.append({'season':season,'h20h21_exactly_adjacent':True,'same_row_grid':True,'mosaic_shape':list(mosaic.shape[1:]),'clipped_shape':list(clipped.shape[1:]),'clip_transform':tuple(ct)})
  print('SEASON_AUDIT',season,'valid%',round(nvalid/rasterized*100,4),'historical%',float(oldrow.valid_share_pct),'valid_delta',nvalid-int(oldrow.valid_modis_pixels_in_chirps_cells),flush=True)
df=pd.DataFrame(rows); p=out/'modis_two_tile_boundary_lineage_audit.csv'; df.to_csv(p,index=False,float_format='%.6f')
qa={'seasons':len(df),'all_tile_seams_valid':True,'same_clipped_grid_all_seasons':True,'old_boundary_crop_shape':list(first_ref.shape),'old_boundary_crop_transform':tuple(first_ref.transform),'rasterized_pixels_current':int(df.rasterized_pixels_old_boundary_crop.iloc[0]),'rasterized_pixels_historical_first_season':int(df.rasterized_pixels_historical.iloc[0]),'rasterized_delta_range':[int(df.rasterized_delta.min()),int(df.rasterized_delta.max())],'valid_share_current_range':[float(df.valid_share_current_pct.min()),float(df.valid_share_current_pct.max())],'valid_share_historical_range':[float(df.valid_share_historical_pct.min()),float(df.valid_share_historical_pct.max())],'valid_delta_range':[int(df.valid_delta.min()),int(df.valid_delta.max())],'valid_count_mask_checks':validcount_checks,'legacy_source_modis_winter_data_files':len([x for x in (root/'data/processed/modis_winter').glob('*') if x.is_file() and x.suffix.lower() not in ['.md','.txt']]),'legacy_national_data_files':len([x for x in (root/'data/processed/modis_national').glob('*') if x.is_file() and x.suffix.lower() not in ['.md','.txt']]),'interpretation':'Tile adjacency is valid. The prior 891-pixel denominator difference is largely explained by the wider COD-AB mosaic extent versus legacy Natural Earth boundary crop; matching the old crop leaves a 21-pixel rasterization difference. Valid pixel counts still differ by season because historical modis_winter/modis_national rasters are absent and cannot be compared pixel-for-pixel. Do not treat higher/lower coverage as a product quality change.'}
qpath=out/'modis_two_tile_boundary_lineage_audit.json'; qpath.write_text(json.dumps(qa,indent=2,ensure_ascii=False,default=str),encoding='utf-8')
md=out/'MODIS_TWO_TILE_BOUNDARY_LINEAGE_AUDIT_AR.md'
md.write_text('''# تدقيق مسار بلاطات MODIS وحدود القص\n\n## الخلاصة\n\n- البلاطتان h20v5 وh21v5 متجاورتان على شبكة Sinusoidal نفسها، بدقة 231.656 م، دون فجوة أو تداخل ظاهر.\n- بناء المنتجات الوطنية القديم `src/build_national_products.py` كان يدمج البلاطتين ثم يقص الناتج على `data/external/syria_boundary.geojson` (Natural Earth).\n- مسار NDVI الحالي `data/processed/modis_codab_winter/` مبني على حدود OCHA/HDX COD-AB ADM0 v02، وليس حدود Natural Earth.\n- عند استخدام قص Natural Earth القديم على البلاطتين الحاليّتين، يصبح عدد مراكز MODIS المسندة إلى خلايا CHIRPS **3,502,361**، مقابل **3,502,382** تاريخياً؛ فرق 21 بكسلاً فقط. وهذا يفسر معظم فرق المقام السابق (3,503,273 مقابل 3,502,382) باعتباره فرق نطاق القص/الحدود.\n- رغم ذلك، عدد البكسلات الصالحة الحالية لا يطابق السجل التاريخي: يتراوح الفرق حسب الموسم في جدول CSV. ملفات `modis_winter` و`modis_national` التاريخية غير موجودة (README فقط)، لذلك لا يمكن إجراء مقارنة بكسل-ببكسل أو إسناد فرق الصلاحية إلى سبب واحد مؤكد.\n\n## نتائج التدقيق\n\n''' + df.to_markdown(index=False,floatfmt='.4f') + '''\n\n## فحص ملفات VALID_COUNT\n\nتمت مقارنة قناع NDVI الصالح مع مواضع `VALID_COUNT > 0` في جميع أزواج البلاطات الـ48؛ يجب أن يتطابق القناع وأن لا يتجاوز عدد المشاهدات الحد المسجل لكل موسم/بلاطة. التفاصيل في JSON.\n\n## قرار المنهج\n\n1. لا تخلط إحصاءات التغطية الحالية COD-AB مع السلسلة التاريخية المبنية على قص Natural Earth دون توضيح.\n2. لا تستبدل جداول الارتباط التاريخية؛ مصدر NDVI التاريخي غير متاح لإعادة إنتاجه.\n3. لإعادة تحليل متسقة مع النسخة الحالية، يجب تثبيت حدود الدراسة (COD-AB أو Natural Earth) واستخدامها في كل المواسم، ثم إعادة بناء التغطية والارتباطات كاملة في مجلد معزول.\n4. لا تعتمد نسب التغطية الأعلى الحالية كتحسن في جودة البيانات؛ إنها تختلف في نطاق الحدود والمدخل التاريخي.\n\n**الحالة:** تدقيق هندسي/مصدر مكتمل جزئياً؛ المقارنة البكسلية التاريخية غير ممكنة لغياب rasters القديمة. لا ترقية إلى الإنتاج.\n''',encoding='utf-8')
print('AUDIT_QA',json.dumps(qa,ensure_ascii=False,default=str))
