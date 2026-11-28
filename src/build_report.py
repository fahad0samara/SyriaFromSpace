"""Build the Syria Green Watch reproducible field report."""
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
)

ROOT = Path(__file__).resolve().parents[1]
metrics_path = ROOT / "outputs/reports/national_winter_metrics.csv"
if not metrics_path.exists():
    raise SystemExit("National metrics not ready")
df = pd.read_csv(metrics_path)
out = ROOT / "outputs/reports/Syria_Green_Watch_Report.pdf"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Hero", parent=styles["Title"], fontName="Helvetica-Bold",
                          fontSize=28, leading=32, textColor=colors.HexColor("#173D2B"), spaceAfter=10))
styles.add(ParagraphStyle(name="Sub", parent=styles["Normal"], fontSize=12, leading=18,
                          textColor=colors.HexColor("#5A6A60"), spaceAfter=14))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], textColor=colors.HexColor("#286344"),
                          spaceBefore=12, spaceAfter=6))
styles.add(ParagraphStyle(name="Meta", parent=styles["Normal"], fontSize=8,
                          textColor=colors.HexColor("#718176"), spaceAfter=6))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontSize=9.5,
                          leading=14, spaceAfter=7))

doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=1.7*cm, leftMargin=1.7*cm,
                        topMargin=1.6*cm, bottomMargin=1.6*cm,
                        title="Syria Green Watch - Field Report")
story = [
    Paragraph("SYRIA GREEN WATCH", styles["Hero"]),
    Paragraph("An open satellite record of winter vegetation and rainfall across Syria", styles["Sub"]),
    Paragraph("SYRIA FROM SPACE | FIELD REPORT 01 | WINTER 2001-2025", styles["Meta"]),
    Spacer(1, 10),
    Paragraph("Executive summary", styles["H2x"]),
]
if len(df):
    last = df.iloc[-1]
    story.append(Paragraph(
        f"This report presents {len(df)} winter seasons of MODIS Terra vegetation-index composites "
        "and CHIRPS v3 rainfall context. The primary vegetation indicator is seasonal median NDVI "
        "after conservative pixel-level quality screening. Rainfall is the October-April sum from "
        "monthly CHIRPS v3 grids. The two products are compared descriptively; the analysis does not "
        "infer causation.", styles["Bodyx"]))
    story.append(Paragraph(
        f"The latest winter in the processed record is {last.season}. Its national mean NDVI is "
        f"{last.ndvi_mean:.3f}. The valid-pixel share within the processing mask is "
        f"{last.valid_pixel_pct:.1f}%. The area-weighted CHIRPS October-April mean is "
        f"{last.chirps_mean_oct_apr_mm:.1f} mm where all seven monthly layers are valid.",
        styles["Bodyx"]))

story.append(Paragraph("National seasonal indicators", styles["H2x"]))
data = [["Winter", "Mean NDVI", "Valid-pixel share", "CHIRPS Oct-Apr (mm)"]]
for _, row in df.iterrows():
    rainfall = "NA" if pd.isna(row.get("chirps_mean_oct_apr_mm")) else f"{row.chirps_mean_oct_apr_mm:.1f}"
    data.append([str(row.season), f"{row.ndvi_mean:.3f}", f"{row.valid_pixel_pct:.1f}%", rainfall])

table = Table(data, repeatRows=1, colWidths=[3.0*cm, 2.6*cm, 3.6*cm, 4.8*cm])
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173D2B")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#D8E2D8")),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5EF")]),
    ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
]))
story.append(table)

atlas = ROOT / "outputs/figures/syria_green_watch_atlas.png"
if atlas.exists():
    story += [PageBreak(), Paragraph("Spatial atlas", styles["H2x"]),
              Image(str(atlas), width=17.6*cm, height=11.1*cm)]
rainfig = ROOT / "outputs/figures/syria_chirps_anomaly_2024_2025.png"
if rainfig.exists():
    story += [PageBreak(), Paragraph("Rainfall context and anomaly", styles["H2x"]),
              Image(str(rainfig), width=17.6*cm, height=9.5*cm)]

story += [
    PageBreak(), Paragraph("Data and methods", styles["H2x"]),
    Paragraph("<b>Vegetation:</b> MODIS Terra MOD13Q1.061, 16-day 250 m nominal NDVI. "
              "The product scale factor is 0.0001. The conservative DetailedQA mask retains "
              "VI quality class 0 and land/coast classes, and excludes snow/ice and shadow flags. "
              "Valid observations are composited as pixel-wise October-April medians. A per-pixel "
              "valid-observation count is retained. Per-pixel ordinary least-squares NDVI slopes "
              "are estimated across the 2001-2025 seasonal record where at least 12 winters are valid.",
              styles["Bodyx"]),
    Paragraph("<b>Rainfall:</b> CHIRPS v3 monthly global grids at 0.05-degree resolution. "
              "The October-April seasonal total is the sum of seven monthly precipitation grids. "
              "National summary values use cells with all seven months available and cosine-of-latitude "
              "area weights.", styles["Bodyx"]),
    Paragraph("<b>Area of interest:</b> generalized Natural Earth 1:10m country boundary. "
              "It is appropriate for exploratory country-scale clipping but not legal, cadastral, "
              "or fine-scale boundary use.", styles["Bodyx"]),
    Paragraph("Interpretation and limitations", styles["H2x"]),
    Paragraph("NDVI is a spectral indicator and is not a direct measure of crop yield, biomass, "
              "soil moisture, or land degradation. Soil background, crop calendars, irrigation, terrain, "
              "phenology, and land-cover change can influence its signal. CHIRPS is a blended gridded "
              "precipitation product and does not replace local gauges. MODIS and CHIRPS have different "
              "spatial resolutions and should not be interpreted as pixel-matched measurements. "
              "The valid-pixel share describes valid pixels within the processing mask; it is not the "
              "percentage of Syria geographically covered. Correlation is descriptive and does not "
              "establish causality.", styles["Bodyx"]),
    Paragraph("Data references", styles["H2x"]),
    Paragraph("Didan, K. (2021). MODIS/Terra Vegetation Indices 16-Day L3 Global 250m SIN Grid V061. "
              "NASA LP DAAC. https://doi.org/10.5067/MODIS/MOD13Q1.061", styles["Bodyx"]),
    Paragraph("Funk, C., Peterson, P., Harrison, L., et al. (2026). The Climate Hazards Center "
              "Infrared Precipitation with Stations, Version 3. Scientific Data, 13, 718. "
              "https://doi.org/10.1038/s41597-026-07096-4", styles["Bodyx"]),
    Paragraph("Project code, acquisition scripts, data inventory and QA notes are maintained in the "
              "SYRIA FROM SPACE repository. Raw and processed raster files are excluded from the source "
              "repository; they can be rebuilt using the documented workflows.", styles["Bodyx"]),
]


def footer(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#718176"))
    canvas.drawString(1.7*cm, 0.9*cm, "SYRIA FROM SPACE | SYRIA GREEN WATCH")
    canvas.drawRightString(A4[0] - 1.7*cm, 0.9*cm, f"Page {document.page}")
    canvas.restoreState()


doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("PDF_CREATED", out, "bytes", out.stat().st_size)
