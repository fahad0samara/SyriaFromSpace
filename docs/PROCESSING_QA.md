# Processing and QA protocol

## MODIS Terra MOD13Q1.061
- Catalogue collection: modis-13Q1-061 in Microsoft Planetary Computer STAC.
- Candidate period: winter seasons October–April.
- Spatial tiles: h20v05 and h21v05, selected from tile geometry intersecting the generalized Syria AOI.
- NDVI band: 250m_16_days_NDVI; scale factor 0.0001.
- Quality band: 250m_16_days_VI_Quality (DetailedQA).
- Current conservative pixel mask: VI quality bits 0–1 = 0; land/water bits 11–13 in {1,2}; snow/ice bit 14 = 0; shadow bit 15 = 0; NDVI valid range -2000..10000.
- Seasonal statistic: pixel-wise median of valid 16-day observations.
- Companion layer: number of valid observations per pixel.

## CHIRPS v3
- Product: monthly global COGs at 0.05°.
- Winter total: sum October through April monthly totals.
- Country clipping uses the same generalized Natural Earth AOI.
- Summary is computed only for cells with all seven monthly values.

## Cross-dataset interpretation
- MODIS and CHIRPS have different spatial supports; rainfall is not resampled to imply 250 m precision.
- Any association is descriptive, not causal.
- The Natural Earth boundary is generalized; all national area and edge statistics are approximate.
- A catalogue footprint does not equal valid pixel coverage; valid-observation masks are the relevant quality layer.

## Long-term trend layer
- Per-pixel ordinary least-squares slope is fitted to winter seasonal median NDVI across the 2001–2025 record.
- Trend is reported as NDVI units per decade.
- Pixels require at least 12 valid winter seasons.
- This is a descriptive linear slope, not a significance test and not evidence of cause.
- National CHIRPS mean rainfall is area-weighted using cosine of latitude on the geographic grid; median remains the unweighted median of valid grid cells.
