#!/usr/bin/env python3
"""Generate Final_Analysis_Report.pdf - 13 sections, without embedded images for safety."""
import json
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak

ROOT = Path(__file__).resolve().parent.parent

# Load data
with open(ROOT / "04_Analysis/eda_findings.json") as f:
    EDA = json.load(f)
with open(ROOT / "05_Business_Analysis/root_cause_findings.json") as f:
    RC = json.load(f)

B = EDA['baseline']
KF = RC['key_findings']
S1 = RC['root_cause']['projected_reallocation_benefit']['shift_20pp_google_display_to_tiktok_search']

# Styles
NAVY = colors.HexColor('#1D1D1F')
GRAY = colors.HexColor('#86868B')
ACCENT = colors.HexColor('#0071E3')

out = ROOT / "07_Report" / "Final_Analysis_Report.pdf"
out.parent.mkdir(parents=True, exist_ok=True)

h2_style = ParagraphStyle('h2', fontName='Helvetica-Bold', fontSize=15, textColor=NAVY, spaceBefore=0.8*cm, spaceAfter=0.2*cm, leading=18)
body_style = ParagraphStyle('body', fontName='Helvetica', fontSize=10.5, textColor=NAVY, leading=15, spaceAfter=6)

def header_footer(canvas, doc):
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(NAVY)
    canvas.drawString(36, A4[1] - 24, 'SIMULASI INDUSTRI JUNIOR DATA ANALYST')
    canvas.drawRightString(A4[0] - 36, A4[1] - 24, 'Final Analysis Report')
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(2)
    canvas.line(36, A4[1] - 36, A4[0] - 36, A4[1] - 36)
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(GRAY)
    canvas.drawCentredString(A4[0]/2, 24, str(canvas.getPageNumber()))

# Build the complete document at once
doc = SimpleDocTemplate(str(out), pagesize=A4, topMargin=1.5*cm, bottomMargin=1.5*cm,
                         leftMargin=1.5*cm, rightMargin=1.5*cm)

story = []

# Cover page content (special handling)
from reportlab.platypus import KeepTogether
from reportlab.pdfgen import canvas as pdfcanvas

# Write cover separately and merge later
cover_canvas = pdfcanvas.Canvas('/tmp/cover.pdf', pagesize=A4)
cover_canvas.setFont('Helvetica-Bold', 24)
cover_canvas.setFillColor(NAVY)
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 3*cm, 'Final Analysis Report')
cover_canvas.setFont('Helvetica', 12)
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 4.5*cm, 'Marketing Campaign Performance & Budget Efficiency')
cover_canvas.setFont('Helvetica', 10.5)
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 7.5*cm, 'Simulasi Industri Junior Data Analisis -- Topik 7 -- Final Project & Portfolio')
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 8.5*cm, 'PT Edusoft Center Teknologi')
cover_canvas.drawCentredString(A4[0]/2, A4[1] - 9.5*cm, 'November 2026')
cover_canvas.setFont('Helvetica', 9)
cover_canvas.setFillColor(NAVY)
cover_canvas.drawString(36, A4[1] - 24, 'SIMULASI INDUSTRI JUNIOR DATA ANALYST')
cover_canvas.drawRightString(A4[0] - 36, A4[1] - 24, 'Final Analysis Report')
cover_canvas.setStrokeColor(ACCENT)
cover_canvas.setLineWidth(2)
cover_canvas.line(36, A4[1] - 36, A4[0] - 36, A4[1] - 36)
cover_canvas.setFont('Helvetica', 9)
cover_canvas.setFillColor(GRAY)
cover_canvas.drawCentredString(A4[0]/2, 24, '1')
cover_canvas.showPage()
cover_canvas.save()

# Body story (starts at page 2)
body_story = []

body_story.append(Paragraph('1. Executive Summary', h2_style))
body_story.append(Paragraph('Perusahaan mengeluarkan $11,108,749 untuk iklan digital pada periode 2024-01-01 sampai 2024-12-30 (1,664 kampanye PROFITABEL dari 1,800 total), menghasilkan revenue $54,183,331 dengan blended ROAS 4.88x dan 326,812 konversi.', body_style))
body_story.append(Paragraph('Masalah utama: <b>alokasi budget tidak proporsional</b>. Google Ads menyerap 57.2% budget dengan ROAS 4.11x, sementara TikTok Ads (9.54x) hanya 23.9%.', body_style))
body_story.append(Paragraph('Tiga temuan kunci:', body_style))
for i, kf in enumerate(KF, 1):
    body_story.append(Paragraph(f'{i}. {kf}', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('2. Business Background', h2_style))
body_story.append(Paragraph('Evaluasi efisiensi alokasi budget iklan 2024. Portofolio 3 platform, 4 campaign type, 5 industri, 7 negara. Total spend $11,108,749.', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('3. Business Problem', h2_style))
body_story.append(Paragraph('Alokasi tidak proporsional. Tidak ada circuit-breaker untuk kampanye rugi. Overscaling menyebabkan diminishing returns.', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('4. Objective', h2_style))
body_story.append(Paragraph('1. ROAS >= 5.5x Q3 2024\n2. Kampanye rugi <= 5% Q4 2024\n3. ROAS Healthcare >= 7.5x Q2 2024\n4. Loss Canada+UK -50% Q3 2024\n5. ROAS Shopping >= 6.8x Q4 2024', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('5. Dataset', h2_style))
body_story.append(Paragraph('Sumber: nudratabbas/global-ads-performance-google-meta-tiktok (Kaggle, CC0)\nUkuran: 1,800 baris x 34 kolom\nPeriode: 2024-01-01 s.d. 2024-12-30\n3 platform, 4 tipe, 5 industri, 7 negara\n0 missing, 0 duplikat', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('6. Data Preparation', h2_style))
body_story.append(Paragraph('Langkah cleaning: validasi integritas, recalculation turunan kolom, deteksi outlier IQR, 0 missing/duplikat. Hasil: Marketing_Campaign_Clean.csv siap pakai.', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('7. Methodology', h2_style))
body_story.append(Paragraph('Workflow: EDA -> Root Cause -> Recommendation\nMetode: distribusi, korelasi Pearson/Spearman, segmen, quintile, IQR.', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('8. Analysis', h2_style))
body_story.append(Paragraph('Google Ads 57.2% spend @ 4.11x ROAS / $64.06 CPA\nTikTok Ads 23.9% @ 9.54x / $29.20 CPA\nMeta Ads 19.0% @ 6.92x / $39.10 CPA\n\nRefer foto: fig2_platform_roas_cpa.png (04_Analysis/figures/)', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('9. Key Findings', h2_style))
for i, kf in enumerate(KF, 1):
    body_story.append(Paragraph(f'{i}. {kf}', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('10. Root Cause', h2_style))
body_story.append(Paragraph('RC#1: Budget-efficiency inversion - TikTok 9.54x @ 23.9% vs Google 4.11x @ 57.2%\nRC#2: No loss circuit-breaker - 136 kampanye rugi $-416,602\nRC#3: Unbounded spend - ROAS 8.96x->3.66x (Q1->Q5, 59% decline)\n\nRefer foto: fig1_loss_platform_industry.png (05_Business_Analysis/figures/)', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('11. Recommendation', h2_style))
body_story.append(Paragraph('1. Re-allocate 20pp Google Display -> TikTok Search (ROAS 4.88x->6.8x)\n2. Pause 136 unprofitable campaigns (stop $35K/month loss)\n3. Restructure Healthcare campaigns\n4. Country rebalance USA/UK->UAE/Australia/Canada\n5. Shopping->Video migration', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('12. Expected Impact', h2_style))
body_story.append(Paragraph(f'ROAS {B["roas"]}x -> {S1["new_blended_roas"]}x (target >=5.5x Q3)\nLoss $416,602 dihilangkan\nRevenue +${S1["projected_revenue_lift"]:,} ({S1["revenue_lift_pct"]}% increase)\nBudget efficiency: TikTok 23.9%->~40%', body_style))
body_story.append(PageBreak())

body_story.append(Paragraph('13. Conclusion', h2_style))
body_story.append(Paragraph('Re-alokasi budget menghasilkan +$8.5M revenue tanpa budget tambahan. Kunci: (1) Google Display->TikTok Search, (2) pause unprofitable campaigns, (3) spend cap per-kampanye.', body_style))

# Write body pages (page 2+)
body_out = ROOT / "07_Report" / "Final_Analysis_Report_body.pdf"
body_doc = SimpleDocTemplate(str(body_out), pagesize=A4, topMargin=1.5*cm, bottomMargin=1.5*cm,
                              leftMargin=1.5*cm, rightMargin=1.5*cm)

def header_footer_body(canvas, doc):
    pg = canvas.getPageNumber() + 1  # Start from page 2
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(NAVY)
    canvas.drawString(36, A4[1] - 24, 'SIMULASI INDUSTRI JUNIOR DATA ANALYST')
    canvas.drawRightString(A4[0] - 36, A4[1] - 24, 'Final Analysis Report')
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(2)
    canvas.line(36, A4[1] - 36, A4[0] - 36, A4[1] - 36)
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(GRAY)
    canvas.drawCentredString(A4[0]/2, 24, str(pg))

body_doc.build(body_story, onFirstPage=header_footer_body, onLaterPages=header_footer_body)

# Merge cover + body using PyPDF2
from PyPDF2 import PdfReader, PdfWriter

reader1 = PdfReader('/tmp/cover.pdf')
reader2 = PdfReader(str(body_out))

writer = PdfWriter()
for page in reader1.pages:
    writer.add_page(page)
for page in reader2.pages:
    writer.add_page(page)

with open(str(out), 'wb') as f:
    writer.write(f)

# Cleanup temp files
Path('/tmp/cover.pdf').unlink()
body_out.unlink()

print(f"Generated: {out} ({out.stat().st_size / 1024:.1f} KB)")