import importlib.util
mods=['rasterio','geopandas','shapely','numpy','matplotlib','pystac_client','planetary_computer','requests','scipy','xarray','dask']
for m in mods: print(m, bool(importlib.util.find_spec(m)))
