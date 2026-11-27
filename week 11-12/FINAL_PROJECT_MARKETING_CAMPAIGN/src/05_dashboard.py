#!/usr/bin/env python3
"""Friday deliverable: Final Excel Dashboard.

Reads clean CSV + EDA findings + root-cause findings + recommendation matrix,
computes KPI/segment aggregates, writes Final_Dashboard.xlsx (8 sheets, charts,
conditional formatting) and prints a summary.
"""
import json
import os
from pathlib import Path
from datetime import datetime

import pandas as pd
import openpyxl
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BASE_DIR = str(Path(__file__).resolve().parent.parent.parent)
PROJ = os.path.join(BASE_DIR, "FINAL_PROJECT_MARKETING_CAMPAIGN")
CSV_PATH = os.path.join(PROJ, "02_Data", "Clean_Dataset", "Marketing_Campaign_Clean.csv")
EDA_PATH = os.path.join(PROJ, "04_Analysis", "eda_findings.json")
RC_PATH = os.path.join(PROJ, "05_Business_Analysis", "root_cause_findings.json")
REC_PATH = os.path.join(PROJ, "05_Business_Analysis", "Recommendation_Matrix.xlsx")
OUT_PATH = os.path.join(PROJ, "06_Dashboard", "Final_Dashboard.xlsx")

# Style constants
NAVY = "1F3B57"
LIGHT = "EEF3F7"
ACCENT = "C4DCF0"
TITLE_FONT = Font(name="Calibri", size=14, bold=True)
HEAD_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", start_color=NAVY, end_color=NAVY)
SUB_FILL = PatternFill("solid", start_color=LIGHT, end_color=LIGHT)
ACC_FILL = PatternFill("solid", start_color=ACCENT, end_color=ACCENT)
BIG_FONT = Font(name="Calibri", size=14, bold=True, color=NAVY)
BODY_FONT = Font(name="Calibri", size=10)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
MONEY = "#,##0"
MONEY2 = "#,##0.00"
SIGNED = "#,##0;[Red]-#,##0"
GREEN_FILL = PatternFill("solid", start_color="C6EFCE", end_color="C6EFCE")
GREEN_FONT = Font(name="Calibri", size=10, color="006100", bold=True)
RED_FILL = PatternFill("solid", start_color="FFC7CE", end_color="FFC7CE")
RED_FONT = Font(name="Calibri", size=10, color="9C0006", bold=True)
CHART_W, CHART_H = 21.0, 10.5  # ~800x400 px


def style_header(ws, row, ncols, height=20):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = HEAD_FONT
        cell.fill = HEAD_FILL
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = height


def style_body(ws, r1, r2, c1, c2, stripe=True):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = BORDER
            if cell.font is None or cell.font.sz is None or cell.font.b is not True:
                cell.font = BODY_FONT
            if stripe and (r - r1) % 2 == 1:
                cell.fill = SUB_FILL


def autofit(ws, min_w=9, max_w=46, skip_cols=()):
    for col in ws.iter_cols(min_row=1, max_row=ws.max_row):
        letter = get_column_letter(col[0].column)
        if letter in skip_cols:
            continue
        width = 0
        for cell in col:
            if cell.value is None:
                continue
            width = max(width, min(len(str(cell.value)) + 3, max_w))
        ws.column_dimensions[letter].width = max(width, min_w)


def put_table(ws, start_row, headers, rows, fmts, stripe=True):
    """Write header + rows. fmts: dict col_idx(1-based)->number_format."""
    for i, h in enumerate(headers, 1):
        ws.cell(start_row, i, h)
    style_header(ws, start_row, len(headers), height=28)
    r = start_row
    for data in rows:
        r += 1
        for i, v in enumerate(data, 1):
            cell = ws.cell(r, i, v)
            cell.font = BODY_FONT
            cell.border = BORDER
            if i in fmts:
                cell.number_format = fmts[i]
    if stripe:
        for rr in range(start_row + 1, r + 1):
            if (rr - start_row) % 2 == 0:
                for c in range(1, len(headers) + 1):
                    ws.cell(rr, c).fill = SUB_FILL
    return r


def cf_roas(ws, col_letter, r1, r2):
    """Green for high ROAS, red for low."""
    rng = f"{col_letter}{r1}:{col_letter}{r2}"
    ws.conditional_formatting.add(rng, CellIsRule(
        operator="greaterThanOrEqual", formula=["6"], fill=GREEN_FILL, font=GREEN_FONT))
    ws.conditional_formatting.add(rng, CellIsRule(
        operator="lessThan", formula=["5"], fill=RED_FILL, font=RED_FONT))


def cf_loss(ws, col_letter, r1, r2):
    """Red for negative loss."""
    rng = f"{col_letter}{r1}:{col_letter}{r2}"
    ws.conditional_formatting.add(rng, CellIsRule(
        operator="lessThan", formula=["0"], fill=RED_FILL, font=RED_FONT))


def segment_agg(df, key):
    g = df.groupby(key).agg(Spend=("ad_spend", "sum"), Revenue=("revenue", "sum"),
                            Conversions=("conversions", "sum")).reset_index()
    loss = (df[~df["Is_Profitable"]].groupby(key)["Gross_Return"].sum()
            .rename("Loss").reset_index())
    g = g.merge(loss, on=key, how="left")
    g["Loss"] = g["Loss"].fillna(0.0)
    g["ROAS"] = g["Revenue"] / g["Spend"]
    g["CPA"] = g["Spend"] / g["Conversions"]
    return g.sort_values("ROAS", ascending=False).reset_index(drop=True)


def main():
    df = pd.read_csv(CSV_PATH)
    with open(EDA_PATH) as f:
        eda = json.load(f)
    with open(RC_PATH) as f:
        rc = json.load(f)
    rec_wb = openpyxl.load_workbook(REC_PATH, data_only=True)

    base = eda["baseline"]
    total_spend = df["ad_spend"].sum()
    total_profit = df["Gross_Return"].sum()
    total_loss = df.loc[~df["Is_Profitable"], "Gross_Return"].sum()

    # ---- aggregates -------------------------------------------------------
    mon = (df.groupby("Month")
             .agg(Month_Name=("Month_Name", "first"), Spend=("ad_spend", "sum"),
                  Revenue=("revenue", "sum"), Conversions=("conversions", "sum"),
                  ROAS_avg=("ROAS", "mean"))
             .reset_index().sort_values("Month"))
    mon["ROAS"] = mon["Revenue"] / mon["Spend"]          # blend (matches 4.88x basis)
    plat = segment_agg(df, "platform")
    ind = segment_agg(df, "industry")
    cty = segment_agg(df, "country")
    plat["Spend_pct"] = plat["Spend"] / total_spend
    up_plat = (df[~df["Is_Profitable"]].groupby("platform")
                 .agg(Campaigns=("platform", "size"), Loss=("Gross_Return", "sum"))
                 .reset_index().sort_values("Loss"))
    up_plat["Share"] = up_plat["Loss"] / total_loss
    up_ind = (df[~df["Is_Profitable"]].groupby("industry")
                .agg(Campaigns=("industry", "size"), Loss=("Gross_Return", "sum"))
                .reset_index().sort_values("Loss"))
    up_ind["Share"] = up_ind["Loss"] / total_loss

    wb = Workbook()
    if wb.active is not None:
        wb.remove(wb.active)

    # ---- 1. KPI Summary ---------------------------------------------------
    ws = wb.create_sheet("KPI Summary")
    ws["A1"] = "MARKETING CAMPAIGN - EXECUTIVE KPI SUMMARY"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:D1")
    ws["A2"] = f"Period {df['date'].min()} to {df['date'].max()}   |   {base['rows']:,} campaigns   |   " \
               f"{base['platforms']} platforms x {base['campaign_types']} campaign types x " \
               f"{base['industries']} industries x {base['countries']} countries"
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="595959")
    ws.merge_cells("A2:D2")

    ws["A4"] = "HEADLINE METRICS"
    ws["A4"].font = Font(name="Calibri", size=11, bold=True)
    ws["A4"].fill = ACC_FILL
    ws.merge_cells("A4:D4")
    kpis = [
        ("Total Revenue", base["revenue"], MONEY, f"from ${total_spend:,.0f} ad spend"),
        ("Net Profit (Gross Return)", total_profit, MONEY, f"margin {total_profit / base['revenue'] * 100:.1f}%"),
        ("Blended ROAS", base["roas"], "0.00\"x\"", "revenue / ad spend"),
        ("Conversions", base["conversions"], "#,##0", f"blended CPA ${total_spend / base['conversions']:.2f}"),
        ("Profitable Rate", base["profitable_pct"], "0.0\"%\"",
         f"{base['profitable_campaigns']:,} profitable / {base['unprofitable_campaigns']} loss-making"),
    ]
    style_header(ws, 5, 4)
    for i, h in enumerate(["Metric", "Value", "Context", "Baseline Source"], 1):
        ws.cell(5, i, h)
    for i, (name, val, fmt, note) in enumerate(kpis):
        r = 6 + i
        ws.cell(r, 1, name).font = BODY_FONT
        vc = ws.cell(r, 2, val)
        vc.font = BIG_FONT
        vc.number_format = fmt
        vc.alignment = Alignment(horizontal="right")
        ws.cell(r, 3, note).font = BODY_FONT
        ws.cell(r, 4, "eda_findings.json / computed from clean CSV").font = Font(
            name="Calibri", size=9, color="808080")
    style_body(ws, 6, 10, 1, 4, stripe=True)
    for r in range(6, 11):
        ws.cell(r, 1).font = Font(name="Calibri", size=10, bold=True)

    ws["A12"] = "PLATFORM MIX"
    ws["A12"].font = Font(name="Calibri", size=11, bold=True)
    ws["A12"].fill = ACC_FILL
    ws.merge_cells("A12:D12")
    style_header(ws, 13, 4)
    for i, h in enumerate(["Platform", "Spend Share", "ROAS", "CPA"], 1):
        ws.cell(13, i, h)
    plat_rows = []
    for _, row in plat.sort_values("Spend", ascending=False).iterrows():
        plat_rows.append((row["platform"], row["Spend_pct"], row["ROAS"], row["CPA"]))
    end = put_table(ws, 13, ["Platform", "Spend Share", "ROAS", "CPA"], plat_rows,
                    {2: "0.0%", 3: "0.00\"x\"", 4: MONEY2}, stripe=False)
    cf_roas(ws, "C", 14, end)

    ws.cell(end + 2, 1, "Monthly ROAS range (avg of campaign ROAS)").font = Font(name="Calibri", size=10, bold=True)
    ws.cell(end + 2, 3, f"Jun {mon['ROAS_avg'].min():.2f}x (low) -> Dec {mon['ROAS_avg'].max():.2f}x (high)").font = BODY_FONT
    ws.cell(end + 3, 1, "Unprofitable campaigns").font = Font(name="Calibri", size=10, bold=True)
    lc = ws.cell(end + 3, 3, total_loss)
    lc.number_format = SIGNED
    lc.font = RED_FONT
    ws.cell(end + 4, 1, "Diminishing returns (blend ROAS Q1->Q5)").font = Font(name="Calibri", size=10, bold=True)
    dr = eda["diminishing_returns"]
    ws.cell(end + 4, 3, f"{dr[0]['blend_roas']}x -> {dr[-1]['blend_roas']}x").font = BODY_FONT
    for r in range(end + 2, end + 5):
        for c in range(1, 4):
            ws.cell(r, c).border = BORDER
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 34
    ws.column_dimensions["D"].width = 34
    ws.freeze_panes = "A5"

    # ---- 2. Sales Trend ---------------------------------------------------
    ws = wb.create_sheet("Sales Trend")
    ws["A1"] = "SALES TREND - MONTHLY PERFORMANCE"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:E1")
    rows = [(r.Month_Name, r.Spend, r.Revenue, r.ROAS, r.ROAS_avg, r.Conversions) for _, r in mon.iterrows()]
    rows.append(("TOTAL", total_spend, base["revenue"], base["roas"],
                 df["ROAS"].mean(), base["conversions"]))
    end = put_table(ws, 3, ["Month", "Spend", "Revenue", "ROAS (blend)", "ROAS (avg)", "Conversions"],
                    rows, {2: MONEY, 3: MONEY, 4: "0.00\"x\"", 5: "0.00\"x\"", 6: "#,##0"})
    for c in range(1, 7):
        ws.cell(end, c).font = Font(name="Calibri", size=10, bold=True)
        ws.cell(end, c).fill = ACC_FILL
    cf_roas(ws, "D", 4, end - 1)
    cf_roas(ws, "E", 4, end - 1)

    lc = LineChart()
    lc.title = "Revenue vs Spend by Month"
    lc.style = 12
    lc.height, lc.width = CHART_H, CHART_W
    lc.y_axis.title = "USD"
    lc.y_axis.numFmt = "#,##0"
    lc.add_data(Reference(ws, min_col=3, min_row=3, max_row=end - 1), titles_from_data=True)
    lc.add_data(Reference(ws, min_col=2, min_row=3, max_row=end - 1), titles_from_data=True)
    lc.set_categories(Reference(ws, min_col=1, min_row=4, max_row=end - 1))
    ws.add_chart(lc, "H3")

    bc = BarChart()
    bc.title = "ROAS by Month (blend)"
    bc.type = "col"
    bc.style = 10
    bc.height, bc.width = CHART_H, CHART_W
    bc.y_axis.title = "ROAS (x)"
    bc.add_data(Reference(ws, min_col=4, min_row=3, max_row=end - 1), titles_from_data=True)
    bc.set_categories(Reference(ws, min_col=1, min_row=4, max_row=end - 1))
    bc.legend = None
    ws.add_chart(bc, "H25")
    autofit(ws)
    ws.freeze_panes = "A4"

    # ---- 3. Product Performance ------------------------------------------
    ws = wb.create_sheet("Product Performance")
    ws["A1"] = "PRODUCT PERFORMANCE - BY INDUSTRY"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:F1")
    rows = [(r.industry, r.Spend, r.Revenue, r.ROAS, r.CPA, r.Loss) for _, r in ind.iterrows()]
    rows.append(("TOTAL", total_spend, base["revenue"], base["roas"],
                 total_spend / base["conversions"], total_loss))
    end = put_table(ws, 3, ["Industry", "Spend", "Revenue", "ROAS", "CPA", "Loss"],
                    rows, {2: MONEY, 3: MONEY, 4: "0.00\"x\"", 5: MONEY2, 6: SIGNED})
    for c in range(1, 7):
        ws.cell(end, c).font = Font(name="Calibri", size=10, bold=True)
        ws.cell(end, c).fill = ACC_FILL
    cf_roas(ws, "D", 4, end)
    cf_loss(ws, "F", 4, end)
    bc = BarChart()
    bc.title = "ROAS by Industry"
    bc.type = "col"
    bc.style = 10
    bc.height, bc.width = CHART_H, CHART_W
    bc.y_axis.title = "ROAS (x)"
    bc.add_data(Reference(ws, min_col=4, min_row=3, max_row=end - 1), titles_from_data=True)
    bc.set_categories(Reference(ws, min_col=1, min_row=4, max_row=end - 1))
    bc.legend = None
    ws.add_chart(bc, "H3")
    autofit(ws)
    ws.freeze_panes = "A4"

    # ---- 4. Customer Performance -----------------------------------------
    ws = wb.create_sheet("Customer Performance")
    ws["A1"] = "CUSTOMER PERFORMANCE - BY MARKET"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:F1")
    rows = [(r.country, r.Spend, r.Revenue, r.ROAS, r.CPA, r.Loss) for _, r in cty.iterrows()]
    rows.append(("TOTAL", total_spend, base["revenue"], base["roas"],
                 total_spend / base["conversions"], total_loss))
    end = put_table(ws, 3, ["Country", "Spend", "Revenue", "ROAS", "CPA", "Loss"],
                    rows, {2: MONEY, 3: MONEY, 4: "0.00\"x\"", 5: MONEY2, 6: SIGNED})
    for c in range(1, 7):
        ws.cell(end, c).font = Font(name="Calibri", size=10, bold=True)
        ws.cell(end, c).fill = ACC_FILL
    cf_roas(ws, "D", 4, end)
    cf_loss(ws, "F", 4, end)
    bc = BarChart()
    bc.title = "ROAS by Country"
    bc.type = "col"
    bc.style = 10
    bc.height, bc.width = CHART_H, CHART_W
    bc.y_axis.title = "ROAS (x)"
    bc.add_data(Reference(ws, min_col=4, min_row=3, max_row=end - 1), titles_from_data=True)
    bc.set_categories(Reference(ws, min_col=1, min_row=4, max_row=end - 1))
    bc.legend = None
    ws.add_chart(bc, "H3")
    autofit(ws)
    ws.freeze_panes = "A4"

    # ---- 5. Profitability -------------------------------------------------
    ws = wb.create_sheet("Profitability")
    ws["A1"] = "PROFITABILITY - PLATFORM ECONOMICS & LOSS BREAKDOWN"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:H1")
    rows = [(r.platform, r.Spend, r.Spend_pct, r.Revenue, r.ROAS, r.CPA,
             int((~df[df["platform"] == r.platform]["Is_Profitable"]).sum()), r.Loss)
            for _, r in plat.sort_values("Spend", ascending=False).iterrows()]
    rows.append(("TOTAL", total_spend, 1.0, base["revenue"], base["roas"],
                 total_spend / base["conversions"], base["unprofitable_campaigns"], total_loss))
    end = put_table(ws, 3, ["Platform", "Spend", "Spend %", "Revenue", "ROAS", "CPA",
                           "Unprofitable", "Gross Loss"], rows,
                    {2: MONEY, 3: "0.0%", 4: MONEY, 5: "0.00\"x\"", 6: MONEY2, 7: "#,##0", 8: SIGNED})
    for c in range(1, 9):
        ws.cell(end, c).font = Font(name="Calibri", size=10, bold=True)
        ws.cell(end, c).fill = ACC_FILL
    cf_roas(ws, "E", 4, end)
    cf_loss(ws, "H", 4, end)

    ws.cell(end + 2, 1, "Unprofitable campaigns by platform").font = Font(name="Calibri", size=11, bold=True)
    ws.cell(end + 2, 1).fill = ACC_FILL
    ws.merge_cells(start_row=end + 2, start_column=1, end_row=end + 2, end_column=4)
    e2 = put_table(ws, end + 3, ["Platform", "Campaigns", "Gross Loss", "Loss Share"],
                   [(r.platform, int(r.Campaigns), r.Loss, r.Share) for _, r in up_plat.iterrows()],
                   {2: "#,##0", 3: SIGNED, 4: "0.0%"})
    cf_loss(ws, "C", end + 4, e2)

    ws.cell(e2 + 2, 1, "Unprofitable campaigns by industry").font = Font(name="Calibri", size=11, bold=True)
    ws.cell(e2 + 2, 1).fill = ACC_FILL
    ws.merge_cells(start_row=e2 + 2, start_column=1, end_row=e2 + 2, end_column=4)
    e3 = put_table(ws, e2 + 3, ["Industry", "Campaigns", "Gross Loss", "Loss Share"],
                   [(r.industry, int(r.Campaigns), r.Loss, r.Share) for _, r in up_ind.iterrows()],
                   {2: "#,##0", 3: SIGNED, 4: "0.0%"})
    cf_loss(ws, "C", e2 + 4, e3)

    bc = BarChart()
    bc.title = "Gross Loss by Platform"
    bc.type = "col"
    bc.height, bc.width = CHART_H, CHART_W
    bc.y_axis.title = "USD"
    bc.add_data(Reference(ws, min_col=3, min_row=end + 3, max_row=e2), titles_from_data=True)
    bc.set_categories(Reference(ws, min_col=1, min_row=end + 4, max_row=e2))
    bc.legend = None
    ws.add_chart(bc, "J3")

    pc = PieChart()
    pc.title = "Share of Total Gross Loss by Platform"
    pc.height, pc.width = CHART_H, CHART_W
    pc.add_data(Reference(ws, min_col=4, min_row=end + 3, max_row=e2), titles_from_data=True)
    pc.set_categories(Reference(ws, min_col=1, min_row=end + 4, max_row=e2))
    ws.add_chart(pc, "J25")
    autofit(ws, skip_cols=("J",))
    ws.freeze_panes = "A4"

    # ---- 6. Key Insights --------------------------------------------------
    ws = wb.create_sheet("Key Insights")
    ws["A1"] = "KEY INSIGHTS - ROOT CAUSE FINDINGS"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:C1")
    style_header(ws, 3, 3)
    for i, h in enumerate(["#", "Insight (bold)", "Source"], 1):
        ws.cell(3, i, h)
    for i, text in enumerate(rc["key_findings"][:3], 1):
        r = 3 + i
        ws.cell(r, 1, i).font = Font(name="Calibri", size=14, bold=True, color=NAVY)
        ws.cell(r, 1).alignment = Alignment(horizontal="center", vertical="top")
        ws.cell(r, 2, text).font = Font(name="Calibri", size=11, bold=True)
        ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(r, 3, "root_cause_findings.json -> key_findings").font = Font(
            name="Calibri", size=9, color="808080")
        ws.row_dimensions[r].height = 62
    style_body(ws, 4, 6, 1, 3, stripe=False)
    for r in range(4, 7):
        ws.cell(r, 2).font = Font(name="Calibri", size=11, bold=True)
        ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 6
    ws.column_dimensions["B"].width = 95
    ws.column_dimensions["C"].width = 34

    # ---- 7. Recommendations -----------------------------------------------
    ws = wb.create_sheet("Recommendations")
    ws["A1"] = "RECOMMENDATIONS & IMPLEMENTATION TIMELINE"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:I1")
    rm = rec_wb["Recommendation Matrix"]
    rows = [tuple(rm.cell(r, c).value for c in range(1, 10)) for r in range(2, rm.max_row + 1)]
    style_header(ws, 3, 9, height=32)
    for i, h in enumerate([rm.cell(1, c).value for c in range(1, 10)], 1):
        ws.cell(3, i, h)
    r = 3
    for data in rows:
        r += 1
        for i, v in enumerate(data, 1):
            cell = ws.cell(r, i, v)
            cell.font = Font(name="Calibri", size=10, bold=(i == 1))
            cell.border = BORDER
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        if (r - 3) % 2 == 0:
            for c in range(1, 10):
                ws.cell(r, c).fill = SUB_FILL
        ws.row_dimensions[r].height = 58
    # Yellow->Green priority scale for priority column 4 (1=low, 5=high)
    if "I4" in ws.conditional_formatting:
        del ws.conditional_formatting["I4"]
    if r >= 6:
        ws.conditional_formatting.add(f"I4:I{r}", CellIsRule(
        operator="between", formula=[1, 5], fill=GREEN_FILL))

    tl_start = r + 2
    ws.cell(tl_start, 1, "IMPLEMENTATION TIMELINE").font = Font(name="Calibri", size=11, bold=True)
    ws.cell(tl_start, 1).fill = ACC_FILL
    ws.merge_cells(start_row=tl_start, start_column=1, end_row=tl_start, end_column=5)
    it = rec_wb["Implementation Timeline"]
    style_header(ws, tl_start + 1, 5, height=32)
    for i, h in enumerate([it.cell(1, c).value for c in range(1, 6)], 1):
        ws.cell(tl_start + 1, i, h)
    rr = tl_start + 1
    for data in [tuple(it.cell(row, c).value for c in range(1, 6))
                 for row in range(2, it.max_row + 1)]:
        rr += 1
        for i, v in enumerate(data, 1):
            cell = ws.cell(rr, i, v)
            cell.font = Font(name="Calibri", size=10, bold=(i == 1))
            cell.border = BORDER
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        if (rr - tl_start - 1) % 2 == 0:
            for c in range(1, 6):
                ws.cell(rr, c).fill = SUB_FILL
        ws.row_dimensions[rr].height = 46
    for c, w in zip("ABCDEFGHI", [46, 26, 26, 26, 22, 34, 30, 30, 11]):
        ws.column_dimensions[c].width = w
    ws.freeze_panes = "A4"

    # ---- 8. Data Source ---------------------------------------------------
    ws = wb.create_sheet("Data Source")
    ws["A1"] = "DATA SOURCE & REFRESH INFO"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:C1")
    refresh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    info = [
        ("Source dataset", rc.get("source", "nudratabbas/global-ads-performance-google-meta-tiktok (Kaggle, CC0)")),
        ("Clean CSV", os.path.relpath(CSV_PATH, BASE_DIR)),
        ("EDA findings", os.path.relpath(EDA_PATH, BASE_DIR)),
        ("Root cause findings", os.path.relpath(RC_PATH, BASE_DIR)),
        ("Recommendation matrix", os.path.relpath(REC_PATH, BASE_DIR)),
        ("Campaign rows", f"{base['rows']:,}"),
        ("Date range", f"{df['date'].min()} to {df['date'].max()}"),
        ("Missing values / duplicates", f"{base['missing_values']} / {base['duplicates']}"),
        ("Outlier rows flagged (IQR)", f"{eda['outliers']['total_rows']} ({eda['outliers']['method']})"),
        ("Refresh date", refresh),
        ("Generated by", "src/05_dashboard.py"),
        ("Contact", "Analysis Team - Growth Marketing"),
    ]
    style_header(ws, 3, 2)
    ws.cell(3, 1, "Field")
    ws.cell(3, 2, "Value")
    end = put_table(ws, 3, ["Field", "Value"], info, {}, stripe=True)
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 92

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    wb.save(OUT_PATH)

    print("=" * 62)
    print("FINAL DASHBOARD - SUMMARY")
    print("=" * 62)
    print(f"Output          : {OUT_PATH}")
    print(f"Rows            : {base['rows']:,}  ({df['date'].min()} to {df['date'].max()})")
    print(f"Total Spend     : ${total_spend:,.0f}")
    print(f"Total Revenue   : ${base['revenue']:,.0f}")
    print(f"Net Profit      : ${total_profit:,.0f}")
    print(f"Blended ROAS    : {base['roas']:.2f}x")
    print(f"Conversions     : {base['conversions']:,}")
    print(f"Profitable Rate : {base['profitable_pct']:.1f}%")
    print(f"Unprofitable    : {base['unprofitable_campaigns']} campaigns, ${total_loss:,.0f}")
    print(f"Platforms       : " + ", ".join(
        f"{r.platform} {r.Spend_pct * 100:.1f}%/{r.ROAS:.2f}x" for _, r in plat.iterrows()))
    print(f"Monthly ROAS    : Jun {mon['ROAS_avg'].min():.2f}x (low) -> "
          f"Dec {mon['ROAS_avg'].max():.2f}x (high)")
    print(f"Sheets ({len(wb.sheetnames)})   : {', '.join(wb.sheetnames)}")
    print("=" * 62)


if __name__ == "__main__":
    main()
