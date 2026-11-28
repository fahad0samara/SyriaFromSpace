# Syria Climate Atlas 2001–2025

## Deliverables
- Print-ready landscape A4 PDF: `outputs/atlas/Syria_Climate_Atlas_2001-2025.pdf`
- Public landing page: `web/atlas.html`
- Rebuild script: `src/build_syria_climate_atlas.py`

## Scope
The atlas combines existing quality-checked project outputs for winter NDVI, CHIRPS precipitation, governorate anomalies and trends, monthly climate–vegetation summaries, and MODIS MOD11A2.061 daytime/nighttime land-surface temperature.

The governorate maps use HDX/OCHA Syria COD-AB v02 ADM1 analytical boundaries. They are not legal boundary determinations. MODIS LST is surface skin temperature, not 2-m air temperature.

## Key qualifications
- Winter vegetation and precipitation summaries cover 24 winters, 2001–02 to 2024–25.
- Monthly governorate climate/vegetation series cover October 2001–April 2025.
- MODIS LST has one missing paired-tile composite date, 2022-10-16. All 14 governorate records for 2022–23 remain incomplete; no interpolation was applied.
- Damascus Strict-QA acceptance is approximately 4.1% daytime and 4.2% nighttime. Interpret its LST summaries and trends with exceptional caution.
- Strict QA and Detailed Review remain separate pathways.
- Trend and correlation results are descriptive. No causal or statistical-significance claims are made.
- The project evidence base does not support calibrated runoff, streamflow, groundwater or reservoir-storage estimates.

## Rebuild
From the repository root, run:

```powershell
.\.venv\Scripts\python.exe src\build_syria_climate_atlas.py
```

The script uses ReportLab Platypus to generate the PDF and writes the landing page. It reuses the checked figures already present in `outputs/figures`.

## Sources
- NASA Terra MODIS MOD13Q1.061 NDVI, DOI: 10.5067/MODIS/MOD13Q1.061
- NASA Terra MODIS MOD11A2.061 LST, DOI: 10.5067/MODIS/MOD11A2.061
- CHIRPS v3 gridded precipitation
- HDX/OCHA Syria COD-AB v02 ADM1 analytical boundary reference
- ESA WorldCover 2021 static land-cover reference
