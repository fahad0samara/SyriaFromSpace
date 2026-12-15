# Sentinel-2 validation: Al-Hasakeh C017

## Preliminary result

- Paired valid pixels in the seasonal raster: 9,309,191.
- Pooled pixel median NDVI change: -0.0820.
- Interquartile range: -0.1586 to -0.0314.
- Pixels with NDVI change below -0.02: 81.8%.

## Per-tile summary

| MGRS tile | Median delta | Pixels below -0.02 |
|---|---:|---:|
| 37SEA | -0.0790 | 86.1% |
| 37SFA | -0.0617 | 78.6% |
| 37SFB | -0.0138 | 45.3% |
| 37SGA | -0.0985 | 89.2% |
| 37SGB | -0.1302 | 86.9% |
| 38SKF | -0.1288 | 93.0% |
| 38SKG | -0.1419 | 87.1% |

## Method and limitations

- Public Sentinel-2 L2A scenes from Microsoft Planetary Computer STAC.
- B04/B08 surface reflectance with per-scene quantification and additive offsets; SCL cloud/shadow/snow masking.
- Same MGRS tile and seasonal phase paired between 2023-24 and 2024-25; common 30 m grid; only intersecting valid pixels retained.
- Seasonal raster is the per-pixel median of available paired phase deltas. White gaps indicate missing paired valid coverage.
- This is a one-season-to-one-season comparison, not a 23-year climatological baseline. NDVI is a vegetation greenness indicator, not crop yield; it does not identify the cause of change.

## Output

- `outputs/figures/sentinel2_hasakeh_C017_NDVI_delta_2024_25.png`
- Source tile rasters: `outputs/sentinel2_validation_2024_25/full_polygon_top3/Al-Hasakeh_C017/`