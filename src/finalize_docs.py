from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
inv=ROOT/'docs/DATA_INVENTORY.csv'
s=inv.read_text(encoding='utf-8')
s=s.replace('2015-2025 pixel-QA composites processing; 2001-2015 extension queued','2001-2025 pixel-QA seasonal composites complete')
s=s.replace('24 seasonal rasters complete','24 seasonal rasters complete; area-weighted summaries')
inv.write_text(s,encoding='utf-8')
status="""# Project status — release candidate

## Completed
- Isolated project workspace, charter, open-data policy and version-controlled repository.
- Generalized Natural Earth Syria AOI acquired and validated for exploratory national clipping.
- Landsat C2 L2 and Sentinel-2 L2A candidate scene inventory completed for 2015–2025: 19,184 polygon-intersect records.
- MODIS Terra MOD13Q1.061 winter processing completed for 24 seasons, 2001–2002 through 2024–2025, with DetailedQA screening and per-pixel valid-observation counts.
- CHIRPS v3 monthly COGs processed for 24 winter seasons; October–April totals, area-weighted national means and pixel-wise rainfall anomalies generated.
- Per-pixel NDVI baseline, seasonal anomalies and OLS trend-per-decade layer generated.
- Six-panel atlas, rainfall anomaly figure, seasonal NDVI animation, national metrics and PDF report generated.
- Streamlit dashboard and static portfolio website prepared.
- Automated project tests and GitHub Actions workflows prepared.

## Interpretation limits
- NDVI is a spectral vegetation indicator, not crop yield, biomass or direct land-degradation evidence.
- CHIRPS is a gridded blended precipitation product, not a substitute for local rain gauges.
- NDVI–rainfall associations are descriptive and not causal.
- Landsat and Sentinel-2 remain candidate-scene inventories; their pixel-level cross-validation is not part of this release.
- Natural Earth boundary is generalized and not suitable for legal/cadastral or fine-scale work.
- Raw and processed rasters are excluded from the source repository; the workflows rebuild them from open sources.

## Release state
- Local processing and report outputs: complete, subject to automated QA.
- Public repository and Pages site: publish after QA and successful push.
"""
(ROOT/'docs/STATUS.md').write_text(status,encoding='utf-8')
road="""# Roadmap

## Phase 0 — Workspace and charter
- [x] Isolated project folder, scope, open-data policy, Git and Python environment.

## Phase 1 — Dataset feasibility
- [x] Syria AOI and source documentation.
- [x] Landsat and Sentinel-2 polygon-intersect candidate inventory.
- [x] Cloud metadata summaries and footprint screening.

## Phase 2 — Data acquisition and processing
- [x] MODIS Terra MOD13Q1.061 24-winter seasonal composites.
- [x] DetailedQA pixel screening and valid-observation count layers.
- [x] CHIRPS v3 October–April totals for 24 winters.
- [x] Rainfall area-weighted national summaries and pixel anomalies.

## Phase 3 — Analysis
- [x] National seasonal metrics.
- [x] Pixel-wise vegetation baseline and anomalies.
- [x] Per-pixel linear NDVI trend estimates (minimum 12 valid seasons).
- [x] Descriptive vegetation–rainfall comparison.

## Phase 4 — Visual storytelling
- [x] Six-panel map atlas.
- [x] 24-season NDVI animation.
- [x] Rainfall anomaly map.
- [x] PDF report and interactive dashboard.

## Phase 5 — Public release
- [x] Documentation, attribution and automated QA.
- [ ] Public GitHub repository and portfolio site.
"""
(ROOT/'docs/ROADMAP.md').write_text(road,encoding='utf-8')
release="""# Release checklist

- [x] Open-data-only policy and third-party attribution documented.
- [x] No commercial imagery or private credentials stored in repository.
- [x] MODIS quality flags and scaling documented.
- [x] CHIRPS monthly aggregation and area-weighted summary documented.
- [x] Generalized boundary limitation documented.
- [x] Raw/processed raster directories excluded from Git.
- [x] Summary tables, figures and report prepared for release.
- [x] Python source compilation passed.
- [x] Unit tests passed locally.
- [x] GitHub Actions CI workflow added.
- [x] GitHub Pages workflow added.
- [ ] Public repository pushed.
- [ ] Portfolio site deployment checked.
"""
(ROOT/'docs/RELEASE_CHECKLIST.md').write_text(release,encoding='utf-8')
readme=ROOT/'README.md'; s=readme.read_text(encoding='utf-8')
links="\n\n## Live project\n- Portfolio: https://fahad0samara.github.io/SyriaFromSpace/\n- Source: https://github.com/fahad0samara/SyriaFromSpace\n"
if '## Live project' not in s: s+=links
if 'syria_chirps_anomaly_2024_2025.png' not in s:
 s=s.replace('outputs/figures/syria_green_pulse_2001_2025.gif — seasonal NDVI animation.','outputs/figures/syria_green_pulse_2001_2025.gif — seasonal NDVI animation.\n- outputs/figures/syria_chirps_anomaly_2024_2025.png — rainfall total and anomaly map.')
readme.write_text(s,encoding='utf-8')
df=pd.read_csv(ROOT/'outputs/reports/national_winter_metrics.csv')
green=df.loc[df.ndvi_mean.idxmax()]; low=df.loc[df.ndvi_mean.idxmin()]
wet=df.loc[df.chirps_mean_oct_apr_mm.idxmax()]; dry=df.loc[df.chirps_mean_oct_apr_mm.idxmin()]
post=f"""SYRIA GREEN WATCH | 24 winters of Syria's green pulse (2001–2025)

I built Syria Green Watch, an open Earth-observation project that brings together satellite vegetation signals and rainfall context across Syria.

What is inside:
• 24 winter seasons of MODIS Terra MOD13Q1.061 NDVI composites at 250 m nominal resolution.
• Pixel-level quality screening and valid-observation counts.
• Seasonal vegetation anomalies and a per-pixel linear trend layer.
• CHIRPS v3 October–April rainfall totals and rainfall anomalies.
• A six-panel atlas, animated seasonal sequence, PDF report and interactive dashboard.

A few results from the current national summary:
• Highest mean winter NDVI: {green.season} ({green.ndvi_mean:.3f}).
• Lowest mean winter NDVI: {low.season} ({low.ndvi_mean:.3f}).
• Wettest CHIRPS winter: {wet.season} ({wet.chirps_mean_oct_apr_mm:.1f} mm area-weighted mean).
• Driest CHIRPS winter: {dry.season} ({dry.chirps_mean_oct_apr_mm:.1f} mm area-weighted mean).

The project uses open datasets and reproducible Python/GIS workflows. No commercial imagery, paid APIs or Google Earth Engine account are required.

Important: NDVI is not crop yield or direct biomass. CHIRPS is gridded rainfall, not a replacement for local gauges. Associations are descriptive, not causal.

Project and methods: https://github.com/fahad0samara/SyriaFromSpace
Visual portfolio: https://fahad0samara.github.io/SyriaFromSpace/

#EarthObservation #RemoteSensing #GIS #Python #Syria #OpenData #Climate
"""
(ROOT/'docs/LINKEDIN_LAUNCH.md').write_text(post,encoding='utf-8')
print('FINAL_DOCS_UPDATED',len(df),'seasons')
print(post)
