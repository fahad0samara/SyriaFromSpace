# National Environmental Data Catalogue Registry v1

**Date:** 11 December 2026  
**Database:** syria_national_dev  
**Status:** Metadata registry populated; spatial sets, time intervals, coverage and observations remain to be loaded.

## Registered providers and datasets

| Provider | Dataset code | Version | Theme |
|---|---|---|---|
| ESA Climate Change Initiative | ESA_CCI_SM_V09_2 | v09.2 | soils |
| Climate Hazards Center | CHIRPS_V3 | v3-final-monthly | climate |
| TerraClimate data team | TERRACLIMATE_V1_1_ET0 | v1.1 | climate |
| FAO | FAO_WAPOR_V3_L2 | v3-L2 | water |
| NASA LP DAAC | MOD16A2GF_C061 | Collection-6.1 | water |
| ESA WorldCover | ESA_WORLDCOVER_2021 | 2021 | land |
| OCHA / HDX | OCHA_COD_AB_SYRIA | resource-b6cac0a7 | administration |

Seven provider records, seven dataset records and seven initial dataset-version records were inserted transactionally. Source citation/DOI strings were populated only where already established in the project metadata; other citation fields explicitly indicate that bibliographic verification remains pending. No license was inferred.

The OCHA version label is an archived resource identifier, not a claim that the exact source release or current official approval has been established.

## Registered indicators

Nineteen indicators and nineteen initial indicator definitions were registered:

| Dataset | Indicator count | Indicator groups |
|---|---:|---|
| ESA CCI | 6 | ACTIVE/PASSIVE/COMBINED native medians and standardized anomalies |
| CHIRPS | 1 | Monthly precipitation total |
| TerraClimate | 1 | Reference ET0 |
| WaPOR | 4 | Transpiration, soil evaporation, interception, AETI |
| MOD16 | 4 | Primary, loose, clear and valid QA-tier ET |
| WorldCover | 3 | Class fraction, cropland-plus-bare, cropland-minus-bare |
| OCHA COD-AB | 0 | Spatial reference source, not a numeric indicator |

Each indicator has a version 1.0 definition with unit, temporal statistic, spatial statistic, formula where applicable, QA method and uncertainty notes. Nineteen indicator-to-dataset support links were created.

## Interpretation decisions embedded in the registry

- ACTIVE soil moisture is percent saturation; PASSIVE and COMBINED are m³ m⁻³. They are separate indicators.
- Standardized soil-moisture anomalies are dimensionless and separate from native physical values.
- TerraClimate PET is registered as reference ET0, not actual ET.
- WaPOR interception is not irrigation.
- MOD16 QA tiers are separate indicators. Monthly ET is allocated from 8-day totals using overlap-day allocation.
- WorldCover class fractions are not renormalized. The selected class fractions do not sum to one in all cells; omitted classes are not inferred.
- The current national SQLite CCI fact table is October–April seasonal coverage. The separate 2018–2024 full-year analysis panel is not part of that fact table.

## Current database counts

- 7 providers
- 7 datasets
- 7 dataset versions
- 19 indicators
- 19 indicator versions
- 19 indicator-dataset support links

No rows have been inserted into platform.observation, platform.spatial_unit or platform.spatial_relationship at the time this registry was created. Those remain the next implementation gates.
