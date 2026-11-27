# STAC feasibility scan

The initial scan uses the Microsoft Planetary Computer's public STAC endpoint to discover Landsat Collection 2 Level-2 and Sentinel-2 L2A items across a broad Syria-region bounding box for selected windows. It is a catalogue availability scan, not a country-clipped or cloud-filtered analysis. The exact Syria boundary, cloud filtering, paging, and sample imagery quality assessment are subsequent tasks.

The Planetary Computer's STAC API is publicly accessible and catalog data is free; access to some hosted assets may require signing URLs using the public token API/package, without an account. See official docs: https://planetarycomputer.microsoft.com/docs/ and https://planetarycomputer.microsoft.com/docs/concepts/sas/
