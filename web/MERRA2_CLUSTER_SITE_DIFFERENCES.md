# Exploratory comparison of CHIRPS–MERRA-2 precipitation differences across LST-pattern clusters

## Design

This descriptive analysis assigns 76 regularly spaced MERRA-2 comparison locations to the nearest CHIRPS-grid cell in the national exploratory raw and LOSO-stability cluster map. For each location and each of 24 wet seasons (2002–2025 labels in the source files), it compares seasonal CHIRPS and MERRA-2 totals. Difference is defined as CHIRPS minus MERRA-2. The mapping is approximate: median distance 0.03535 degrees, maximum 0.07906 degrees. The 76-site sample is sparse relative to the 6,967-cell map and is not spatially exhaustive.

## Results

Across 1,824 site-season pairs, median difference is 29.24 mm, mean difference 37.80 mm, and median ratio CHIRPS/MERRA-2 1.197. These summary statistics are descriptive and season/site pairs are not independent.

Median of site-level median differences by raw cluster: {1: 30.947952575683587, 2: 31.051386461257934}. By stability cluster: {1: 29.2004324054718, 2: 34.48167161941528}. Macroregion summaries are in the CSV tables. These group contrasts are not causal; labels are exploratory, clusters are geographically dependent, and the 76 comparison sites are sparsely distributed.

The period sensitivity table separates 2002–2010 and 2011–2025 to expose temporal changes; this is descriptive, not a formal break test.

## Limitations

MERRA-2 and CHIRPS are gridded products with distinct spatial resolution, interpolation and assimilation/source characteristics. CHIRPS is not a ground truth, and MERRA-2 is not independent validation. The site-to-cell nearest-centre assignment can be spatially offset; it is not a footprint-overlap aggregation. These 76 locations cannot support nationwide validation or robust spatial cross-validation. Differences may reflect product methods, grid mismatch, temporal variability, topography and sampling. No causal inference or cluster validation is claimed.

## Outputs

Site mapping, site-season panel, site summary, cluster/macroregion/class summary tables, period sensitivity table, and map figure are provided in the assets folder and this report.
