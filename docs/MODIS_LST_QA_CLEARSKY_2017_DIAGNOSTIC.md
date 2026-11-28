# MODIS LST QA and Clear-Sky Diagnostic — Winter 2017–18

**Status:** Local diagnostic; not published, not committed, and not incorporated into the public atlas.  
**Product:** MODIS/Terra MOD11A2.061, 8-day, 1 km.  
**Period:** STAC search interval 2017-10-01 to 2018-04-30; 27 intersecting composites (first composite start 2017-09-30, last 2018-04-23).  
**Geography:** Damascus, Rural Damascus, Deir-ez-Zor, Quneitra, Tartous; HDX/OCHA COD-AB ADM1 boundaries.

## Processing and validation

- Retrieved 54 Terra tile-items (two tiles per composite date) from the Microsoft Planetary Computer STAC collection `modis-11A2-061`.
- Processed 27 dates × 5 governorates = 135 daily governorate records.
- Day and night were analysed separately.
- Polygon geometry masks define the spatial denominator independently of raster nodata masks.
- LST was considered available when the raw value was at least 7500 (scale factor 0.02 K); raw zero is the LST fill value.
- QC values were read as raw uint8. A QC value of zero is retained as a valid bit pattern when paired with valid LST; the COG nodata metadata alone is not used to mask QC.
- `Clear_sky_days` and `Clear_sky_nights` are uint8 bit fields. Zero is treated as the layer fill value; for nonzero values, the number of set bits (0–8) is counted.
- The six assets (day/night LST, QC, and clear-sky coverage) were checked for matching CRS, transform, dimensions, and crop shapes.
- QA fields were decoded independently: mandatory QA (bits 0–1), data quality (bits 2–3), emissivity error (bits 4–5), and LST error (bits 6–7).

## QA interpretation

NASA's MOD11 Collection 6.1 User Guide defines mandatory QA `00` as LST produced with good quality. Mandatory QA `01` means LST was produced with other quality and explicitly recommends examining the more detailed QA fields. It is therefore not appropriate to treat every `01` value as automatically equivalent to a cloud/no-LST observation.

Two separate screening paths are reported:

1. **Strict path (primary):** mandatory QA = `00`; data quality = `00`; emissivity error flag <= `01` (<=0.02); LST error flag <= `01` (<=2 K).
2. **Detailed-QA review path (sensitivity only):** mandatory QA in `00` or `01`, while still requiring data quality = `00`, emissivity error <= `01`, and LST error <= `01`. The `01` subset is counted separately. This is a conditional review of the product's detailed flags, not a claim that the two mandatory-QA classes are identical.

## Seasonal results

| Governorate | Day LST available % | Day strict QA % | Day detailed-QA review % | Night LST available % | Night strict QA % | Night detailed-QA review % |
|---|---:|---:|---:|---:|---:|---:|
| Damascus | 99.11 | 3.57 | 76.66 | 99.68 | 4.52 | 90.44 |
| Rural Damascus | 96.72 | 80.66 | 99.70 | 99.92 | 85.81 | 99.95 |
| Deir-ez-Zor | 96.36 | 79.73 | 99.97 | 99.82 | 91.02 | 100.00 |
| Quneitra | 98.54 | 77.29 | 99.96 | 99.88 | 83.53 | 99.95 |
| Tartous | 99.61 | 72.72 | 99.92 | 98.75 | 74.48 | 99.94 |

### Damascus QA counts

| Field | Day | Night |
|---|---:|---:|
| Valid LST pixel-observations | 3,693 | 3,714 |
| Mandatory QA = 00 | 132 | 168 |
| Mandatory QA = 01 | 3,561 | 3,546 |
| Data quality = 00 | 3,693 | 3,714 |
| Emissivity error <= 0.02 | 3,693 | 3,714 |
| LST error <= 2 K | 2,831 | 3,359 |
| Strictly accepted | 132 | 168 |
| Detailed-QA review accepted | 2,831 | 3,359 |
| Of reviewed values coming from mandatory QA = 01 | 2,699 | 3,191 |

The largest remaining exclusion in Damascus under the detailed-QA review path is the LST error flag `10` (>2 K and <=3 K): 862 day observations and 355 night observations.

## Clear-sky coverage

Mean number of clear-sky daily inputs represented in each valid 8-day composite (0–8), calculated from the set bits of the clear-sky byte:

| Governorate | Day mean clear-sky inputs | Night mean clear-sky inputs |
|---|---:|---:|
| Damascus | 4.53 | 5.28 |
| Rural Damascus | 5.15 | 5.46 |
| Deir-ez-Zor | 4.72 | 5.22 |
| Quneitra | 4.47 | 4.68 |
| Tartous | 3.84 | 3.99 |

All valid LST observations in this diagnostic had corresponding non-fill clear-sky coverage values. The clear-sky counts do not establish the quality of every daily LST value contributing to the 8-day composite.

## Interpretation

1. The very low strict acceptance rate in Damascus is not explained by an absence of LST or by a markedly lower number of clear-sky daily inputs.
2. It is primarily associated with the mandatory QA `01` class. The product guide says this class should trigger examination of detailed QA rather than automatic rejection.
3. After applying the detailed-QA thresholds separately, 76.66% of valid daytime and 90.44% of valid nighttime LST observations in Damascus pass the review path. These remain sensitivity results, not replacements for the strict series.
4. The diagnostic does not establish why Damascus has so many mandatory QA `01` pixels. Urban land cover, emissivity, viewing geometry, or other factors are hypotheses only; no cause is assigned here.
5. MOD11A2 is an 8-day simple average of corresponding MOD11A1 daily LST values; the composite QA is based on the majority of input daily QA values. A good composite-level flag therefore does not guarantee that every contributing daily observation individually passed the same detailed QA thresholds.
6. MODIS LST is land-surface skin temperature, not near-surface air temperature. These results do not establish heat stress, drought causation, or a vegetation response.

## Files

- Script v1: `src/diagnose_lst_qa_clearsky_2017.py`
- Script v2 (adds detailed-QA sensitivity path): `src/diagnose_lst_qa_clearsky_2017_v2.py`
- Daily diagnostics v1: `outputs/reports/modis_lst_qa_clearsky_2017_daily.csv`
- Summary v1: `outputs/reports/modis_lst_qa_clearsky_2017_summary.csv`
- Daily diagnostics v2: `outputs/reports/modis_lst_qa_clearsky_2017_v2_daily.csv`
- Summary v2: `outputs/reports/modis_lst_qa_clearsky_2017_v2_summary.csv`

No website assets, public report, manuscript, or Git commit were changed.

## Official product references

- NASA MOD11 Collection 6.1 User Guide: https://modis-land.gsfc.nasa.gov/pdf/MOD11_User_Guide_V61.pdf
- NASA LAADS MOD11A2 product page: https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/products/MOD11A2/
- MOD11A2.061 DOI: https://doi.org/10.5067/MODIS/MOD11A2.061
