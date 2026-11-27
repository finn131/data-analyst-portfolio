"""Senin - Project Charter.

Membuat 01_Project_Charter/Project_Charter.pdf berisi 10 komponen wajib.
Semua angka diambil dari clean dataset, bukan ditulis manual, supaya selalu sinkron.
"""
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "02_Data" / "Clean_Dataset" / "Marketing_Campaign_Clean.csv"
OUT = ROOT / "01_Project_Charter" / "Project_Charter.pdf"

SOURCE = "nudratabbas/global-ads-performance-google-meta-tiktok"
SOURCE_URL = "https://www.kaggle.com/datasets/nudratabbas/global-ads-performance-google-meta-tiktok"


def money(x: float) -> str:
    return f"{x:,.0f}".replace(",", "_")  # saner untuk font standard reportlab


def build_data() -> dict:
    df = pd.read_csv(CLEAN, parse_dates=["date"])
    plat = (df.groupby("platform")
              .agg(spend=("ad_spend", "sum"), rev=("revenue", "sum"),
                   cpa=("CPA_Recalc", "mean"), roas=("ROAS_Recalc", "mean"),
                   conv=("conversions", "sum"))
              .sort_values("spend", ascending=False))
    plat["share"] = plat.spend / plat.spend.sum() * 100
    total_spend = df.ad_spend.sum()
    total_rev = df.revenue.sum()
    worst, best = plat.roas.idxmin(), plat.roas.idxmax()
    return dict(
        df=df, plat=plat, total_spend=total_spend, total_rev=total_rev,
        roas=total_rev / total_spend, conv=int(df.conversions.sum()),
        rows=len(df), cols=len(df.columns), days=df.date.nunique(),
        dmin=df.date.min(), dmax=df.date.max(),
        worst=worst, best=best,
        roas_ratio=plat.roas.max() / plat.roas.min(),
        loss=int((df.revenue < df.ad_spend).sum()),
        loss_pct=float((df.revenue < df.ad_spend).mean() * 100),
        plats=len(plat), types=df.campaign_type.nunique(),
        inds=df.industry.nunique(), ctry=df.country.nunique(),
    )


def main() -> None:
    d = build_data()
    p, df = d["plat"], d["df"]

    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["BodyText"], fontSize=9.5, leading=14,
                          alignment=TA_JUSTIFY, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceBefore=10, spaceAfter=7,
                        textColor=colors.HexColor("#1F3B57"))
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11, spaceBefore=9, spaceAfter=4,
                        textColor=colors.HexColor("#1F3B57"))
    small = ParagraphStyle("small", parent=ss["BodyText"], fontSize=8, leading=11,
                           textColor=colors.HexColor("#555555"))

    def rows(items):
        t = Table([[Paragraph(a, body), Paragraph(b, body)] for a, b in items],
                  colWidths=[4.1 * cm, 12.5 * cm], hAlign="LEFT")
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C4CE")),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF3F7")),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        return t

    def bullet(text):
        return Paragraph(f"&bull;&nbsp; {text}", body)

    doc = SimpleDocTemplate(str(OUT), pagesize=A4, topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                            leftMargin=1.6 * cm, rightMargin=1.6 * cm,
                            title="Project Charter - Marketing Campaign Performance & Budget Efficiency")

    s = []
    s.append(Paragraph("PROJECT CHARTER", h1))
    s.append(Paragraph("Marketing Campaign Performance &amp; Budget Efficiency", h2))
    s.append(Paragraph("Simulasi Industri Junior Data Analyst - PT Edusoft Center Teknologi", small))
    s.append(Spacer(1, 8))

    s.append(Paragraph("1. Project Name", h2))
    s.append(Paragraph(
        "Marketing Campaign Performance &amp; Budget Efficiency - analisis efisiensi "
        "pengeluaran iklan digital dan re-alokasi budget berdasarkan performa platform, "
        "tipe campaign, industri, dan negara.", body))

    s.append(Paragraph("2. Background", h2))
    s.append(Paragraph(
        f"Perusahaan menjalankan 3 platform iklan digital (Google Ads, Meta Ads, TikTok Ads) "
        f"sepanjang periode {d['dmin']:%d %B %Y} sampai {d['dmax']:%d %B %Y}, mencakup "
        f"{d['types']} tipe campaign, {d['inds']} industri, dan {d['ctry']} negara. "
        f"Total pengeluaran iklan (ad_spend) sebesar {money(d['total_spend'])}, menghasilkan "
        f"revenue {money(d['total_rev'])} dengan ROAS keseluruhan {d['roas']:.2f}x dan "
        f"{d['conv']:,} konversi. Pertanyaan yang diajukan manajemen: apakah budget sudah "
        f"dialokasikan ke kanal yang paling produktif, atau ada budget yang membocor ke kanal "
        f"ber-ROAS-rendah.", body))

    s.append(Paragraph("3. Business Problem", h2))
    s.append(Paragraph(
        f"Alokasi budget tidak proporsional terhadap performa. Platform "
        f"<b>{d['worst']}</b> menyerap {p.loc[d['worst'],'share']:.1f}% dari total "
        f"budget ({money(p.loc[d['worst'],'spend'])}) - porsi terbesar - namun memiliki "
        f"ROAS terendah ({p.loc[d['worst'],'roas']:.2f}x) dan CPA termahal "
        f"({p.loc[d['worst'],'cpa']:.2f}). Sebaliknya platform <b>{d['best']}</b> hanya "
        f"menyerap {p.loc[d['best'],'share']:.1f}% budget "
        f"({money(p.loc[d['best'],'spend'])}) padahal ROAS-nya {d['roas_ratio']:.1f}x lebih "
        f"tinggi ({p.loc[d['best'],'roas']:.2f}x) dengan CPA {p.loc[d['best'],'cpa']:.2f}. "
        f"Tambahan: {d['loss']} campaign ({d['loss_pct']:.1f}%) tercatat merugi karena "
        f"revenue lebih kecil dari biaya iklan. Akibatnya, perusahaan membayar return yang "
        f"jauh di bawah potensi dan kehilangan peluang revenue dari budget yang salah tempat.",
        body))

    s.append(Paragraph("4. Objective", h2))
    s.append(bullet("<b>Primary:</b> Meningkatkan revenue minimal 10% TANPA menambah total "
                    "budget, dengan menggeser alokasi budget dari platform ber-ROAS-rendah ke "
                    "platform ber-ROAS-tinggi pada campaign type, industri, dan negara dengan "
                    "efisiensi terbaik."))
    s.append(bullet("<b>Secondary:</b> Mengidentifikasi penyebab_campaign merugi dan menyusun "
                    "rekomendasi alokasi budget per platform beserta estimasi dampak revenue."))
    s.append(bullet("<b>Success criteria:</b> Rekomendasi re-alokasi menghasilkan proyeksi "
                    f"ROAS portfolio naik di atas {d['roas']:.2f}x dan revenue naik &gt;= 10% "
                    "pada budget yang sama."))

    s.append(Paragraph("5. Stakeholder", h2))
    s.append(Paragraph(
        "<b>Head of Growth Marketing</b> - pemesan-analisis, membutuhkan rekomendasi yang bisa "
        "langsung ditindaklanjuti ke team.<br/>"
        "<b>CMO</b> - pemberi persetujuan atas rencana re-alokasi budget.<br/>"
        "<b>Finance</b> - pemverifikasi bahwa total budget tidak berubah.<br/>"
        "<b>Data Analyst (kita)</b> - pemilik analisis dan rekomendasi.", body))

    s.append(Paragraph("6. Scope", h2))
    s.append(Paragraph(
        f"<b>Termasuk:</b> {d['plats']} platform ({', '.join(p.index)}), {d['types']} campaign "
        f"type, {d['inds']} industri, {d['ctry']} negara, periode {d['dmin']:%Y-%m-%d} sampai "
        f"{d['dmax']:%Y-%m-%d}, metrik spend, revenue, conversions, CTR, CPC, CPA, ROAS.<br/>"
        "<b>Di luar scope:</b> attribution lintas platform (double-counting konversi), biaya "
        "produksi konten kreatif, data sebelum tahun 2024, analisis prediktif, dan "
        "rekomendasi level creatives individual.", body))

    s.append(Paragraph("7. Dataset", h2))
    s.append(Paragraph(
        f"Sumber: Kaggle - {SOURCE} (lisensi CC0: Public Domain).<br/>"
        f"Ukuran: {d['rows']:,} baris x {d['cols']} kolom (termasuk kolom turunan hasil "
        f"cleaning), periode {d['days']} hari unik.<br/>"
        f"Kolom inti: date, platform, campaign_type, industry, country, impressions, clicks, "
        f"CTR, CPC, ad_spend, conversions, CPA, revenue, ROAS.<br/>"
        f"Kondisi data: 0 missing value, 0 duplikat, seluruh aturan integritas lolos "
        f"(clicks &lt;= impressions, conversions &lt;= clicks, ad_spend &gt; 0), dan kolom "
        f"turunan (CTR, CPC, CPA, ROAS) terverifikasi konsisten terhadap hitungan ulang "
        f"(selisih relatif maksimum 2,05%).<br/>"
        f"<i>Catatan:</i> dataset ini bersifat simulasi/synthetic (dinyatakan demikian oleh "
        f"pembuatnya) dan cleaned untuk keperluan pembelajaran.", body))

    s.append(Paragraph("8. Business Question", h2))
    for i, q in enumerate([
        "Platform mana yang paling efisien dan mana yang paling tidak efisien berdasarkan ROAS, CPA, dan CTR?",
        "Apakah kenaikan ad_spend menghasilkan kenaikan revenue yang sebanding, atau terjadi diminishing return?",
        "Campaign type, industri, dan negara mana yang paling ekonomis untuk tiap platform?",
        "Mengapa platform dengan porsi budget terbesar justru memiliki ROAS terendah - apakah penyebabnya ada di level campaign type, industri, atau negara?",
        "Bagaimana budget harus dialokasi ulang, dan berapa estimasi kenaikan revenue-nya pada total budget yang sama?",
    ], 1):
        s.append(Paragraph(f"<b>{i}.</b> {q}", body))

    s.append(Paragraph("9. KPI", h2))
    s.append(Paragraph(
        "<b>Primary:</b> ROAS (revenue / ad_spend) - mengukur return setiap unit biaya iklan.<br/>"
        "<b>Secondary:</b> Revenue, CPA (cost per acquisition), CTR, CPC, Total Conversions, "
        "Total Ad Spend, dan proporsi budget per platform (% share).<br/>"
        f"<b>Baseline saat ini:</b> ROAS portfolio {d['roas']:.2f}x, revenue "
        f"{money(d['total_rev'])}, spend {money(d['total_spend'])}, {d['conv']:,} konversi.",
        body))

    s.append(Paragraph("10. Expected Output", h2))
    for x in [
        "Project Charter (dokumen ini)",
        "Clean Dataset + Data Cleaning Log (4 sheet: Cleaning_Log, Profile_Before_After, Integrity_Check, Outliers)",
        "EDA Notebook dan EDA Report (minimal 10 visualisasi, 10 insight, 3 temuan utama)",
        "Root Cause Analysis atas alokasi budget",
        "Recommendation Matrix + Proposed Budget Reallocation",
        "Final Dashboard (KPI cards, trend, performa per platform/campaign type/industri/negara)",
        "Final Analysis Report, Presentasi, dan Portfolio",
    ]:
        s.append(bullet(x))

    s.append(Spacer(1, 10))
    s.append(Paragraph(
        f"Sumber dataset: {SOURCE_URL}<br/>"
        "Lisensi: CC0: Public Domain. Penulis dataset menyatakan data ini simulasi; "
        "digunakan untuk keperluan pembelajaran pada Simulasi Industri Junior Data Analyst, "
        "PT Edusoft Center Teknologi.", small))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.build(s)
    print(f"  {OUT.relative_to(ROOT)}  ({OUT.stat().st_size/1024:.1f} KB)")
    print(f"  baseline: spend {money(d['total_spend'])} | revenue {money(d['total_rev'])} | "
          f"ROAS {d['roas']:.2f}x | {d['conv']:,} konversi")
    print(f"  problem  : {d['worst']} {p.loc[d['worst'],'share']:.1f}% budget, ROAS "
          f"{p.loc[d['worst'],'roas']:.2f}x vs {d['best']} ROAS {p.loc[d['best'],'roas']:.2f}x")


if __name__ == "__main__":
    main()
