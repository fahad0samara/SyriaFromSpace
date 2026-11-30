# Temporal stability of CHIRPS–IMERG differences by governorate and macroregion

## Design

The 24 winters (2001–02 to 2024–25) are divided chronologically into three non-overlapping 8-winter windows: 2001–09, 2009–17 and 2017–25. The median of each governorate’s eight seasonal ratios and differences is compared across windows. The national and macroregion summaries aggregate seasonal CHIRPS and IMERG totals before forming ratios. This is a descriptive temporal stability test; bootstrap intervals resample seasons within the windows and are not spatial or product-error uncertainty intervals.

## Governorate median seasonal ratio

| Governorate | Early | Middle | Recent |
|---|---:|---:|---:|
| Al-Hasakeh | 0.907 | 0.993 | 1.202 |
| Aleppo | 0.836 | 0.861 | 0.801 |
| Ar-Raqqa | 0.802 | 0.859 | 0.914 |
| As-Sweida | 1.698 | 1.419 | 1.830 |
| Damascus | 0.656 | 0.615 | 0.914 |
| Dar'a | 1.073 | 1.047 | 1.219 |
| Deir-ez-Zor | 0.798 | 0.816 | 0.793 |
| Hama | 0.885 | 1.001 | 1.086 |
| Homs | 0.747 | 0.775 | 0.908 |
| Idleb | 0.858 | 0.881 | 0.893 |
| Lattakia | 1.407 | 1.468 | 1.537 |
| Quneitra | 1.457 | 1.530 | 1.672 |
| Rural Damascus | 0.861 | 0.818 | 1.166 |
| Tartous | 1.287 | 1.329 | 1.588 |

## Ranking consistency

| period1          | period2          |   spearman_rank_rho |   p_descriptive |
|:-----------------|:-----------------|--------------------:|----------------:|
| Early (2001–09)  | Middle (2009–17) |            0.956044 |     9.46978e-08 |
| Early (2001–09)  | Recent (2017–25) |            0.876923 |     3.8297e-05  |
| Middle (2009–17) | Recent (2017–25) |            0.789011 |     0.000794614 |

## Macroregion stability

| Macroregion | Period | Median ratio | Median difference (mm) | Seasons ratio >1 |
|---|---|---:|---:|---:|
| North/northeast | Early (2001–09) | 0.839 | -187.1 | 1/8 |
| North/northeast | Middle (2009–17) | 0.878 | -118.8 | 2/8 |
| North/northeast | Recent (2017–25) | 0.997 | -0.2 | 4/8 |
| South/Damascus | Early (2001–09) | 1.135 | 187.2 | 7/8 |
| South/Damascus | Middle (2009–17) | 1.121 | 137.6 | 6/8 |
| South/Damascus | Recent (2017–25) | 1.382 | 388.9 | 7/8 |
| West/coastal/upland | Early (2001–09) | 1.223 | 503.6 | 7/8 |
| West/coastal/upland | Middle (2009–17) | 1.274 | 493.2 | 7/8 |
| West/coastal/upland | Recent (2017–25) | 1.430 | 899.6 | 8/8 |

## National stability

| Period | Median seasonal ratio | Seasons ratio >1 | n |
|---|---:|---:|---:|
| Early (2001–09) | 1.058 | 8/8 | 8 |
| Middle (2009–17) | 1.108 | 6/8 | 8 |
| Recent (2017–25) | 1.228 | 7/8 | 8 |

### Temporal bootstrap ranges for median national seasonal ratio

| period           |   median_ratio_boot_lo |   median_ratio_boot_hi |   mean_ratio_boot_lo |   mean_ratio_boot_hi |
|:-----------------|-----------------------:|-----------------------:|---------------------:|---------------------:|
| Early (2001–09)  |               1.00525  |                1.13006 |             1.03263  |              1.11911 |
| Middle (2009–17) |               0.930771 |                1.25848 |             0.982755 |              1.20772 |
| Recent (2017–25) |               1.08664  |                1.52713 |             1.12271  |              1.47382 |

## Interpretation and limitations

- Differences are temporally tested, not externally validated.
- Eight seasons per window is a modest sample; chronology is confounded with evolving product coverage/algorithms and hydrologic conditions.
- No spatial independence is assumed, and these intervals do not quantify measurement error.
- No national correction factor is inferred.
- Governorate ordering is examined via rank correlations, but ranking similarity is not a causal or validation test.

## Figures

![Governorate ratio heatmap](../web/chirps-imerg-period-stability.png)

![Macroregion temporal stability](../web/chirps-imerg-macroregion-period-stability.png)
