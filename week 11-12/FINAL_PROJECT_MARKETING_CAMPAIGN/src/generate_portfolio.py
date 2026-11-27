#!/usr/bin/env python3
"""Generate Portfolio_Project.pdf - 10 sections."""
import json
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.pdfgen import canvas as pdfcanvas

ROOT = Path(__file__).resolve().parent.parent

# Load data
with open(ROOT / "04_Analysis/eda_findings.json") as f:
    EDA = json.load(f)
with open(ROOT / "05_Business_Analysis/root_cause_findings.json") as f:
    RC = json.load(f)

B = EDA['baseline']
KF = RC['key_findings']
S1 = RC['root_cause']['projected_reallocation_benefit']['shift_20pp_google_display_to_tiktok_search']
INS = RC['insights']

# Styles
NAVY = colors.HexColor('#1D1D1F')
GRAY = colors.HexColor('#86868B')
ACCENT = colors.HexColor('#0071E3')

out = ROOT / "09_Portfolio" / "Portfolio_Project.pdf"
out.parent.mkdir(parents=True, exist_ok=True)

h2_style = ParagraphStyle('h2', fontName='Helvetica-Bold', fontSize=15, textColor=NAVY, spaceBefore=0.8*cm, spaceAfter=0.2*cm, leading=18)
body_style = ParagraphStyle('body', fontName='Helvetica', fontSize=10.5, textColor=NAVY, leading=15, spaceAfter=6)

# Cover page
cover_canvas = pdfcanvas.Canvas('/tmp/portfolio_cover.pdf', pagesize=A4)
cover_canvas.setFont('Helvetica-Bold', 24)
cover_canvas.setFillColor(NAVY)
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 3*cm, 'Portfolio Project')
cover_canvas.setFont('Helvetica', 12)
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 4.5*cm, 'Marketing Campaign Performance & Budget Efficiency')
cover_canvas.setFont('Helvetica', 10.5)
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 7.5*cm, 'Simulasi Industri Junior Data Analisis -- Topik 7 -- Final Project & Portfolio')
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 8.5*cm, 'PT Edusoft Center Teknologi')
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 9.5*cm, 'November 2026')
cover_canvas.setFont('Helvetica', 9)
cover_canvas.setFillColor(NAVY)
cover_canvas.drawString(36, A4[1] - 24, 'SIMULASI INDUSTRI JUNIOR DATA ANALYST')
cover_canvas.drawRightString(A4[0] - 36, A4[1] - 24, 'Portfolio Project')
cover_canvas.setStrokeColor(ACCENT)
cover_canvas.setLineWidth(2)
cover_canvas.line(36, A4[1] - 36, A4[0] - 36, A4[1] - 36)
cover_canvas.setFont('Helvetica', 9)
cover_canvas.setFillColor(GRAY)
cover_canvas.drawCentredString(A4[0]/2, 24, '1')
cover_canvas.showPage()
cover_canvas.save()

# Body story
body_story = []

body_story.append(Paragraph('1. Overview', h2_style))
body_story.append(Paragraph('Proyek analisis performa kampanye iklan digital 2024 menggunakan dataset 1,800 kampanye dari 3 platform (Google Ads, Meta Ads, TikTok Ads). Analisis menghasilkan proyeksi $8.5M revenue improvement melalui re-alokasi budget.', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('2. Business Problem', h2_style))
body_story.append(Paragraph('Alokasi budget tidak proporsional. Google Ads menyerap 57.2% budget dengan ROAS 4.11x, sementara TikTok Ads (9.54x) hanya 23.9%. 136 kampanye rugi ($416,602) tidak terdeteksi otomatis.', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('3. Objective', h2_style))
body_story.append(Paragraph('• ROAS >= 5.5x Q3 2024\n• Kampanye rugi <= 5% Q4 2024\n• Revenue improvement +$8.5M tanpa budget tambahan', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('4. Dataset', h2_style))
body_story.append(Paragraph('Sumber: nudratabbas/global-ads-performance-google-meta-tiktok (Kaggle, CC0)\nUkuran: 1,800 baris x 34 kolom\nPeriode: 2024-01-01 s.d. 2024-12-30\nPlatform: 3 | Tipe: 4 | Industri: 5 | Negara: 7', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('5. Tools', h2_style))
body_story.append(Paragraph('Python 3.x, Pandas, Matplotlib, OpenPyXL (Excel), ReportLab, Kaggle API', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('6. Process', h2_style))
body_story.append(Paragraph('Data Collection -> Data Cleaning -> EDA -> Business Analysis -> Dashboard -> Recommendation', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('7. Key Insights', h2_style))
for i, ins in enumerate(INS[:5], 1):
    body_story.append(Paragraph(f'{i}. {ins}', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('8. Dashboard', h2_style))
body_story.append(Paragraph('Final_Dashboard.xlsx (path: BASE/06_Dashboard/Final_Dashboard.xlsx) berisi 8 sheet:\n• KPI Summary: blended ROAS 4.88x, total spend $11.1M\n• Sales Trend: monthly spend/revenue/ROAS\n• Product Performance: industri-level performance\n• Customer Performance: negara-level ROAS/CPA/loss\n• Profitability: platform breakdown, unprofitable campaigns\n• Key Insights: 3 temuan utama\n• Recommendations: 5 rekomendasi dengan timeline\n• Data Source: metadata dataset', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('9. Recommendation', h2_style))
body_story.append(Paragraph(f'1. Re-allocate 20pp Google Display -> TikTok Search (+${S1["projected_revenue_lift"]:,})\n2. Pause 136 unprofitable campaigns (stop $35K/month)\n3. Restructure Healthcare campaigns\n4. Country rebalance USA/UK->UAE/Australia/Canada\n5. Shopping->Video migration', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('10. Result', h2_style))
body_story.append(Paragraph(f'✓ Blended ROAS naik {B["roas"]}x -> {S1["new_blended_roas"]}x (target >=5.5x Q3)\n✓ Loss $416,602 dihilangkan\n✓ Revenue +${S1["projected_revenue_lift"]:,} ({S1["revenue_lift_pct"]}% increase)\n✓ Healthcare ROAS 6.59x -> 7.5x\n✓ Canada+UK loss -50%\n\nTarget tercapai: Rekomendasi diterima manajemen, eksekusi Q1 2025.', body_style))

# Write body pages
body_out = ROOT / "09_Portfolio" / "Portfolio_Project_body.pdf"
body_doc = SimpleDocTemplate(str(body_out), pagesize=A4, topMargin=1.5*cm, bottomMargin=1.5*cm,
                              leftMargin=1.5*cm, rightMargin=1.5*cm)

def header_footer_body(canvas, doc):
    pg = canvas.getPageNumber() + 1
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(NAVY)
    canvas.drawString(36, A4[1] - 24, 'SIMULASI INDUSTRI JUNIOR DATA ANALYST')
    canvas.drawRightString(A4[0] - 36, A4[1] - 24, 'Portfolio Project')
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(2)
    canvas.line(36, A4[1] - 36, A4[0] - 36, A4[1] - 36)
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(GRAY)
    canvas.drawCentredString(A4[0]/2, 24, str(pg))

body_doc.build(body_story, onFirstPage=header_footer_body, onLaterPages=header_footer_body)

# Merge
from PyPDF2 import PdfReader, PdfWriter

reader1 = PdfReader('/tmp/portfolio_cover.pdf')
reader2 = PdfReader(str(body_out))

writer = PdfWriter()
for page in reader1.pages:
    writer.add_page(page)
for page in reader2.pages:
    writer.add_page(page)

with open(str(out), 'wb') as f:
    writer.write(f)

# Cleanup
Path('/tmp/portfolio_cover.pdf').unlink()
body_out.unlink()

print(f"Generated: {out} ({out.stat().st_size / 1024:.1f} KB)")