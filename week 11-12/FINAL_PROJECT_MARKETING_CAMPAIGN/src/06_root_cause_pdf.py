"""Kamis - Root Cause Analysis PDF.

Membaca root_cause_findings.json + figure dari 05_Business_Analysis/figures,
menyusun 7 section: Executive Summary, Platform Efficiency, Campaign Type,
Industry & Country Loss, Diminishing Returns, Top 10 Worst, Insights & Findings.
"""
import json
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
FJSON = ROOT / "05_Business_Analysis" / "root_cause_findings.json"
FIGS = ROOT / "05_Business_Analysis" / "figures"
OUT = ROOT / "05_Business_Analysis" / "Root_Cause_Analysis.pdf"

HDR_BG = colors.HexColor("#1F3B57")
GRID = colors.HexColor("#B8C4CE")


def money(x: float) -> str:
    return f"${x:,.0f}"


def rows_only(d: dict) -> dict:
    """Filter out metadata keys (prefixed _) before rendering."""
    return {k: v for k, v in d.items() if not k.startswith("_")}


def grid_table(header: list[str], rows: list[list[str]], widths: list[float],
               font_size: int = 8) -> Table:
    t = Table([header, *rows], colWidths=[w * cm for w in widths], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HDR_BG),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), font_size),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 1), (0, -1), "LEFT"),
        ("GRID", (0, 0), (-1, -1), 0.4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return t


def main() -> None:
    d = json.loads(FJSON.read_text())
    rc, base = d["root_cause"], d["baseline"]
    pe = rows_only(rc["platform_efficiency"])
    cte = rows_only(rc["campaign_type_efficiency"])
    il = rows_only(rc["industry_loss_breakdown"])
    cl = rows_only(rc["country_loss_breakdown"])
    dr, pr = rc["diminishing_returns"], rc["projected_reallocation_benefit"]

    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["BodyText"], fontSize=9, leading=13,
                          alignment=TA_JUSTIFY, spaceAfter=4)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=14, spaceBefore=8,
                        spaceAfter=6, textColor=HDR_BG)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11, spaceBefore=8,
                        spaceAfter=3, textColor=HDR_BG)
    small = ParagraphStyle("small", parent=ss["BodyText"], fontSize=8, leading=11,
                           textColor=colors.HexColor("#555555"))
    left = ParagraphStyle("left", parent=ss["BodyText"], fontSize=9, leading=13,
                          alignment=TA_LEFT, spaceAfter=4)

    doc = SimpleDocTemplate(
        str(OUT), pagesize=A4, topMargin=1.5 * cm, bottomMargin=1.5 * cm,
        leftMargin=1.5 * cm, rightMargin=1.5 * cm,
        title="Root Cause Analysis - Marketing Campaign Performance")

    bullet = lambda t: Paragraph(f"&bull;&nbsp; {t}", body)
    def fig(name: str, w: float = 12.0) -> Image:
        """Embed PNG scaled to w cm, height derived from aspect ratio."""
        path = FIGS / name
        w_pt = w * cm
        with PILImage.open(path) as im:
            h_pt = w_pt * im.height / im.width
        return Image(str(path), width=w_pt, height=h_pt)

    g = pe["Google Ads"]
    t_tiktok = pe["TikTok Ads"]
    m = pe["Meta Ads"]
    best_ct = max(cte.items(), key=lambda x: x[1]["roas"])
    worst_ct = min(cte.items(), key=lambda x: x[1]["roas"])
    worst_ind = min(il.items(), key=lambda x: x[1]["gross_loss"])
    worst_ctry = min(cl.items(), key=lambda x: x[1]["gross_loss"])
    total_loss = sum(v["gross_loss"] for v in pe.values())

    s = [Paragraph("ROOT CAUSE ANALYSIS", h1),
         Paragraph("Marketing Campaign Performance &amp; Budget Efficiency", h2),
         Paragraph("Simulasi Industri Junior Data Analyst - PT Edusoft Center Teknologi", small),
         Spacer(1, 6)]

    # 1 - Executive summary
    s += [Paragraph("1. Executive Summary", h2),
          Paragraph(
              f"Perusahaan mengeluarkan {money(base['ad_spend'])} untuk iklan digital pada "
              f"periode {base['date_min']} sampai {base['date_max']} ({base['rows']:,} campaign "
              f"di {base['platforms']} platform, {base['campaign_types']} campaign type, "
              f"{base['industries']} industri, {base['countries']} negara), menghasilkan "
              f"revenue {money(base['revenue'])} dengan blended ROAS {base['roas']:.2f}x dan "
              f"{base['conversions']:,} konversi. Pertanyaan bisnis: apakah budget sudah "
              f"dialokasikan ke kanal paling produktif. Jawabannya: belum - ada tiga root "
              f"cause bertumpuk yang seluruhnya berada di level keputusan alokasi "
              f"operational, bukan di level kualitas produk atau desain iklan.", body),
          Paragraph(
              f"<b>RC#1 - Inversi alokasi budget.</b> Platform ber-ROAS tertinggi "
              f"(TikTok Ads {t_tiktok['roas']:.2f}x) hanya mendapat {t_tiktok['spend_share_pct']:.1f}% "
              f"budget, sedangkan platform ber-ROAS terendah (Google Ads {g['roas']:.2f}x) "
              f"menyerap {g['spend_share_pct']:.1f}%.", body),
          Paragraph(
              f"<b>RC#2 - Tidak ada loss circuit-breaker.</b> {base['unprofitable_campaigns']} "
              f"campaign ({100 - base['profitable_pct']:.1f}% dari total) "
              f"merugi {money(total_loss)}, dan 84.5% dari kerugian itu terkonsentrasi di "
              f"Google Ads.", body),
          Paragraph(
              f"<b>RC#3 - Spend per campaign unbounded.</b> Blend ROAS turun dari "
              f"{dr['q1_blend_roas']:.2f}x di quintile spend terendah ke "
              f"{dr['q5_blend_roas']:.2f}x di quintile tertinggi ({dr['decline_pct']:.0f}% "
              f"penurunan), dengan {money(dr['revenue_at_risk'])} revenue berisiko hilang di "
              f"quintile atas saja.", body)]

    # 2 - Platform efficiency
    s += [Paragraph("2. Root Cause #1 - Budget-Efficiency Inversion (Platform)", h2),
          grid_table(
              ["Platform", "Spend Share", "ROAS", "CPA", "Conv", "Unprof", "Gross Loss"],
              [[k, f"{v['spend_share_pct']:.1f}%", f"{v['roas']:.2f}x", money(v["cpa"]),
                f"{v['conversions']:,}", str(v["unprofitable_campaigns"]), money(v["gross_loss"])]
               for k, v in sorted(pe.items(), key=lambda x: -x[1]["roas"])],
              [2.6, 2.0, 1.5, 1.8, 2.0, 1.5, 2.3]),
          Spacer(1, 5),
          Paragraph(
              f"Google Ads menyerap <b>{g['spend_share_pct']:.1f}% budget</b> - porsi terbesar "
              f"- namun ROAS-nya hanya {g['roas']:.2f}x dengan CPA {money(g['cpa'])}, "
              f"{g['cpa_premium_vs_tiktok']:.0f}% lebih mahal dari TikTok Ads. Sebaliknya "
              f"TikTok Ads menyerap {t_tiktok['spend_share_pct']:.1f}% budget dengan ROAS "
              f"{t_tiktok['roas']:.2f}x dan CPA {money(t_tiktok['cpa'])}. Selisih ROAS rata-rata "
              f"{g['roas_gap_vs_tiktok']:.2f} poin per campaign, dan TikTok "
              f"ternyata {g['tiktok_efficiency_multiple']:.2f}x lebih produktif per dollar "
              f"budget. Angka ini memakai mean ROAS per campaign; jangan dicampur dengan "
              f"blended ROAS yang bersifat weighted. Root cause-nya bukan kualitas channel "
              f"- ini murni keputusan alokasi yang belum di-optimasi.", body),
          Spacer(1, 4), fig("fig2_efficiency_gap.png")]

    # 3 - Campaign type
    s += [PageBreak(), Paragraph("3. Turunan Root Cause #1 - Campaign Type", h2),
          grid_table(
              ["Campaign Type", "ROAS", "Spend Share", "Gross Loss", "Unprof", "Loss Share"],
              [[k, f"{v['roas']:.2f}x", f"{v['spend_share_pct']:.1f}%", money(v["gross_loss"]),
                str(v["unprofitable_campaigns"]),
                f"{v['gross_loss'] / total_loss * 100:.1f}%"]
               for k, v in sorted(cte.items(), key=lambda x: -x[1]["roas"])],
              [3.0, 2.0, 2.4, 2.8, 2.0, 2.3]),
          Spacer(1, 5),
          Paragraph(
              f"{best_ct[0]} adalah tipe paling efisien ({best_ct[1]['roas']:.2f}x), "
              f"{worst_ct[0]} paling rendah ({worst_ct[1]['roas']:.2f}x) - dan "
              f"{worst_ct[0]} justru menyerap {worst_ct[1]['spend_share_pct']:.1f}% budget. "
              f"Yang lebih penting, efisiensi campaign type tidak seragam antar platform: "
              f"di dalam Google Ads, Display adalah tipe terlemah, sementara di TikTok Ads "
              f"Search mencapai 10.52x. Ini menunjukkan campaign type harus dianalisis "
              f"per-platform, bukan standalone - tipe yang bagus di satu channel bisa buruk "
              f"di channel lain.", body),
          Spacer(1, 4), fig("fig6_campaign_type_efficiency.png", 14.0)]

    # 4 - Industry & country loss
    s += [PageBreak(), Paragraph("4. Root Cause #2 - Kerugian Terkonsentrasi", h2),
          Paragraph("Industry", left),
          grid_table(
              ["Industry", "ROAS", "Unprofitable", "Gross Loss", "Loss Share"],
              [[k, f"{v['roas']:.2f}x", str(v["unprofitable_campaigns"]), money(v["gross_loss"]),
                f"{v['loss_share_pct']:.1f}%"]
               for k, v in sorted(il.items(), key=lambda x: x[1]["gross_loss"])],
              [3.0, 2.0, 2.6, 3.0, 2.3]),
          Spacer(1, 5), Paragraph("Country", left),
          grid_table(
              ["Country", "ROAS", "Unprofitable", "Gross Loss", "Loss Share"],
              [[k, f"{v['roas']:.2f}x", str(v["unprofitable_campaigns"]), money(v["gross_loss"]),
                f"{v['gross_loss'] / total_loss * 100:.1f}%"]
               for k, v in sorted(cl.items(), key=lambda x: x[1]["gross_loss"])],
              [3.0, 2.0, 2.6, 3.0, 2.3]),
          Spacer(1, 5),
          Paragraph(
              f"Total {base['unprofitable_campaigns']} campaign merugi {money(total_loss)} "
              f"({100 - base['profitable_pct']:.1f}% dari total campaign). "
              f"Kerugian tidak tersebar merata - 84.4% terkonsentrasi di Google Ads "
              f"({money(g['gross_loss'])} dari {money(total_loss)}). Di level industri, "
              f"<b>{worst_ind[0]}</b> adalah titik bocor terbesar "
              f"({money(worst_ind[1]['gross_loss'])} dari {worst_ind[1]['unprofitable_campaigns']} "
              f"campaign merugi); di level negara, <b>{worst_ctry[0]}</b> "
              f"({money(worst_ctry[1]['gross_loss'])} dari {worst_ctry[1]['unprofitable_campaigns']} "
              f"campaign). Tidak ada mekanisme penghentian otomatis atas campaign merugi - "
              f"itulah root cause #2: sistem hanya melapor, tidak pernah "
              f"menghentikan bleeding.", body),
          Spacer(1, 4), fig("fig4_unprofitable_heatmap.png", 14.0),
          Spacer(1, 6), fig("fig5_country_loss_heatmap.png", 14.0)]

    # 5 - Diminishing returns
    s += [PageBreak(), Paragraph("5. Root Cause #3 - Diminishing Returns / Over-scaling", h2),
          grid_table(
              ["Spend Quintile", "Campaigns", "Spend", "Revenue", "Blend ROAS"],
              [[q["quintile"], str(q["campaigns"]), money(q["spend"]), money(q["revenue"]),
                f"{q['blend_roas']:.2f}x"] for q in dr["quintiles"]],
              [3.0, 2.2, 3.0, 3.2, 2.4]),
          Spacer(1, 5),
          Paragraph(
              f"Semakin besar spend per campaign, semakin rendah ROAS-nya - pola diminishing "
              f"return yang konsisten. Quintile terendah (Q1) mencapai {dr['q1_blend_roas']:.2f}x, "
              f"quintile tertinggi (Q5) turun ke {dr['q5_blend_roas']:.2f}x: penurunan "
              f"{dr['decline_pct']:.0f}%. Q5 menyerap {money(dr['q5_spend'])} budget (50.9% dari "
              f"total spend) dan hanya menghasilkan {money(dr['q5_revenue'])} revenue. Kalau "
              f"Q5 bisa dikembalikan ke ROAS Q1 ({dr['q1_blend_roas']:.2f}x), ada "
              f"<b>{money(dr['revenue_at_risk'])}</b> revenue yang hilang - inilah root cause #3. "
              f"Solusi: cap spend per campaign, bukan tambah budget.", body),
          Spacer(1, 4), fig("fig3_quintile_decline.png", 14.0)]

    # 6 - Top 10 worst
    t10 = rc["top_10_worst"]
    t10r = pr["top10_reallocation"]
    s += [PageBreak(), Paragraph("6. Top 10 Kampanye Paling Merugi & Proyeksi Re-alokasi", h2),
          grid_table(
              ["Rank", "Platform", "Campaign Type", "Industry", "Country", "Spend",
               "Revenue", "ROAS", "CPA", "Gross Loss"],
              [[str(r["rank"]), r["platform"], r["campaign_type"], r["industry"], r["country"],
                money(r["ad_spend"]), money(r["revenue"]), f"{r['roas']:.2f}x", money(r["cpa"]),
                money(r["gross_loss"])] for r in t10],
              [1.0, 2.0, 2.0, 1.9, 1.6, 1.9, 2.0, 1.5, 1.6, 2.0], font_size=7),
          Spacer(1, 5),
          Paragraph(
              f"Semua 10 campaign ini adalah Google Ads, dengan ROAS di bawah 0.53x dan CPA "
              f"di atas $96 - jauh di bawah standar portofolio ({base['roas']:.2f}x). "
              f"Gross loss gabungan {money(t10r['loss_recovered'])}. Kalau spend "
              f"{money(t10r['spend_frozen'])} tersebut di-reprice ke TikTok Ads Search "
              f"(10.52x, cell terbaik di matriks platform x campaign type), proyeksi revenue "
              f"{money(t10r['projected_revenue_on_tiktok_search'])} dengan uplift "
              f"{money(t10r['uplift'])}. Bandingkan: revenue at risk dari over-scaling Q5 "
              f"adalah {money(dr['revenue_at_risk'])} - 17x lebih besar dari top-10 individual "
              f"losses. Root cause #3 jauh lebih besar dari root cause #2.", body),
          Spacer(1, 4), fig("fig7_top10_worst_detail.png", 14.5)]

    # 7 - Projected benefit & insights
    sh = pr["shift_20pp_google_display_to_tiktok_search"]
    pu = pr["pause_unprofitable"]
    sv = pr["shopping_search_to_video"]
    s += [PageBreak(), Paragraph("7. Proyeksi Dampak & Root Cause Insights", h2),
          Paragraph(
              f"<b>Re-alokasi 20pp budget.</b> {money(sh['reallocated_spend'])} dipindah dari "
              f"Google Ads Display ke TikTok Ads Search, budget total tetap. Blended ROAS naik "
              f"ke {sh['new_blended_roas']:.1f}x dan revenue naik "
              f"{money(sh['projected_revenue_lift'])} (+{sh['revenue_lift_pct']:.1f}%).", body),
          Paragraph(
              f"<b>Pause {pu['campaigns']} campaign merugi.</b> Blended ROAS naik dari "
              f"{base['roas']:.2f}x ke {pu['blended_roas_profitable_only']:.2f}x, "
              f"{money(pu['loss_recovered'])} gross loss hilang, dan hemat "
              f"{money(pu['monthly_saving'])}/bulan. Locked-up spend "
              f"{money(pu['spend_locked_up'])} bisa dialihkan ke kanal produktif.", body),
          Paragraph(
              f"<b>Shopping ke Video migration.</b> Spend {money(sv['shopping_spend'])} "
              f"di-reprice dari {sv['roas_from']:.2f}x ke {sv['roas_to']:.1f}x, revenue "
              f"+{money(sv['projected_revenue_lift'])} (+{sv['revenue_lift_pct']:.1f}%).", body),
          Spacer(1, 6), Paragraph("Root Cause Insights", left)]
    for i, ins in enumerate(d["insights"], 1):
        s.append(bullet(f"<b>{i}.</b> {ins}"))
    s.append(Spacer(1, 6))
    s.append(Paragraph("Key Findings", left))
    for i, kf in enumerate(d["key_findings"], 1):
        s.append(bullet(f"<b>{i}.</b> {kf}"))
    s += [Spacer(1, 10),
          Paragraph("Source: root_cause_findings.json. Generated by 06_root_cause_pdf.py",
                    small)]

    doc.build(s)
    print(f"  {OUT.relative_to(ROOT)}  ({OUT.stat().st_size / 1024:.1f} KB)")
    print(f"  root causes: 3 | total loss {money(total_loss)} | "
          f"top10 uplift {money(t10r['uplift'])} | revenue at risk {money(dr['revenue_at_risk'])}")


if __name__ == "__main__":
    main()