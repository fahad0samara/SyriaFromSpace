# Sentinel-2 top-30 cropland hotspot sample review

- Top 30 contiguous cropland clusters ranked by cell count, selected in three isolated batches (1–10 existing, 11–20 and 21–30).
- One actual member cell near each cluster centroid; 6 seasonal phase scenes per site (3 phases × 2 seasons).
- Total 180 scene records. This is representative-cell temporal validation, not full-polygon validation.
- Scene QA: 0 date/validity issues; valid-pixel range 75.78–100.00%.

## Site comparison

| cluster_id          | governorate    |   cluster_cells |   ndvi_2023_24 |   ndvi_2024_25 |   delta_ndvi |   valid_pct_min |
|:--------------------|:---------------|----------------:|---------------:|---------------:|-------------:|----------------:|
| Al-Hasakeh_C017     | Al-Hasakeh     |             423 |      0.190104  |      0.103276  |  -0.0868281  |         99.7899 |
| Aleppo_C002         | Aleppo         |             268 |      0.160731  |      0.189817  |   0.0290855  |         99.8288 |
| Hama_C003           | Hama           |              73 |      0.184028  |      0.176834  |  -0.00719382 |         99.6245 |
| Homs_C001           | Homs           |              63 |      0.181733  |      0.13732   |  -0.0444139  |         99.9972 |
| Idleb_C001          | Idleb          |              56 |      0.132372  |      0.144135  |   0.011763   |        100      |
| Ar-Raqqa_C015       | Ar-Raqqa       |              53 |      0.211411  |      0.102785  |  -0.108626   |         99.3846 |
| Aleppo_C012         | Aleppo         |              47 |      0.238205  |      0.120482  |  -0.117723   |         99.8276 |
| Dar'a_C004          | Dar'a          |              44 |      0.100442  |      0.121294  |   0.0208516  |         79.7284 |
| Rural_Damascus_C001 | Rural Damascus |              25 |      0.100959  |      0.0961827 |  -0.0047766  |        100      |
| Quneitra_C001       | Quneitra       |              20 |      0.316308  |      0.338078  |   0.0217704  |         96.9012 |
| As-Sweida_C004      | As-Sweida      |              12 |      0.103448  |      0.112754  |   0.00930591 |         98.652  |
| Ar-Raqqa_C007       | Ar-Raqqa       |              10 |      0.151493  |      0.0902087 |  -0.0612847  |         99.596  |
| Hama_C008           | Hama           |               9 |      0.0993789 |      0.104991  |   0.00561249 |         99.793  |
| Al-Hasakeh_C005     | Al-Hasakeh     |               7 |      0.118288  |      0.0882694 |  -0.0300185  |         99.7922 |
| Quneitra_C002       | Quneitra       |               7 |      0.185687  |      0.153265  |  -0.0324214  |         87.5006 |
| Idleb_C005          | Idleb          |               7 |      0.212542  |      0.316357  |   0.103815   |         99.8141 |
| Ar-Raqqa_C017       | Ar-Raqqa       |               6 |      0.202232  |      0.110879  |  -0.0913522  |         99.7859 |
| Aleppo_C004         | Aleppo         |               6 |      0.0936144 |      0.0980188 |   0.0044044  |         99.7908 |
| Deir-ez-Zor_C010    | Deir-ez-Zor    |               6 |      0.114867  |      0.0788224 |  -0.0360448  |         99.8279 |
| As-Sweida_C006      | As-Sweida      |               6 |      0.0892086 |      0.108943  |   0.0197345  |         87.2768 |
| As-Sweida_C002      | As-Sweida      |               6 |      0.0992701 |      0.10822   |   0.0089499  |         89.6109 |
| As-Sweida_C008      | As-Sweida      |               5 |      0.0875639 |      0.0916638 |   0.0040999  |         99.5992 |
| Hama_C002           | Hama           |               5 |      0.112821  |      0.188969  |   0.0761486  |         75.7799 |
| Dar'a_C002          | Dar'a          |               5 |      0.107853  |      0.119678  |   0.0118247  |         99.3409 |
| Aleppo_C008         | Aleppo         |               4 |      0.192932  |      0.10433   |  -0.0886018  |        100      |
| Al-Hasakeh_C002     | Al-Hasakeh     |               4 |      0.128801  |      0.0826816 |  -0.0461199  |         99.6218 |
| As-Sweida_C007      | As-Sweida      |               4 |      0.173629  |      0.152161  |  -0.0214682  |         99.6303 |
| Aleppo_C010         | Aleppo         |               4 |      0.229412  |      0.115228  |  -0.114184   |        100      |
| Hama_C007           | Hama           |               4 |      0.102343  |      0.131955  |   0.0296127  |         98.9882 |
| Idleb_C002          | Idleb          |               4 |      0.278386  |      0.232061  |  -0.0463249  |         99.2615 |

## Rank-band summary

| rank_band   |   sites |   median_delta |   negative |   positive |   min_valid |   max_valid |
|:------------|--------:|---------------:|-----------:|-----------:|------------:|------------:|
| 1-10        |      10 |    -0.00598521 |          6 |          4 |     79.7284 |    100      |
| 11-20       |      10 |    -0.0128071  |          5 |          5 |     87.2768 |     99.8279 |
| 21-30       |      10 |    -0.00868415 |          5 |          5 |     75.7799 |    100      |

## Limitations

One representative pixel per cluster; two seasons only; image acquisition dates differ; NDVI differences are descriptive and do not establish yield impact or rainfall causation.
