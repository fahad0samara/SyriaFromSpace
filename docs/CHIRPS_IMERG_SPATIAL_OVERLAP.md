# Spatial overlap of CHIRPS and IMERG extreme-rainfall footprints

## Scope

This comparison uses the 15 previously selected months (Oct 2002?Apr 2003, Dec 2012, and Oct 2018?Apr 2019), with 7,428 matched Syria grid cells per month (111,420 cell-month pairs). For each product, the maximum monthly precipitation over those 15 months was calculated at each CHIRPS grid-cell location. This is a selected-month comparison, not a full 2001?2025 IMERG climatology. IMERG V07B is sampled/interpolated onto the CHIRPS cell centres as in the existing full-grid comparison. The products have different native spatial resolutions.

## Threshold overlap

| Threshold (mm/month) | CHIRPS cells | IMERG cells | Shared cells | Jaccard overlap | CHIRPS cells shared (%) | IMERG cells shared (%) |
|---:|---:|---:|---:|---:|---:|---:|
| 200 | 951 | 1176 | 853 | 0.670 | 89.7 | 72.5 |
| 250 | 666 | 604 | 563 | 0.796 | 84.5 | 93.2 |
| 300 | 483 | 338 | 335 | 0.689 | 69.4 | 99.1 |
| 350 | 384 | 169 | 169 | 0.440 | 44.0 | 100.0 |
| 400 | 304 | 54 | 54 | 0.178 | 17.8 | 100.0 |

## Main findings

- At 250 mm, overlap is highest among tested thresholds: 563 cells shared; Jaccard = 0.796. The shared cells represent 84.5% of CHIRPS cells and 93.2% of IMERG cells at this threshold.
- At 300 mm, Jaccard = 0.689; 335 cells shared. The 300-mm IMERG footprint is almost entirely nested within the CHIRPS footprint (99.1% of IMERG threshold cells shared).
- At 350 mm, all 169 IMERG cells are also CHIRPS cells, but CHIRPS has 384 cells, giving Jaccard = 0.440.
- At 400 mm, only 54 IMERG cells remain, all within the 304 CHIRPS cells; Jaccard = 0.178.
- No IMERG cell reaches 500 mm in these 15 months (maximum monthly IMERG value across matched cells and selected months: 434.50 mm). CHIRPS has 206 cells ?500 mm in the selected months. This cannot be generalized to unselected months or interpreted as a universal product ceiling.

## Interpretation

The products show substantial spatial agreement at moderate thresholds (especially 250?300 mm), while the overlap declines sharply at higher thresholds. Within these selected months, IMERG identifies a smaller footprint of high monthly accumulations than CHIRPS. This may reflect differences in product algorithms, spatial resolution, temporal aggregation, sampling/interpolation and retrieval uncertainty; the present comparison cannot isolate their causes. Neither product is ground truth.

## Important caveats

- The 15 months were deliberately selected around episodes of interest, not randomly sampled. Results are selection-conditioned.
- IMERG native grid is coarser than CHIRPS; remapping to CHIRPS cell centres does not create independent fine-scale IMERG observations.
- Jaccard is a thresholded set-overlap measure; it does not measure rainfall amount agreement.
- A threshold absence at ?500 mm applies only to the 15 selected months.
- Spatial autocorrelation means the 7,428 cells are not independent observations. No p-values are used.

![Spatial overlap map](../web/chirps-imerg-spatial-overlap.png)

## Output

- outputs/reports/chirps_imerg_spatial_overlap_thresholds.csv
- web/chirps-imerg-spatial-overlap.png
