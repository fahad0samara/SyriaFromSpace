# Spatial autocorrelation audit of cellwise LST–NDVI and rainfall–LST association fields

## Method
Global Moran’s I was calculated for each cellwise temporal association field on the CHIRPS 0.05-degree grid using rook adjacency (shared edge; grid row/column neighbours). Permutation inference permuted field values over the observed cell set (999 replicates; seed 20261201). The p-value is two-sided and uses the finite-permutation correction. This is a global field-clustering test, not a local hotspot/significance map; permutation exchangeability is a simplifying null and spatial patterns remain descriptive.

## Results

| relationship                     | field   |   cells |   rook_pairs |   moran_I |   permutation_p_two_sided |    null_mean |    null_sd |   null_q025 |   null_q975 |   permutations |     seed |
|:---------------------------------|:--------|--------:|-------------:|----------:|--------------------------:|-------------:|-----------:|------------:|------------:|---------------:|---------:|
| Day-night LST difference -> NDVI | raw     |    6967 |        13315 |  0.660059 |                     0.001 |  0.000134435 | 0.00879562 |  -0.0172158 |   0.0170825 |            999 | 20261201 |
| Day-night LST difference -> NDVI | partial |    6967 |        13315 |  0.589887 |                     0.001 | -0.000428601 | 0.00856318 |  -0.0168018 |   0.0166261 |            999 | 20261201 |
| Daytime LST -> NDVI              | raw     |    7018 |        13441 |  0.780793 |                     0.001 |  0.000466589 | 0.00860821 |  -0.0167922 |   0.0164684 |            999 | 20261201 |
| Daytime LST -> NDVI              | partial |    7018 |        13441 |  0.714433 |                     0.001 | -0.000724677 | 0.00819432 |  -0.0161578 |   0.0150385 |            999 | 20261201 |
| Nighttime LST -> NDVI            | raw     |    7000 |        13393 |  0.739372 |                     0.001 | -0.000398336 | 0.00888963 |  -0.0176649 |   0.0169772 |            999 | 20261201 |
| Nighttime LST -> NDVI            | partial |    7000 |        13393 |  0.650451 |                     0.001 |  7.67464e-05 | 0.00822972 |  -0.0159914 |   0.0161305 |            999 | 20261201 |
| Wet-day frequency -> daytime LST | raw     |    7018 |        13441 |  0.804052 |                     0.001 | -0.000269417 | 0.00905915 |  -0.0182358 |   0.0176901 |            999 | 20261201 |
| Wet-day frequency -> daytime LST | partial |    7018 |        13441 |  0.66277  |                     0.001 | -6.6577e-05  | 0.00842605 |  -0.0160131 |   0.0161717 |            999 | 20261201 |
| Longest dry spell -> daytime LST | raw     |    7018 |        13441 |  0.699502 |                     0.001 | -0.00078609  | 0.00874563 |  -0.0185558 |   0.0156113 |            999 | 20261201 |
| Longest dry spell -> daytime LST | partial |    7018 |        13441 |  0.68116  |                     0.001 | -0.000241798 | 0.00850428 |  -0.0177321 |   0.0171125 |            999 | 20261201 |
| Event count -> daytime LST       | raw     |    7018 |        13441 |  0.694436 |                     0.001 |  0.000200657 | 0.00861292 |  -0.0158553 |   0.0169808 |            999 | 20261201 |
| Event count -> daytime LST       | partial |    7018 |        13441 |  0.675376 |                     0.001 | -0.000158339 | 0.00841059 |  -0.0155628 |   0.0167812 |            999 | 20261201 |

## Interpretation and limitations

All fields show substantial positive spatial autocorrelation, meaning neighboring cells tend to have similar coefficient values. This supports describing the coefficient fields as spatially structured, but does not validate any local coefficient, establish causality, or quantify temporal sampling uncertainty. Values and permutation p-values are global summaries. Rook adjacency excludes diagonal neighbours; the test uses only cells with finite coefficients for the given relationship.
