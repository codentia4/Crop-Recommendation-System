"""
pdf_report.py – Generates a styled PDF crop report using ReportLab.
Earthy theme: soil browns, moss greens, amber accents on cream background.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, HRFlowable, KeepTogether
)
import io

# ── Earthy palette ─────────────────────────────────────────────────────
SOIL      = colors.HexColor('#2e1f0f')
MOSS      = colors.HexColor('#3d5c35')
LEAF      = colors.HexColor('#5a7d4f')
SAGE      = colors.HexColor('#8aab7e')
STRAW     = colors.HexColor('#d6c394')
CREAM     = colors.HexColor('#f7f2e9')
PARCHMENT = colors.HexColor('#ede6d3')
BORDER    = colors.HexColor('#ddd5c0')
AMBER     = colors.HexColor('#c07a2a')
TEXT2     = colors.HexColor('#4a3520')
TEXT3     = colors.HexColor('#7a5e3e')
TEXT4     = colors.HexColor('#a08060')
WHITE     = colors.white
GREEN_BG  = colors.HexColor('#eef6ea')

W_PAGE, H_PAGE = A4
HEADER_H = 40 * mm
FOOTER_H = 12 * mm


def _page_decorator(farmer, date_str):
    """Canvas callback – draws header & footer on every page."""
    def decorator(canv, doc):
        canv.saveState()
        # Header bg
        canv.setFillColor(SOIL)
        canv.rect(0, H_PAGE - HEADER_H, W_PAGE, HEADER_H, fill=1, stroke=0)
        # Amber accent strip
        canv.setFillColor(AMBER)
        canv.rect(0, H_PAGE - HEADER_H - 2*mm, W_PAGE, 2*mm, fill=1, stroke=0)
        # Green right strip
        canv.setFillColor(MOSS)
        canv.rect(W_PAGE - 22*mm, H_PAGE - HEADER_H, 22*mm, HEADER_H, fill=1, stroke=0)
        # Title
        canv.setFillColor(WHITE)
        canv.setFont("Helvetica-Bold", 16)
        canv.drawString(20*mm, H_PAGE - 17*mm, "Crop Recommendation Report")
        canv.setFont("Helvetica", 9)
        canv.setFillColor(STRAW)
        canv.drawString(20*mm, H_PAGE - 26*mm, "CropSystem  —  ML-Powered Agricultural Platform")
        canv.setFont("Helvetica", 8)
        canv.setFillColor(colors.HexColor('#c8b898'))
        canv.drawString(20*mm, H_PAGE - 34*mm, f"Farmer: {farmer}   |   Date: {date_str}")
        # Right strip text
        canv.setFillColor(WHITE)
        canv.setFont("Helvetica-Bold", 8)
        canv.drawCentredString(W_PAGE - 11*mm, H_PAGE - 19*mm, "CROP")
        canv.drawCentredString(W_PAGE - 11*mm, H_PAGE - 28*mm, "REPORT")
        # Footer bg
        canv.setFillColor(PARCHMENT)
        canv.rect(0, 0, W_PAGE, FOOTER_H, fill=1, stroke=0)
        canv.setFillColor(BORDER)
        canv.rect(0, FOOTER_H, W_PAGE, 0.4*mm, fill=1, stroke=0)
        canv.setFillColor(TEXT4)
        canv.setFont("Helvetica", 7.5)
        canv.drawCentredString(
            W_PAGE / 2, 4.5*mm,
            "CropSystem  |  Powered by Random Forest Classifier  |  For Farmer Use Only"
        )
        canv.setFont("Helvetica", 7.5)
        canv.drawRightString(W_PAGE - 20*mm, 4.5*mm, f"Page {doc.page}")
        canv.restoreState()
    return decorator


def _s(name, **kw):
    return ParagraphStyle(name, **kw)

def _eyebrow(text):
    return Paragraph(text.upper(),
        _s('ey', fontSize=7.5, fontName='Helvetica-Bold', textColor=TEXT4, spaceAfter=3))

def _divider():
    return HRFlowable(width='100%', thickness=0.8, color=BORDER, spaceAfter=8, spaceBefore=2)

def _kv_table(rows):
    """Render a list of (key, value) pairs as a styled two-column table."""
    data = [
        [Paragraph(k, _s('k', fontSize=9, fontName='Helvetica-Bold', textColor=TEXT4)),
         Paragraph(v, _s('v', fontSize=10, fontName='Helvetica', textColor=SOIL))]
        for k, v in rows
    ]
    t = Table(data, colWidths=[45*mm, W_PAGE - 40*mm - 45*mm])
    t.setStyle(TableStyle([
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [CREAM, WHITE]),
        ('BOX',            (0,0), (-1,-1), 0.6, BORDER),
        ('LINEBELOW',      (0,0), (-1,-2), 0.4, BORDER),
        ('LEFTPADDING',    (0,0), (-1,-1), 10),
        ('RIGHTPADDING',   (0,0), (-1,-1), 10),
        ('TOPPADDING',     (0,0), (-1,-1), 7),
        ('BOTTOMPADDING',  (0,0), (-1,-1), 7),
        ('VALIGN',         (0,0), (-1,-1), 'MIDDLE'),
    ]))
    return t


def generate_pdf(farmer, username, location, crop, inputs, predicted_at):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=HEADER_H + 8*mm,
        bottomMargin=FOOTER_H + 8*mm,
        title="Crop Recommendation Report",
        author="CropSystem"
    )
    story = []
    crop_cap = crop.capitalize()

    # ── 1. Recommended crop highlight box ──────────────────────────────────
    box_data = [
        [Paragraph("RECOMMENDED CROP",
            _s('rl', fontSize=9, fontName='Helvetica-Bold', textColor=MOSS, alignment=TA_CENTER))],
        [Paragraph(crop_cap,
            _s('rv', fontSize=28, fontName='Helvetica-Bold', textColor=MOSS,
               alignment=TA_CENTER, leading=34))],
        [Paragraph("Based on your soil & climate inputs",
            _s('rs', fontSize=9, fontName='Helvetica', textColor=TEXT3, alignment=TA_CENTER))],
    ]
    box = Table(box_data, colWidths=[W_PAGE - 40*mm])
    box.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,-1), GREEN_BG),
        ('BOX',          (0,0), (-1,-1), 1.5, SAGE),
        ('LEFTPADDING',  (0,0), (-1,-1), 14),
        ('RIGHTPADDING', (0,0), (-1,-1), 14),
        ('TOPPADDING',   (0,0), (0,0),   14),
        ('TOPPADDING',   (0,1), (0,1),   6),
        ('BOTTOMPADDING',(0,2), (0,2),   14),
        ('ALIGN',        (0,0), (-1,-1), 'CENTER'),
    ]))
    story.append(box)
    story.append(Spacer(1, 9*mm))

    # ── 2. Farmer details ───────────────────────────────────────────────────
    story.append(_eyebrow("Farmer Details"))
    story.append(_divider())
    story.append(KeepTogether([_kv_table([
        ("Full Name",   farmer),
        ("Username",    username),
        ("Location",    location),
        ("Date & Time", predicted_at),
    ])]))
    story.append(Spacer(1, 8*mm))

    # ── 3. Soil & climate inputs ────────────────────────────────────────────
    story.append(_eyebrow("Soil & Climate Inputs"))
    story.append(_divider())

    labels = [
        ("Nitrogen (N)",   "mg/kg"),
        ("Phosphorus (P)", "mg/kg"),
        ("Potassium (K)",  "mg/kg"),
        ("Temperature",    "C"),
        ("Humidity",       "%"),
        ("pH Value",       ""),
        ("Rainfall",       "mm"),
    ]

    # Build a 4-column chip grid – each cell has label + value stacked
    chip_w = (W_PAGE - 40*mm) / 4
    chip_rows = []
    row = []
    for i, ((label, unit), val) in enumerate(zip(labels, inputs)):
        val_str = f"{val} {unit}".strip()
        cell_data = [
            [Paragraph(label, _s('cl', fontSize=8, fontName='Helvetica-Bold', textColor=TEXT4))],
            [Paragraph(val_str, _s('cv', fontSize=13, fontName='Helvetica-Bold', textColor=SOIL))],
        ]
        cell = Table(cell_data, colWidths=[chip_w - 6*mm])
        cell.setStyle(TableStyle([
            ('BACKGROUND',   (0,0), (-1,-1), PARCHMENT),
            ('BOX',          (0,0), (-1,-1), 0.5, BORDER),
            ('LEFTPADDING',  (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING',   (0,0), (-1,-1), 6),
            ('BOTTOMPADDING',(0,0), (-1,-1), 6),
        ]))
        row.append(cell)
        if len(row) == 4:
            chip_rows.append(row)
            row = []
    if row:
        while len(row) < 4:
            row.append(Paragraph("", _s('empty', fontSize=10)))
        chip_rows.append(row)

    grid = Table(chip_rows, colWidths=[chip_w]*4)
    grid.setStyle(TableStyle([
        ('LEFTPADDING',  (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING',   (0,0), (-1,-1), 3),
        ('BOTTOMPADDING',(0,0), (-1,-1), 3),
        ('VALIGN',       (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(KeepTogether([grid]))
    story.append(Spacer(1, 8*mm))

    # ── 4. Model info ───────────────────────────────────────────────────────
    story.append(_eyebrow("Model Information"))
    story.append(_divider())
    story.append(KeepTogether([_kv_table([
        ("Algorithm",   "Random Forest Classifier"),
        ("Training Set","Crop Recommendation Dataset (2200 records)"),
        ("Input Fields","N, P, K, Temperature, Humidity, pH, Rainfall"),
        ("Prediction",  crop_cap),
    ])]))
    story.append(Spacer(1, 10*mm))

    # ── 5. Footer note ──────────────────────────────────────────────────────
    story.append(Paragraph(
        "This report was automatically generated by CropSystem. "
        "Recommendations are based on statistical ML models and should be "
        "considered alongside local agronomic expertise.",
        _s('note', fontSize=8.5, fontName='Helvetica-Oblique',
           textColor=TEXT3, alignment=TA_CENTER, leading=13)
    ))

    doc.build(story,
              onFirstPage=_page_decorator(farmer, predicted_at),
              onLaterPages=_page_decorator(farmer, predicted_at))
    buf.seek(0)
    return buf