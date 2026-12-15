# HDX / OCHA Syrian Arab Republic: Populated Places

## Source and reuse

- Dataset: Syrian Arab Republic: Populated Places.
- Publisher/producer: UN OCHA Syria / OCHA Field Information Services, distributed through the Humanitarian Data Exchange (HDX).
- Source URL: https://data.humdata.org/dataset/syrian-arab-republic-pop-places
- License: CC BY 3.0 IGO; attribution required. https://creativecommons.org/licenses/by/3.0/igo/
- Source date: 2020-08-16 snapshot (as indicated by the resource filename and source metadata references).
- Local file: `data/external/hdx_syria_populated_places/syr_humanitarian_locations_20200816.xlsx`.
- Local workbook core properties: creator `rehamalmajdoubeh`; last modified 2020-10-14. The local file hash is recorded in `catalog/data_file_provenance.csv`.
- Exact checksum match to the currently published HDX resource has not been verified.

## Workbook contents

| Sheet | Data rows | Purpose |
|---|---:|---|
| `admin1` | 14 | Governorate names and P-codes |
| `admin2` | 62 | District names and P-codes |
| `admin3` | 272 | Sub-district names and P-codes |
| `city_neighbourhoods` | 414 | Neighbourhood hierarchy |
| `Location` | 8,007 | Point-location gazetteer |

The `Location` sheet contains 7,593 `Community` and 414 `Neighbourhood` records, Arabic/English names, ADM0–ADM4 relationships, P-codes, `LastUpdateDate`, and `Latitude_y` / `Longitude_x`. For a populated-place locality seed, use the 7,593 `Community` records only; retain the 414 `Neighbourhood` records as a separate child-level class until the data model explicitly supports neighbourhoods.

## Local QA performed

- 8,007 unique `Location_Pcode` values; no duplicate P-codes.
- No duplicate coordinate pairs.
- No missing latitude or longitude values.
- Coordinates range from latitude 32.328871 to 37.279856 and longitude 35.755151 to 42.336404; all fall within a broad Syria bounding box.
- `LastUpdateDate` values range from 2018-12-19 to 2020-08-19.

These checks validate basic structure and coordinate plausibility only; they do not prove positional accuracy, completeness, currentness, or legal administrative status.

## CRS and limitations

The workbook does not declare a CRS or coordinate accuracy. The field names imply latitude/longitude, but do not by themselves prove EPSG:4326. Keep the CRS as `not declared` in the catalog until the upstream resource metadata or original GIS package confirms it. Treat this as a dated humanitarian gazetteer, not a current authoritative population register.

## Separation from HOT / OSM

Do not merge this dataset with `data/external/hotosm_syria_populated_places_2026/`. The latter is a 2026 OpenStreetMap/Geofabrik snapshot under ODbL-1.0, with different provenance and share-alike obligations. Preserve separate dataset IDs, licenses, and lineage.
