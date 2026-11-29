# Reproducibility guide

## Environment (Windows PowerShell)

```powershell
cd C:\Users\<user>\Developer\SyriaFromSpace
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Acquisition and processing

The public STAC catalogue and CHIRPS COG archive are accessed without personal Earthdata or Google Earth Engine credentials. Planetary Computer COG links are signed programmatically with short-lived SAS tokens by the official client.

```powershell
python src\fetch_boundary.py
python src\stac_feasibility_scan.py
python src\winter_inventory.py
python src\inventory_summary.py
python src\spatial_coverage_audit.py
python src\build_modis_winter_composites.py
python src\build_modis_early_composites.py
python src\build_chirps_winter.py
python src\build_chirps_early_winter.py
python src\build_chirps_anomaly.py
python src\build_national_products.py
python src\render_atlas.py
python src\build_report.py
```

The long-record workflow covers winters 2001â€“2002 through 2024â€“2025. The MODIS composites use the MOD13Q1.061 Terra NDVI and DetailedQA assets; CHIRPS v3 monthly COGs are summed for Octoberâ€“April.

## Targeted CHIRPS–IMERG extreme-pixel comparison

The targeted GPM IMERG Final monthly V07B sample files are stored locally under `data/external/gpm_imerg_final_v07b/` and excluded from Git. They were obtained from NSF NCAR GDEX dataset d736000 through OSDF; the source URLs, file sizes, and SHA-256 checksums are recorded in `outputs/reports/imerg_v07b_download_manifest.json`. This sample contains December 2012 and the seven October–April months for winters 2002–03 and 2018–19; it is not a complete Syria-wide IMERG archive.

After the 15 HDF5 files are present, reproduce the comparison and monthly detail tables with:

```powershell
python src\analyze_imerg_extreme_pixel_comparison.py
python src\plot_imerg_chirps_comparison.py
python -m unittest tests.test_imerg_monthly_accumulation -v
```

The script converts the monthly mean rate in mm/hr to depth using exact calendar-month hours, then compares the nearest 0.1° cell and its 3 × 3 neighborhood with CHIRPS at the selected maximum-pixel coordinates. Read `docs/CHIRPS_EXTREME_PIXEL_INVESTIGATION.md` before interpreting the results; IMERG Final is a merged satellite–gauge estimate, not ground truth.

## Dashboard

```powershell
streamlit run web\app.py
```

## Data and storage policy

- Raw and processed rasters are excluded from Git by design.
- Derived maps, summary tables, report, scripts and documentation are release artifacts.
- All data downloads should be reproducible from the source links and scripts.
- Never commit credentials, SAS query strings, tokens, or private account files.
- Catalogue scene counts and bounding-box coverage must not be presented as valid pixel coverage.


For the complete ordered workflow on Windows, run `.\run_pipeline.ps1` from the project root after creating the virtual environment. Individual scripts can also be run separately when only one stage needs rebuilding.

## Governorate-level analysis (separate COD-AB boundary track)

After the MODIS tile composites and national baseline products are available, acquire the HDX/OCHA administrative boundary package and run the subnational workflow:

```powershell
python src\fetch_governorate_boundaries.py
python src\build_modis_codab_winter.py
python src\build_governorate_analysis.py
python -m unittest discover -s tests -v
```

This workflow uses COD-AB ADM0/ADM1 v02 boundaries, not the Natural Earth outline used in the original national release. It rebuilds the 24 MODIS seasonal tile composites from original NDVI and DetailedQA COG acquisitions using COD-AB ADM0 clipping, then re-reads CHIRPS v3 monthly COG windows clipped to COD-AB ADM0. Successfully built CHIRPS seasonal rasters are cached under `data/processed/chirps_codab_winter/`. Read `docs/GOVERNORATE_ANALYSIS.md` before interpreting or comparing the subnational outputs.


WorldCover-stratified NDVI analysis: `python src/analyze_worldcover_stratified_ndvi.py`.
