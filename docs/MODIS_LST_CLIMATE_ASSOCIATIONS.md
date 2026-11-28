# MODIS LST, NDVI and precipitation — Governorate association atlas

## Purpose and design
This exploratory analysis compares each governorate's seasonal MODIS Terra MOD11A2 Strict-QA mean LST with the corresponding winter NDVI mean and mean monthly precipitation. Each governorate is analysed separately across 24 winters (2001–02 through 2024–25). Pearson r is mapped; Spearman rho is retained in the accompanying CSV.

The spatial figure is `outputs/figures/modis_lst/lst_climate_vegetation_correlation_maps.png`. The map shows four Pearson association panels:
- Daytime Strict-QA LST vs winter NDVI.
- Daytime Strict-QA LST vs mean monthly precipitation.
- Nighttime Strict-QA LST vs winter NDVI.
- Nighttime Strict-QA LST vs mean monthly precipitation.

## Descriptive results
Across the 14 governorates:
- Daytime Strict-QA LST vs winter NDVI: Pearson r is negative in 13/14 governorates; the simple mean of the 14 coefficients is -0.255.
- Daytime Strict-QA LST vs mean monthly precipitation: Pearson r is negative in 13/14; simple mean -0.224.
- Nighttime Strict-QA LST vs winter NDVI: Pearson r is positive in all 14; simple mean +0.466.
- Nighttime Strict-QA LST vs mean monthly precipitation: Pearson r is positive in 13/14; simple mean +0.164.

These are averages of 14 governorate-level coefficients, not pooled national correlations or inferential estimates. They do not establish causal relationships or a uniform physical mechanism. Daytime and nighttime patterns differ and should not be collapsed into a single LST signal.

## Sensitivity to the incomplete 2022–23 season
All four associations were recalculated after excluding 2022–23 completely (n=23 seasons per governorate):
- Daytime LST vs NDVI: mean Pearson r changes from -0.255 to -0.248; negative coefficients occur in 12/14 governorates.
- Daytime LST vs precipitation: mean Pearson r changes from -0.224 to -0.235; negative coefficients remain in 13/14.
- Nighttime LST vs NDVI: mean Pearson r changes from +0.466 to +0.461; positive coefficients remain in 14/14.
- Nighttime LST vs precipitation: mean Pearson r changes from +0.164 to +0.191; positive coefficients remain in 13/14.

This sensitivity indicates that the broad sign pattern is not driven solely by the incomplete season. It does not address other confounding, sampling effects, or measurement-quality differences.

## Critical limitations
- Damascus strict-QA acceptance averages only about 4.1% by day and 4.2% by night. Its LST-derived coefficients should be treated with particular caution.
- MOD11A2 is land-surface skin temperature, not 2-m air temperature.
- MOD11A2 8-day composites and clear-sky sampling can produce observation-selection effects.
- NDVI and precipitation are also seasonal aggregates; shared seasonality and spatial covariates may contribute to correlations.
- Potential confounders include land cover, elevation, terrain, irrigation, urbanisation, emissivity, and sampling.
- No p-values, significance claims, causal interpretation, or predictive model are provided.

## Output files
- `outputs/reports/modis_lst_ndvi_precip_correlations.csv` — original 24-season Pearson and Spearman correlations.
- `outputs/reports/modis_lst_climate_association_sensitivity.csv` — day/night Strict-QA associations for all 24 seasons and the 23-season sensitivity sample.
- `outputs/figures/modis_lst/lst_climate_vegetation_correlation_maps.png` — spatial Pearson-correlation panels.
- `outputs/reports/modis_lst_climate_vegetation_merged.csv` — joined governorate-season series.

## Disposition
**EXPLORATORY ASSOCIATION ANALYSIS: COMPLETE; DESCRIPTIVE ONLY.** The broad day/night sign patterns persist when the incomplete season is excluded, but confounding and observation-quality limitations preclude causal interpretation.
