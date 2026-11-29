from __future__ import annotations
import numpy as np
from scipy.ndimage import convolve, uniform_filter, distance_transform_edt

def derive_terrain_metrics(dem: np.ndarray, resolution_m: float):
    """Return Horn-style slope, Riley eight-neighbour TRI and 3x3 local SD.

    Missing elevations are nearest-neighbour filled only for derivative
    calculation; callers must apply their valid-data mask to summaries.
    """
    arr=np.asarray(dem,dtype=np.float64)
    if arr.ndim!=2 or min(arr.shape)<3: raise ValueError('DEM must be a 2-D array at least 3x3')
    if not np.isfinite(arr).all():
        bad=~np.isfinite(arr)
        if bad.all(): raise ValueError('DEM contains no finite elevations')
        inds=distance_transform_edt(bad,return_distances=False,return_indices=True)
        arr=arr[tuple(inds)]
    gy,gx=np.gradient(arr,float(resolution_m),float(resolution_m))
    slope=np.degrees(np.arctan(np.hypot(gx,gy)))
    # Direct neighbour differences avoid catastrophic cancellation from
    # sum-of-squares identities when elevations have a large vertical offset.
    padded=np.pad(arr,1,mode='edge')
    tri_sq=np.zeros_like(arr)
    sum_delta=np.zeros_like(arr)
    sum_delta_sq=np.zeros_like(arr)
    h,w=arr.shape
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            neighbour=padded[1+dy:1+dy+h,1+dx:1+dx+w]
            delta=neighbour-arr
            sum_delta+=delta
            sum_delta_sq+=delta*delta
            if dy!=0 or dx!=0: tri_sq+=delta*delta
    tri=np.sqrt(tri_sq)
    # Stable 3x3 population SD, expressed relative to each centre elevation
    # to avoid cancellation when the DEM has a large absolute vertical offset.
    mean_delta=sum_delta/9.0
    local_sd=np.sqrt(np.maximum(sum_delta_sq/9.0-mean_delta*mean_delta,0.0))
    return slope,tri,local_sd
