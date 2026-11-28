"""Build a print-ready Syria Climate Atlas from verified project outputs."""
from pathlib import Path
from datetime import date
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle,
    KeepTogether
)
from PIL import Image as PILImage
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "atlas"
OUT.mkdir(parents=True, exist_ok=True)
PDF = OUT / "Syria_Climate_Atlas_2001-2025.pdf"
ASSETS = ROOT / "web" / "assets"
FIG = ROOT / "outputs" / "figures"
MONTH = FIG / "monthly_climate_vegetation"
LST = FIG / "modis_lst"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=29, leading=34, alignment=TA_CENTER, textColor=colors.HexColor("#163A32"), spaceAfter=9))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontSize=14, leading=20,
    alignment=TA_CENTER, textColor=colors.HexColor("#52645D")))
styles.add(ParagraphStyle(name="Section", parent=styles["Heading1"], fontSize=21, leading=25,
    textColor=colors.HexColor("#163A32"), spaceAfter=8))
styles.add(ParagraphStyle(name="Sub", parent=styles["Heading2"], fontSize=13, leading=16,
    textColor=colors.HexColor("#315C50"), spaceBefore=6, spaceAfter=5))
styles.add(ParagraphStyle(name="Body2", parent=styles["BodyText"], fontSize=9.2, leading=13,
    spaceAfter=6, textColor=colors.HexColor("#26332F")))
styles.add(ParagraphStyle(name="Small2", parent=styles["BodyText"], fontSize=7.6, leading=10,
    textColor=colors.HexColor("#596761"), spaceAfter=4))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontSize=9, leading=13,
    borderColor=colors.HexColor("#D5E0DA"), borderWidth=0.7, borderPadding=7,
    backColor=colors.HexColor("#F4F7F5"), spaceBefore=5, spaceAfter=8))
styles.add(ParagraphStyle(name="TableHead2", parent=styles["BodyText"], fontSize=8, leading=10,
    textColor=colors.white, alignment=TA_LEFT))
styles.add(ParagraphStyle(name="TableCell2", parent=styles["BodyText"], fontSize=7.6, leading=9.5))

story = []
def p(txt, style="Body2"): story.append(Paragraph(txt, styles[style]))
def heading(txt): p(txt, "Section")
def para(txt): p(txt, "Body2")
def note(txt): p(txt, "Callout")
def img(path, width=255*mm, height=155*mm):
    path = Path(path)
    if not path.exists():
        para(f"<b>Figure unavailable:</b> {path.name}")
        return
    with PILImage.open(path) as im:
        iw, ih = im.size
    scale = min(width/iw, height/ih)
    story.append(Image(str(path), width=iw*scale, height=ih*scale, hAlign="CENTER"))
    story.append(Spacer(1, 3*mm))
def caption(txt): p(txt, "Small2")
def page(): story.append(PageBreak())

# Cover
story.append(Spacer(1, 12*mm))
p("SYRIA CLIMATE ATLAS", "CoverTitle")
p("Satellite observations of vegetation, precipitation and land-surface temperature", "CoverSub")
story.append(Spacer(1, 12*mm))
p("2001–2025 | Governorate-scale synthesis | Open Earth observation", "CoverSub")
story.append(Spacer(1, 18*mm))
cover_fig = MONTH / "map_mean_winter_ndvi.png"
if cover_fig.exists(): img(cover_fig, 210*mm, 48*mm)
story.append(Spacer(1, 2*mm))
p("<b>Syria From Space — An Open Earth Observation Initiative</b>", "CoverSub")
p("Research atlas • Version 1.0 • 28 November 2026", "Small2")
page()

# How to read
heading("About this atlas")
para("This atlas brings together previously quality-checked national and governorate analyses from the Syria From Space project. It describes observed spatial and temporal patterns; it is not a calibrated hydrological model, an operational drought warning, or a causal attribution study.")
para("<b>Study period.</b> Winter vegetation and precipitation summaries cover 24 winters from 2001–02 through 2024–25. Governorate climate/vegetation monthly series cover October 2001–April 2025. MODIS land-surface temperature (LST) composites span 2001–2025.")
para("<b>Spatial framework.</b> Governorate maps use HDX/OCHA Syria COD-AB v02 ADM1 boundaries (14 governorates), treated strictly as analytical reference geography. They are not a legal boundary determination or an assertion of current administrative control.")
para("<b>Core observations.</b> MODIS Terra MOD13Q1.061 NDVI; CHIRPS v3 precipitation; MODIS Terra MOD11A2.061 8-day daytime/nighttime LST. WorldCover 2021 is used only as a static land-cover reference in stratified analyses.")
note("Interpretation rule: NDVI is a spectral vegetation index, not crop yield. CHIRPS is gridded precipitation, not a local rain-gauge measurement. MODIS LST is surface skin temperature, not 2-m air temperature.")
heading("At a glance")
data = [
    ["Dimension", "Coverage / design"],
    ["Geography", "Syria; 14 governorates; COD-AB v02 ADM1"],
    ["Winter series", "24 winters, 2001–02 to 2024–25"],
    ["Monthly series", "168 calendar months, Oct 2001–Apr 2025"],
    ["LST composite series", "648 nominal 8-day dates; one date missing in both tiles"],
    ["Analysis approach", "Descriptive summaries, OLS and Theil–Sen slopes, within-governorate correlations"],
    ["Inference", "No p-values or causal claims in this atlas"],
]
tbl = Table([[Paragraph(str(c), styles["TableHead2"] if i==0 else styles["TableCell2"]) for c in row] for i,row in enumerate(data)],
            colWidths=[42*mm, 205*mm], repeatRows=1)
tbl.setStyle(TableStyle([
    ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#234D42")),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F1F5F2")]),
    ("GRID",(0,0),(-1,-1),0.35,colors.HexColor("#D5DFDA")),
    ("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),6),
    ("RIGHTPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),5),
    ("BOTTOMPADDING",(0,0),(-1,-1),5)]))
story.append(tbl)
page()

# NDVI
heading("Winter vegetation: spatial pattern")
para("The governorate winter NDVI series summarises October–April vegetation conditions from MODIS Terra MOD13Q1.061. The mapped long-term mean provides a spatial reference, while governorate and seasonal time series show that conditions vary substantially between winters and across the country.")
img(MONTH / "map_mean_winter_ndvi.png", 245*mm, 110*mm)
caption("Figure 1. Mean winter NDVI by governorate / mapped project output. NDVI is unitless; higher values generally indicate greater photosynthetic vegetation signal, subject to land cover, soil background and observation conditions.")
note("National winter NDVI peaked in 2018–19 (mean 0.285) and was lowest in 2007–08 (0.147). The 2024–25 national mean was 0.160. These are descriptive summaries of the analysed series.")
page()

# NDVI anomaly
heading("Recent vegetation anomaly")
para("Anomalies compare the latest winter with a historical reference distribution. A negative anomaly indicates a lower vegetation index than the reference; it does not by itself diagnose the cause.")
img(MONTH / "latest_winter_ndvi_anomaly.png", 245*mm, 65*mm)
caption("Figure 2. Latest winter NDVI anomaly map from the governorate monthly-climate/vegetation analysis. Refer to the accompanying dashboard for governorate-level values and definitions.")
img(MONTH / "governorate_winter_anomaly_heatmap.png", 250*mm, 65*mm)
caption("Figure 3. Governorate winter anomaly heatmap across the analysed seasons. Patterns are descriptive and should be interpreted with the season length and valid-observation coverage.")
page()

# rainfall
heading("Precipitation: spatial context and anomaly")
para("CHIRPS v3 provides gridded precipitation estimates. The winter analysis uses October–April precipitation; the monthly governorate dashboard reports mean monthly precipitation over those months, not an October–April total.")
img(MONTH / "map_mean_winter_precipitation.png", 245*mm, 48*mm)
caption("Figure 4. Mean winter precipitation spatial summary. Units and aggregation follow the source analysis; consult the data dictionary before comparing with seasonal totals.")
img(MONTH / "latest_winter_precipitation_anomaly.png", 245*mm, 48*mm)
caption("Figure 5. Latest winter precipitation anomaly map. An anomaly is relative to the analysis reference period and is not a direct measure of soil moisture or water availability.")
note("The 2024–25 October–April CHIRPS national estimate was 139.6 mm, the lowest in the 24-winter series. Gridded precipitation is not a substitute for in-basin gauge observations.")
page()

# Trends
heading("Governorate trends and robustness")
para("OLS and Theil–Sen estimates provide complementary descriptions of linear change. Agreement between methods increases confidence that the direction is not solely driven by sensitivity to extreme observations, but does not establish statistical significance.")
img(FIG / "syria_governorate_ndvi_trends.png", 250*mm, 48*mm)
caption("Figure 6. Governorate winter NDVI trend summary. Trend direction should be read alongside the robustness assessment.")
img(FIG / "syria_governorate_ndvi_rainfall_2024_2025.png", 250*mm, 48*mm)
caption("Figure 7. Latest winter governorate NDVI and precipitation comparison.")
note("All 14 governorates had positive OLS NDVI slopes, but Theil–Sen agreed in direction for only 10 of 14. Therefore, this atlas does not claim universal vegetation improvement.")
page()

# Monthly
heading("Monthly climate–vegetation response")
para("The monthly analysis contains 168 months from October 2001 to April 2025. MODIS 16-day NDVI composites were combined using per-pixel overlap-day weighting. Governorate lag correlations were calculated within winter seasons only; the analysis does not cross winter-season boundaries.")
img(MONTH / "governorate_winter_ndvi_timeseries.png", 250*mm, 65*mm)
caption("Figure 8. Governorate winter NDVI trajectories through time.")
img(MONTH / "rainfall_ndvi_lag_heatmap.png", 250*mm, 65*mm)
caption("Figure 9. Within-winter rainfall/NDVI lag-correlation summary. Correlation is descriptive and does not establish a causal vegetation response.")
page()

# LST spatial/trends
heading("Land-surface temperature: seasonal means and trends")
para("MODIS Terra MOD11A2.061 provides nominal 8-day, 1-km daytime and nighttime LST composites. Strict QA retains mandatory QA bits 00, data quality 00, emissivity error ≤01 and LST error ≤01. Values are converted from the product scale to degrees Celsius.")
img(LST / "lst_governorate_spatial_atlas.png", 250*mm, 65*mm)
caption("Figure 10. Governorate LST spatial atlas: 2024–25 strict-QA seasonal means and 2001–02 to 2024–25 Theil–Sen slopes. Trend estimates are descriptive; the 2022–23 incomplete season remains in the full-period fit.")
img(LST / "lst_theil_sen_trends_governorates.png", 250*mm, 65*mm)
caption("Figure 11. Governorate Theil–Sen LST trend estimates. Daytime slopes vary from approximately −0.22 to +0.71 °C/decade; nighttime slopes are approximately +0.50 to +0.92 °C/decade.")
page()

# QA
heading("LST observation quality: read before interpreting")
para("Strict-QA acceptance is calculated as pooled strict-QA retrieval observations divided by pooled valid LST retrieval observations across the composite series. It is not the unweighted mean of seasonal percentages. Detailed Review is a separate, more permissive sensitivity pathway and is not substituted into Strict-QA maps.")
img(LST / "lst_strict_qa_acceptance_maps.png", 245*mm, 105*mm)
caption("Figure 12. Pooled Strict-QA acceptance by governorate for daytime and nighttime LST.")
note("<b>Damascus warning.</b> Strict-QA acceptance averages approximately 4.1% for daytime and 4.2% for nighttime. Its mapped LST values and trends therefore require exceptional caution. Low acceptance is reported as a data-quality limitation; no cause is inferred.")
para("One nominal composite date, 2022-10-16, is missing for both MODIS tiles. This makes all 14 governorate records for winter 2022–23 incomplete. No interpolation or replacement was performed. Fourteen of 336 governorate-season LST summaries are flagged incomplete; 322 are complete.")
page()

# Associations
heading("LST associations with vegetation and precipitation")
para("The following correlations were calculated separately within each governorate across 24 winters. The reported mean coefficients are arithmetic averages of 14 governorate-specific correlations, not pooled national estimates.")
img(LST / "lst_climate_vegetation_correlation_maps.png", 245*mm, 105*mm)
caption("Figure 13. Governorate-level correlations between daytime/nighttime Strict-QA LST and winter NDVI / mean monthly precipitation.")
para("Daytime LST–NDVI correlations were negative in 13 of 14 governorates (mean Pearson r ≈ −0.255); daytime LST–precipitation was negative in 13 of 14 (mean r ≈ −0.224). Nighttime LST–NDVI was positive in all 14 (mean r ≈ +0.466); nighttime LST–precipitation was positive in 13 of 14 (mean r ≈ +0.164).")
note("These associations do not establish causality. Shared seasonality, land cover, elevation, terrain, irrigation, urbanisation, emissivity and clear-sky sampling may influence the observed patterns. Damascus' very low Strict-QA acceptance remains a major caveat.")
page()

# Sources and limitations
heading("Data sources, limitations and reproducibility")
para("<b>MODIS vegetation.</b> NASA Terra MOD13Q1.061, 16-day vegetation indices, DOI: 10.5067/MODIS/MOD13Q1.061.")
para("<b>MODIS land-surface temperature.</b> NASA Terra MOD11A2.061, nominal 8-day LST, DOI: 10.5067/MODIS/MOD11A2.061.")
para("<b>Precipitation.</b> CHIRPS v3 gridded precipitation. The product is a satellite/gauge blended estimate; it does not supply local gauge validation for every Syrian governorate.")
para("<b>Administrative reference.</b> HDX/OCHA COD-AB Syria v02 ADM1. Boundaries are analytical reference geography only.")
para("<b>Land cover.</b> ESA WorldCover 2021, used as a static land-cover reference; it is not a time-varying land-cover history.")
para("<b>Important data gaps.</b> No modern in-basin gauge network, discharge series, reservoir operations, local evapotranspiration observations or groundwater time series were available in the current project evidence base. Consequently, this atlas does not report calibrated runoff, streamflow, groundwater or reservoir-storage estimates.")
para("<b>Reproducibility.</b> Processing scripts, quality-control outputs, CSV tables and methodological notes are maintained in the SyriaFromSpace repository. Primary project pages provide interactive governorate exploration and downloadable tabular data.")
para("<b>Public project.</b> <link href='https://github.com/fahad0samara/SyriaFromSpace' color='#256B57'>GitHub repository</link> • <link href='https://fahad0samara.github.io/SyriaFromSpace/' color='#256B57'>Syria From Space portal</link> • <link href='https://fahad0samara.github.io/SyriaFromSpace/climate-intelligence.html' color='#256B57'>Climate Intelligence dashboard</link>.")
note("This is a descriptive Earth-observation atlas, not an official government product, forecast, water-accounting assessment, or legal administrative map. Interpret all patterns within the stated spatial, temporal and observation-quality limits.")

def footer(canvas, doc):
    canvas.saveState()
    w,h = landscape(A4)
    canvas.setStrokeColor(colors.HexColor("#D5DFDA"))
    canvas.line(17*mm, 13*mm, w-17*mm, 13*mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.HexColor("#64736C"))
    canvas.drawString(17*mm, 8*mm, "SYRIA FROM SPACE  |  SYRIA CLIMATE ATLAS  |  2001–2025")
    canvas.drawRightString(w-17*mm, 8*mm, f"{doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(str(PDF), pagesize=landscape(A4), rightMargin=17*mm,
    leftMargin=17*mm, topMargin=14*mm, bottomMargin=19*mm,
    title="Syria Climate Atlas 2001–2025",
    author="Fahad Samara | Syria From Space",
    subject="Satellite observations of vegetation, precipitation and land-surface temperature")
doc.build(story, onFirstPage=footer, onLaterPages=footer)

# A small HTML landing page for the atlas download and caveats
html = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Syria Climate Atlas 2001–2025 | Syria From Space</title><style>body{font:16px/1.6 system-ui,sans-serif;max-width:900px;margin:4rem auto;padding:0 1.2rem;color:#20312b}h1{color:#17483b}a{color:#176b53}.card{background:#f2f6f3;padding:1.2rem;border-radius:12px;margin:1rem 0}.muted{color:#596b63}</style></head><body><h1>Syria Climate Atlas</h1><p class="muted">Satellite observations of vegetation, precipitation and land-surface temperature · 2001–2025</p><div class="card"><h2>Download the scientific atlas</h2><p><a href="assets/atlas/Syria_Climate_Atlas_2001-2025.pdf">Download PDF atlas</a> · Landscape A4 · 13 thematic figures and methodological notes</p></div><h2>What it covers</h2><ul><li>24 winters of vegetation and precipitation</li><li>Governorate anomalies and trends</li><li>Monthly climate–vegetation relationships</li><li>MODIS daytime/nighttime land-surface temperature</li><li>Observation-quality maps and limitations</li></ul><div class="card"><b>Important:</b> MODIS LST is surface skin temperature, not air temperature. Winter 2022–23 is incomplete due one missing composite date. Damascus Strict-QA acceptance is exceptionally low. All findings are descriptive, not causal.</div><p><a href="climate-intelligence.html">Open interactive Climate Intelligence dashboard</a> · <a href="index.html">Project portal</a> · <a href="https://github.com/fahad0samara/SyriaFromSpace">Source repository</a></p></body></html>"""
(ROOT / "web" / "atlas.html").write_text(html, encoding="utf-8")
print(json.dumps({"pdf":str(PDF),"bytes":PDF.stat().st_size,"pages_expected":13,
                  "sha256":hashlib.sha256(PDF.read_bytes()).hexdigest(),
                  "html":str(ROOT/"web"/"atlas.html")}, indent=2))
