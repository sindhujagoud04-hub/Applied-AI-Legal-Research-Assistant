from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable
)

source = Path("reports/technical_report.md")
output = Path("reports/technical_report.pdf")

text = source.read_text(encoding="utf-8")
styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle", parent=styles["Title"],
    fontName="Helvetica-Bold", fontSize=15,
    leading=17, alignment=TA_CENTER, spaceAfter=5
))
styles.add(ParagraphStyle(
    name="ReportH2", parent=styles["Heading2"],
    fontName="Helvetica-Bold", fontSize=10,
    leading=12, spaceBefore=6, spaceAfter=3,
    textColor=colors.HexColor("#17365D")
))
styles.add(ParagraphStyle(
    name="ReportBody", parent=styles["BodyText"],
    fontName="Helvetica", fontSize=8.1,
    leading=9.6, spaceAfter=3
))
styles.add(ParagraphStyle(
    name="ReportBullet", parent=styles["BodyText"],
    fontName="Helvetica", fontSize=7.9,
    leading=9.2, leftIndent=10, firstLineIndent=-7,
    spaceAfter=1.5
))

def escape_text(value):
    value = value.replace("&", "&amp;")
    value = value.replace("<", "&lt;").replace(">", "&gt;")
    value = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"`(.*?)`", r"<font name='Courier'>\1</font>", value)
    return value

story = []
for raw in text.splitlines():
    line = raw.strip()
    if not line:
        story.append(Spacer(1, 2))
    elif line.startswith("# "):
        story.append(Paragraph(escape_text(line[2:]), styles["ReportTitle"]))
        story.append(HRFlowable(width="100%", thickness=0.7, color=colors.grey))
    elif line.startswith("## "):
        story.append(Paragraph(escape_text(line[3:]), styles["ReportH2"]))
    elif line.startswith("- "):
        story.append(Paragraph("&#8226; " + escape_text(line[2:]), styles["ReportBullet"]))
    else:
        story.append(Paragraph(escape_text(line), styles["ReportBody"]))

def page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.grey)
    canvas.drawString(18 * mm, 10 * mm, "Applied AI Internship — Technical Report")
    canvas.drawRightString(192 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(
    str(output), pagesize=A4,
    rightMargin=15 * mm, leftMargin=15 * mm,
    topMargin=12 * mm, bottomMargin=16 * mm,
    title="Legal AI Research Assistant - Technical Report"
)
doc.build(story, onFirstPage=page_number, onLaterPages=page_number)

from pypdf import PdfReader
pages = len(PdfReader(str(output)).pages)
print(f"PDF created: {output}")
print(f"Page count: {pages}")
print(f"File size: {output.stat().st_size:,} bytes")
if pages > 2:
    raise SystemExit("WARNING: Report exceeds the two-page requirement.")
