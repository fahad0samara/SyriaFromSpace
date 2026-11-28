# Pixel-wise winter NDVI trends and spatial change

## Purpose

Governorate means conceal substantial within-governorate variation. This supplementary spatial analysis estimates the direction and magnitude of winter NDVI change at the MODIS pixel scale, then summarizes the pixel results by the same 14 COD-AB ADM1 aggregation zones.

## Data and processing

- Source: MODIS Terra MOD13Q1.061 NDVI and DetailedQA, accessed as original Planetary Computer COG acquisitions.
- Period: 24 October-April winter seasons, 2001-02 through 2024-25.
- Spatial grid: native MODIS sinusoidal grid, approximately 231.66 m pixel spacing; the two Syria-covering tiles are joined without resampling for analysis.
- Seasonal value: median of available, QA-filtered 16-day NDVI observations for each winter season.
- QA: MODLAND QA=0; land/water class land or coast; snow and shadow flags unset; NDVI range -0.2 to 1.0. VI usefulness bits 2-5 are not additionally thresholded.
- Pixel trend: ordinary least-squares slope against sequential winter-season index, reported as NDVI units per decade. At least 18 of 24 seasons are required.
- Recent-vs-early contrast: mean of the five latest seasons (2020-21 to 2024-25) minus the mean of the first five (2001-02 to 2005-06). Each five-season window requires at least four valid seasons.
- Governorate summaries: unweighted summaries of valid pixel-centre values within each COD-AB ADM1 polygon. Pixel shares are grid-cell counts, not exact area fractions.
- Processing is row-windowed to limit memory. The resulting rasters retain the native MODIS sinusoidal grid.

## Main spatial findings

All 14 governorates have at least 97.3% of their in-polygon pixel centres meeting the 18-season trend requirement. This is a temporal completeness statistic, not a statement that every pixel is a valid land observation in every season.

The spatial pattern is heterogeneous. The pixel-wise mean OLS slope is positive in all 14 governorates, but this does not mean all pixels greened. In Al-Hasakeh, for example, about 69.8% of trend-valid pixels have positive slopes and 30.2% negative slopes. Deir-ez-Zor is close to an even split (51.7% positive, 48.3% negative). In contrast, Homs has about 92.5% positive-slope pixels.

The five-season recent-minus-early contrast tells a different story in several regions. The mean contrast is negative in Al-Hasakeh (-0.0284), Aleppo (-0.0186), Deir-ez-Zor (-0.0117), while Idleb is close to neutral (+0.0006). Positive recent-minus-early contrasts are strongest in Tartous (+0.0602), Lattakia (+0.0388), and Dar'a (+0.0333). This contrast is not a trend estimate and can differ from the 24-season slope because it compares only two five-season windows.

## Outputs

- `data/processed/spatial_ndvi_trends/NDVI_OLS_SLOPE_PER_DECADE.tif`
- `data/processed/spatial_ndvi_trends/NDVI_LATE5_MINUS_EARLY5.tif`
- `data/processed/spatial_ndvi_trends/NDVI_VALID_SEASONS_COUNT.tif`
- `outputs/reports/governorate_spatial_trend_summary.csv`
- `outputs/reports/governorate_spatial_trend_summary.json`
- `outputs/figures/syria_pixelwise_ndvi_trend_per_decade.png`
- `outputs/figures/syria_pixelwise_ndvi_late5_vs_early5.png`

The map colour stretches are symmetrically clipped at +/-0.07 NDVI per decade (trend) and +/-0.12 NDVI (five-season contrast) for visual readability. The source GeoTIFF values are not clipped.

## Interpretation limits

These are descriptive remote-sensing indicators, not measurements of crop yield, biomass, agricultural productivity, or ecological condition. NDVI is sensitive to vegetation phenology, crop calendars, irrigation, land-cover change, soil background, mixed pixels, cloud/aerosol contamination, and the MODIS QA selection. The trend is an OLS slope; no pixel-wise significance testing, serial-correlation correction, or causal attribution is performed. The five-season contrast is sensitive to the selected windows. Spatial patterns should be treated as screening evidence for follow-up, not as proof of land degradation or recovery.

COD-AB v02 (valid on 17 December 2020) is used for fixed administrative aggregation zones, not as a legal/cadastral boundary statement. Do not directly compare these zonal results with the separate national Natural Earth AOI series without harmonizing the mask.

## Reproduction

Run `python src/build_spatial_ndvi_trends.py` after the COD-AB MODIS winter tile composites have been built. The script requires the project Python environment and the already acquired 48 seasonal tile rasters.
