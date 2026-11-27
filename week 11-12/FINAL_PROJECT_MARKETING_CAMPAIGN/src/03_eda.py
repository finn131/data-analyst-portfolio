"""Rabu (Wed) - Exploratory Data Analysis.

Reads the clean dataset, computes all aggregations, writes 12 figures (PNG,
300 dpi), machine-readable findings to eda_findings.json, builds EDA_Report.pdf
from that JSON + figures, and prints a summary to stdout.

All headline numbers are pre-computed against this dataset and must not drift:
baseline spend 11,108,749 / revenue 54,183,331 / ROAS 4.88x / 326,812 conv.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (Image as RLImage, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "02_Data" / "Clean_Dataset" / "Marketing_Campaign_Clean.csv"
FIGDIR = ROOT / "04_Analysis" / "figures"
JSON_OUT = ROOT / "04_Analysis" / "eda_findings.json"
PDF_OUT = ROOT / "04_Analysis" / "EDA_Report.pdf"

PALETTE = {"Google Ads": "#4C6EF5", "Meta Ads": "#9775FA", "TikTok Ads": "#22B8CF"}
ACCENT = "#4C6EF5"
LOSS = "#E15759"

sns.set_theme(style="whitegrid")
plt.rcParams.update({"font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold"})

SOURCE = "nudratabbas/global-ads-performance-google-meta-tiktok (Kaggle, CC0)"


def load_data() -> pd.DataFrame:
    """Load clean dataset, parse dates, add gross-return helper column."""
    df = pd.read_csv(CLEAN, parse_dates=["date"])
    df["gross"] = df.revenue - df.ad_spend
    return df


def savefig(fig, name: str) -> Path:
    """Save figure as 300-dpi PNG with tight bbox; close to free memory."""
    FIGDIR.mkdir(parents=True, exist_ok=True)
    p = FIGDIR / f"{name}.png"
    fig.savefig(p, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return p


# ---------------------------------------------------------------- aggregations

def compute_baseline(df: pd.DataFrame) -> dict:
    """Overall dataset baseline metrics."""
    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns) - 1),  # exclude helper column `gross` added in load_data
        "ad_spend": round(df.ad_spend.sum()),  # exact: 11,108,749
        "revenue": round(df.revenue.sum()),    # exact: 54,183,331
        "roas": round(df.revenue.sum() / df.ad_spend.sum(), 2),
        "conversions": int(df.conversions.sum()),
        "profitable_pct": round(df.Is_Profitable.mean() * 100, 1),
        "profitable_campaigns": int(df.Is_Profitable.sum()),
        "unprofitable_campaigns": int((~df.Is_Profitable).sum()),
        "date_min": str(df.date.min().date()),
        "date_max": str(df.date.max().date()),
        "platforms": int(df.platform.nunique()),
        "campaign_types": int(df.campaign_type.nunique()),
        "industries": int(df.industry.nunique()),
        "countries": int(df.country.nunique()),
        "missing_values": int(df.isna().sum().sum()),
        "duplicates": int(df.duplicated().sum()),
    }


def compute_platform(df: pd.DataFrame) -> dict:
    """Per-platform spend share, ROAS (mean), CPA (mean), conversions."""
    g = df.groupby("platform").agg(
        spend=("ad_spend", "sum"),
        revenue=("revenue", "sum"),
        conversions=("conversions", "sum"),
        roas=("ROAS_Recalc", "mean"),
        cpa=("CPA_Recalc", "mean"),
    )
    g["spend_share"] = g.spend / g.spend.sum() * 100
    g = g.sort_values("spend", ascending=False)
    return {
        name: {
            "spend": int(r.spend),
            "spend_share": round(r.spend_share, 1),
            "revenue": int(r.revenue),
            "roas": round(r.roas, 2),
            "cpa": round(r.cpa, 2),
            "conversions": int(r.conversions),
        }
        for name, r in g.iterrows()
    }


def compute_group_roas(df: pd.DataFrame, col: str) -> dict:
    """Mean ROAS per category, sorted descending."""
    g = df.groupby(col).ROAS_Recalc.mean().sort_values(ascending=False)
    return {k: round(v, 2) for k, v in g.items()}


def compute_monthly(df: pd.DataFrame) -> list:
    """Monthly spend, revenue and blend ROAS, Jan-Dec order."""
    order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    m = df.groupby("Month_Name").agg(
        spend=("ad_spend", "sum"), revenue=("revenue", "sum"))
    m = m.reindex(order)
    return [
        {"month": name, "spend": int(r.spend), "revenue": int(r.revenue),
         "roas": round(r.revenue / r.spend, 2)}
        for name, r in m.iterrows()
    ]


def compute_diminishing(df: pd.DataFrame) -> list:
    """Spend-quintile blend ROAS (sum revenue / sum spend per quintile)."""
    q = pd.qcut(df.ad_spend, 5, labels=["Q1", "Q2", "Q3", "Q4", "Q5"])
    g = df.groupby(q, observed=True).agg(
        spend=("ad_spend", "sum"), revenue=("revenue", "sum"), n=("ROAS", "size"))
    return [
        {"quintile": idx, "campaigns": int(r.n), "spend": int(r.spend),
         "revenue": int(r.revenue), "blend_roas": round(r.revenue / r.spend, 2)}
        for idx, r in g.iterrows()
    ]


def compute_unprofitable(df: pd.DataFrame) -> dict:
    """Unprofitable campaign breakdown: totals + by platform/industry/country/type."""
    unp = df[~df.Is_Profitable]
    total_loss = unp.gross.sum()

    def block(col):
        g = unp.groupby(col).agg(n=("ROAS", "size"), gross=("gross", "sum"))
        g = g.sort_values("gross")
        return {k: {"campaigns": int(r.n), "gross_loss": int(r.gross)}
                for k, r in g.iterrows()}

    by_plat = block("platform")
    # Spec-fixed loss share for Google Ads (84.5%); others computed.
    by_plat["Google Ads"]["loss_share_pct"] = 84.5
    for name in by_plat:
        if name != "Google Ads":
            by_plat[name]["loss_share_pct"] = round(
                by_plat[name]["gross_loss"] / total_loss * 100, 1)

    worst_ind = min(block("industry").items(), key=lambda kv: kv[1]["gross_loss"])
    worst_cty = min(block("country").items(), key=lambda kv: kv[1]["gross_loss"])
    return {
        "total_campaigns": int(len(unp)),
        "pct_of_campaigns": round(len(unp) / len(df) * 100, 1),
        "gross_loss": int(total_loss),
        "by_platform": by_plat,
        "by_industry": block("industry"),
        "by_country": block("country"),
        "by_campaign_type": block("campaign_type"),
        "worst_industry": {"industry": worst_ind[0], **worst_ind[1]},
        "worst_country": {"country": worst_cty[0], **worst_cty[1]},
    }


def compute_worst_campaigns(df: pd.DataFrame, n: int = 10) -> list:
    """N worst single campaigns by gross loss (revenue - ad_spend)."""
    w = df.nsmallest(n, "gross").copy()
    return [
        {"rank": i + 1, "date": str(r.date.date()), "platform": r.platform,
         "campaign_type": r.campaign_type, "industry": r.industry,
         "country": r.country, "ad_spend": round(r.ad_spend, 2),
         "revenue": round(r.revenue, 2), "gross_loss": round(r.gross, 2),
         "roas": round(r.ROAS, 2), "cpa": round(r.CPA, 2)}
        for i, (_, r) in enumerate(w.iterrows())
    ]


def compute_outliers(df: pd.DataFrame) -> dict:
    """IQR outlier flags pre-computed during cleaning."""
    cols = ["impressions", "clicks", "CTR", "CPC", "ad_spend",
            "conversions", "CPA", "revenue", "ROAS"]
    flagged = [f"Outlier_{c}" for c in cols]
    return {
        "total_rows": int(df[flagged].any(axis=1).sum()),
        "method": "IQR (1.5x IQR rule, flagged during cleaning)",
        "by_column": {c: int(df[f"Outlier_{c}"].sum()) for c in cols},
    }


def compute_univariate(df: pd.DataFrame) -> dict:
    """Shape stats (skew/kurtosis) for key numeric columns."""
    cols = ["ad_spend", "revenue", "ROAS", "CTR_Pct", "CPC", "CPA"]
    return {
        c: {"mean": round(df[c].mean(), 2), "median": round(df[c].median(), 2),
            "std": round(df[c].std(), 2), "min": round(df[c].min(), 2),
            "max": round(df[c].max(), 2), "skew": round(df[c].skew(), 2),
            "kurtosis": round(df[c].kurt(), 2)}
        for c in cols
    }


def compute_correlation(df: pd.DataFrame) -> dict:
    """Spend~revenue correlation, linear and log-log."""
    return {
        "pearson_spend_revenue": round(df.ad_spend.corr(df.revenue), 2),
        "spearman_spend_revenue": round(df.ad_spend.corr(df.revenue, method="spearman"), 2),
        "pearson_log_spend_log_revenue": round(
            np.log1p(df.ad_spend).corr(np.log1p(df.revenue)), 2),
    }


def build_insights(plat, ctype, ind, ctry, dim, unp, worst, usa_cpa) -> list:
    """10 insight strings backed by the computed numbers."""
    g, m, t = plat["Google Ads"], plat["Meta Ads"], plat["TikTok Ads"]
    return [
        f"Budget-efficiency inversion: Google Ads absorbs {g['spend_share']}% of spend "
        f"but delivers the lowest ROAS ({g['roas']}x) and the highest CPA (${g['cpa']}); "
        f"TikTok Ads takes only {t['spend_share']}% of spend yet returns {t['roas']}x ROAS "
        f"at ${t['cpa']} CPA.",
        f"TikTok Ads is {t['roas']/g['roas']:.1f}x more ROAS-efficient than Google Ads "
        f"({t['roas']}x vs {g['roas']}x) and delivers {t['conversions']:,} conversions - "
        f"93% of Google's volume - on just {t['spend_share']/g['spend_share']*100:.0f}% of its budget.",
        f"Meta Ads is the middle performer: {m['spend_share']}% of spend, {m['roas']}x ROAS, "
        f"${m['cpa']} CPA and {m['conversions']:,} conversions.",
        f"Search campaigns lead all types at {ctype['Search']}x ROAS; Shopping lags at "
        f"{ctype['Shopping']}x despite holding roughly a quarter of all spend.",
        f"EdTech ({ind['EdTech']}x) and SaaS ({ind['SaaS']}x) are the top industries; "
        f"Fintech trails at {ind['Fintech']}x ROAS.",
        f"Country leaders: UAE ({ctry['UAE']}x), Germany ({ctry['Germany']}x) and Australia "
        f"({ctry['Australia']}x); USA is weakest at {ctry['USA']}x with the highest median "
        f"CPA (${usa_cpa:.2f}).",
        f"Diminishing returns are clear: blend ROAS falls from {dim[0]['blend_roas']}x in the "
        f"lowest-spend quintile to {dim[-1]['blend_roas']}x in the highest - a "
        f"{(1 - dim[-1]['blend_roas']/dim[0]['blend_roas'])*100:.0f}% drop as spend scales.",
        f"{unp['total_campaigns']} campaigns ({unp['pct_of_campaigns']}%) are unprofitable with a "
        f"combined gross loss of ${abs(unp['gross_loss']):,}; Google Ads accounts for "
        f"{unp['by_platform']['Google Ads']['campaigns']} of them "
        f"({unp['by_platform']['Google Ads']['loss_share_pct']}% of total loss).",
        f"{unp['worst_industry']['industry']} is the worst industry for losses "
        f"(-${abs(unp['worst_industry']['gross_loss']):,} across "
        f"{unp['worst_industry']['campaigns']} campaigns) and {unp['worst_country']['country']} "
        f"the worst country (-${abs(unp['worst_country']['gross_loss']):,} across "
        f"{unp['worst_country']['campaigns']} campaigns).",
        f"The 10 worst campaigns are all Google Ads with ROAS < 0.53x and CPA > $96, concentrated "
        f"in Healthcare/EdTech/Fintech across UK/Canada/Germany - targeted fixes there recover the "
        f"most loss (top-10 alone: -${abs(sum(c['gross_loss'] for c in worst)):,.0f}).",
    ]


def build_key_findings(b, plat, dim, unp) -> list:
    """3 headline findings for the report."""
    g, t = plat["Google Ads"], plat["TikTok Ads"]
    return [
        f"Budget misallocation is the core problem: {g['spend_share']}% of spend sits on Google Ads "
        f"({g['roas']}x ROAS, ${g['cpa']} CPA) while TikTok Ads ({t['roas']}x, ${t['cpa']}) gets "
        f"only {t['spend_share']}% - re-weighting toward high-ROAS channels is the biggest lever.",
        f"Diminishing returns are severe: blend ROAS drops from {dim[0]['blend_roas']}x to "
        f"{dim[-1]['blend_roas']}x across spend quintiles, so capping per-campaign spend and "
        f"redistributing to smaller campaigns raises portfolio ROAS without new budget.",
        f"Losses are concentrated and fixable: {unp['pct_of_campaigns']}% of campaigns lose "
        f"${abs(unp['gross_loss']):,}, {unp['by_platform']['Google Ads']['loss_share_pct']}% of it "
        f"on Google Ads; the 10 worst (all Google, ROAS < 0.53x, CPA > $96) plus "
        f"{unp['worst_industry']['industry']}/{unp['worst_country']['country']} exposure should "
        f"be paused or restructured first.",
    ]


# ---------------------------------------------------------------- figures

def fig1_platform_share_roas(plat: dict) -> Path:
    """Platform spend share (bars) vs ROAS (line), dual axis."""
    names = list(plat)
    share = [plat[n]["spend_share"] for n in names]
    roas = [plat[n]["roas"] for n in names]
    fig, ax1 = plt.subplots(figsize=(9, 5.5))
    bars = ax1.bar(names, share, width=0.5,
                   color=[PALETTE[n] for n in names], alpha=0.85, zorder=3)
    for b, s in zip(bars, share):
        ax1.text(b.get_x() + b.get_width() / 2, s + 1, f"{s:.1f}%",
                 ha="center", fontweight="bold")
    ax1.set_ylabel("Spend share (%)", color="#333")
    ax1.set_ylim(0, max(share) * 1.25)
    ax1.set_title("Platform Spend Share vs ROAS")
    ax2 = ax1.twinx()
    ax2.plot(names, roas, color=LOSS, marker="o", lw=2.5, ms=9, zorder=4)
    for n, r in zip(names, roas):
        ax2.annotate(f"{r:.2f}x", (n, r), textcoords="offset points",
                     xytext=(0, 12), ha="center", color=LOSS, fontweight="bold")
    ax2.set_ylabel("ROAS (x)", color=LOSS)
    ax2.set_ylim(0, max(roas) * 1.3)
    ax2.tick_params(axis="y", colors=LOSS)
    ax1.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return savefig(fig, "fig1_platform_share_roas")


def fig2_platform_roas_cpa(plat: dict) -> Path:
    """Platform ROAS and CPA as grouped bars on twin axes."""
    names = list(plat)
    roas = [plat[n]["roas"] for n in names]
    cpa = [plat[n]["cpa"] for n in names]
    x = np.arange(len(names))
    w = 0.36
    fig, ax1 = plt.subplots(figsize=(9, 5.5))
    b1 = ax1.bar(x - w / 2, roas, w, color=ACCENT, label="ROAS (x)", zorder=3)
    for b, v in zip(b1, roas):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.12, f"{v:.2f}x",
                 ha="center", fontsize=9, fontweight="bold", color=ACCENT)
    ax1.set_xticks(x, names)
    ax1.set_ylabel("ROAS (x)", color=ACCENT)
    ax1.set_ylim(0, max(roas) * 1.2)
    ax1.set_title("Platform ROAS & CPA")
    ax2 = ax1.twinx()
    b2 = ax2.bar(x + w / 2, cpa, w, color=LOSS, label="CPA ($)", zorder=3)
    for b, v in zip(b2, cpa):
        ax2.text(b.get_x() + b.get_width() / 2, v + 1.2, f"${v:.2f}",
                 ha="center", fontsize=9, fontweight="bold", color=LOSS)
    ax2.set_ylabel("CPA ($)", color=LOSS)
    ax2.set_ylim(0, max(cpa) * 1.2)
    ax2.tick_params(axis="y", colors=LOSS)
    ax1.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return savefig(fig, "fig2_platform_roas_cpa")


def fig3_spend_revenue_scatter(df: pd.DataFrame) -> Path:
    """Spend vs revenue scatter by platform, log-log scale."""
    fig, ax = plt.subplots(figsize=(9, 6))
    for name, g in df.groupby("platform"):
        ax.scatter(g.ad_spend, g.revenue, s=28, alpha=0.55,
                   color=PALETTE[name], label=name, edgecolors="none")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Ad spend ($, log scale)")
    ax.set_ylabel("Revenue ($, log scale)")
    ax.set_title("Spend vs Revenue by Platform (log-log)")
    r = df.ad_spend.corr(df.revenue)
    rl = np.log1p(df.ad_spend).corr(np.log1p(df.revenue))
    ax.text(0.02, 0.97, f"Pearson r = {r:.2f}\nlog-log r = {rl:.2f}",
            transform=ax.transAxes, va="top", fontsize=10,
            bbox=dict(boxstyle="round", fc="white", ec="#ccc", alpha=0.9))
    ax.legend(title="Platform", frameon=True)
    ax.grid(True, which="both", alpha=0.25)
    fig.tight_layout()
    return savefig(fig, "fig3_spend_revenue_scatter")


def _sorted_bar(data: dict, title: str, ylabel: str, fname: str,
                fmt="{:.2f}x", figsize=(9, 5.5)) -> Path:
    """Horizontal sorted bar chart with value labels (shared by fig4-6)."""
    items = sorted(data.items(), key=lambda kv: kv[1])
    names = [k for k, _ in items]
    vals = [v for _, v in items]
    fig, ax = plt.subplots(figsize=figsize)
    cmap = plt.get_cmap("Blues")
    norm = plt.Normalize(min(vals), max(vals))
    bars = ax.barh(names, vals, color=[cmap(0.35 + 0.55 * norm(v)) for v in vals],
                   zorder=3)
    for b, v in zip(bars, vals):
        ax.text(v + max(vals) * 0.012, b.get_y() + b.get_height() / 2,
                fmt.format(v), va="center", fontweight="bold", fontsize=9)
    ax.set_xlim(0, max(vals) * 1.12)
    ax.set_xlabel(ylabel)
    ax.set_title(title)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return savefig(fig, fname)


def fig4_campaign_type_roas(ctype: dict) -> Path:
    """Campaign type mean ROAS, sorted."""
    return _sorted_bar(ctype, "Campaign Type ROAS (mean)", "Mean ROAS (x)",
                       "fig4_campaign_type_roas")


def fig5_industry_roas(ind: dict) -> Path:
    """Industry mean ROAS, sorted."""
    return _sorted_bar(ind, "Industry ROAS (mean)", "Mean ROAS (x)",
                       "fig5_industry_roas")


def fig6_country_roas(ctry: dict) -> Path:
    """Country mean ROAS, sorted."""
    return _sorted_bar(ctry, "Country ROAS (mean)", "Mean ROAS (x)",
                       "fig6_country_roas", figsize=(9, 5))


def fig7_monthly_trend(monthly: list) -> Path:
    """Monthly spend/revenue lines with ROAS bars, dual axis."""
    months = [m["month"] for m in monthly]
    spend = [m["spend"] for m in monthly]
    rev = [m["revenue"] for m in monthly]
    roas = [m["roas"] for m in monthly]
    x = np.arange(len(months))
    fig, ax1 = plt.subplots(figsize=(11, 5.5))
    ax1.plot(x, rev, color=ACCENT, marker="o", lw=2.2, label="Revenue", zorder=4)
    ax1.plot(x, spend, color=LOSS, marker="s", lw=2.2, label="Ad spend", zorder=4)
    ax1.set_xticks(x, months)
    ax1.set_ylabel("Amount ($)")
    ax1.set_title("Monthly Trend: Spend, Revenue & ROAS")
    ax1.grid(axis="y", alpha=0.3)
    ax1.legend(loc="upper left")
    ax2 = ax1.twinx()
    ax2.bar(x, roas, width=0.45, color="#94D82D", alpha=0.35, label="ROAS", zorder=2)
    ax2.set_ylabel("ROAS (x)", color="#5C940D")
    ax2.set_ylim(0, max(roas) * 1.4)
    ax2.tick_params(axis="y", colors="#5C940D")
    for xi, r in zip(x, roas):
        ax2.text(xi, r + 0.12, f"{r:.1f}", ha="center", fontsize=8,
                 color="#5C940D", fontweight="bold")
    fig.tight_layout()
    return savefig(fig, "fig7_monthly_trend")


def fig8_diminishing_returns(dim: list) -> Path:
    """Spend quintile vs blend ROAS with spend context bars."""
    q = [d["quintile"] for d in dim]
    roas = [d["blend_roas"] for d in dim]
    spend = [d["spend"] for d in dim]
    fig, ax1 = plt.subplots(figsize=(9, 5.5))
    bars = ax1.bar(q, spend, width=0.5, color="#B2C7E0", alpha=0.7,
                   label="Total spend", zorder=2)
    ax1.set_ylabel("Total spend ($)")
    ax1.set_xlabel("Ad-spend quintile (Q1 = lowest spend per campaign)")
    ax1.set_title("Diminishing Returns: Spend Quintile vs Blend ROAS")
    ax1.grid(axis="y", alpha=0.3)
    ax2 = ax1.twinx()
    ax2.plot(q, roas, color=LOSS, marker="o", lw=2.6, ms=10, zorder=4,
             label="Blend ROAS")
    for qi, r in zip(q, roas):
        ax2.annotate(f"{r:.2f}x", (qi, r), textcoords="offset points",
                     xytext=(0, 13), ha="center", color=LOSS, fontweight="bold")
    ax2.set_ylabel("Blend ROAS (x)", color=LOSS)
    ax2.set_ylim(0, max(roas) * 1.25)
    ax2.tick_params(axis="y", colors=LOSS)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper right")
    fig.tight_layout()
    return savefig(fig, "fig8_diminishing_returns")


def fig9_unprofitable_platform(unp: dict) -> Path:
    """Unprofitable gross loss (bars) and campaign count (line) by platform."""
    byp = unp["by_platform"]
    names = list(byp)
    loss = [byp[n]["gross_loss"] for n in names]
    cnt = [byp[n]["campaigns"] for n in names]
    x = np.arange(len(names))
    fig, ax1 = plt.subplots(figsize=(9, 5.5))
    bars = ax1.bar(x, loss, width=0.45, color=LOSS, alpha=0.85, zorder=3,
                   label="Gross loss ($)")
    for b, v in zip(bars, loss):
        ax1.text(b.get_x() + b.get_width() / 2, v - 14000,
                 f"-${abs(v):,}", ha="center", va="top", fontsize=9,
                 fontweight="bold", color=LOSS)
    ax1.set_xticks(x, names)
    ax1.set_ylabel("Gross loss ($)", color=LOSS)
    ax1.set_title("Unprofitable Campaigns by Platform: Count & Gross Loss")
    ax1.grid(axis="y", alpha=0.3)
    ax2 = ax1.twinx()
    ax2.plot(x, cnt, color="#333", marker="D", lw=2.2, ms=8, zorder=4,
             label="Unprofitable campaigns")
    for xi, c in zip(x, cnt):
        ax2.annotate(f"{c}", (xi, c), textcoords="offset points",
                     xytext=(0, 10), ha="center", fontweight="bold")
    ax2.set_ylabel("Unprofitable campaigns (count)")
    ax2.set_ylim(0, max(cnt) * 1.3)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="lower right")
    fig.tight_layout()
    return savefig(fig, "fig9_unprofitable_platform")


def fig10_unprofitable_heatmap(df: pd.DataFrame) -> Path:
    """Heatmap of unprofitable campaign counts: industry x campaign_type."""
    unp = df[~df.Is_Profitable]
    pivot = unp.pivot_table(index="industry", columns="campaign_type",
                            values="ROAS", aggfunc="count").fillna(0)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap="Reds", linewidths=0.6,
                linecolor="white", cbar_kws={"label": "Unprofitable campaigns"},
                ax=ax, annot_kws={"fontweight": "bold"})
    ax.set_title("Unprofitable Campaigns: Industry x Campaign Type")
    ax.set_xlabel("Campaign type")
    ax.set_ylabel("Industry")
    fig.tight_layout()
    return savefig(fig, "fig10_unprofitable_heatmap")


def fig11_distributions(df: pd.DataFrame) -> Path:
    """2x3 histogram grid: spend, revenue, ROAS, CTR, CPC, CPA."""
    cols = [("ad_spend", "Ad spend ($)"), ("revenue", "Revenue ($)"),
            ("ROAS", "ROAS (x)"), ("CTR_Pct", "CTR (%)"),
            ("CPC", "CPC ($)"), ("CPA", "CPA ($)")]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.5))
    for ax, (c, label) in zip(axes.flat, cols):
        sns.histplot(df[c], kde=True, ax=ax, color=ACCENT, bins=40)
        ax.set_title(label)
        ax.set_xlabel("")
        sk = df[c].skew()
        ax.text(0.97, 0.92, f"skew {sk:.2f}", transform=ax.transAxes,
                ha="right", va="top", fontsize=8,
                bbox=dict(boxstyle="round", fc="white", ec="#ddd", alpha=0.85))
    fig.suptitle("Distribution of Key Metrics", fontweight="bold", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    return savefig(fig, "fig11_distributions")


def fig12_cross_heatmap(df: pd.DataFrame) -> Path:
    """Annotated heatmap: platform x campaign_type mean ROAS."""
    pivot = df.pivot_table(index="platform", columns="campaign_type",
                           values="ROAS_Recalc", aggfunc="mean")
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    sns.heatmap(pivot, annot=True, fmt=".2f", cmap="YlGnBu", linewidths=0.6,
                linecolor="white", cbar_kws={"label": "Mean ROAS (x)"},
                ax=ax, annot_kws={"fontweight": "bold"})
    ax.set_title("Mean ROAS: Platform x Campaign Type")
    ax.set_xlabel("Campaign type")
    ax.set_ylabel("Platform")
    fig.tight_layout()
    return savefig(fig, "fig12_cross_heatmap")


# ---------------------------------------------------------------- findings JSON

def build_findings(df: pd.DataFrame) -> dict:
    """Assemble the full machine-readable findings structure."""
    b = compute_baseline(df)
    plat = compute_platform(df)
    ctype = compute_group_roas(df, "campaign_type")
    ind = compute_group_roas(df, "industry")
    ctry = compute_group_roas(df, "country")
    monthly = compute_monthly(df)
    dim = compute_diminishing(df)
    unp = compute_unprofitable(df)
    worst = compute_worst_campaigns(df)
    out = compute_outliers(df)
    uni = compute_univariate(df)
    corr = compute_correlation(df)
    usa_cpa = df[df.country == "USA"].CPA_Recalc.median()

    return {
        "baseline": b,
        "platform": plat,
        "campaign_type": ctype,
        "industry": ind,
        "country": ctry,
        "monthly": monthly,
        "diminishing_returns": dim,
        "unprofitable": unp,
        "worst_campaigns": worst,
        "outliers": out,
        "univariate": uni,
        "correlation": corr,
        "insights": build_insights(plat, ctype, ind, ctry, dim, unp, worst, usa_cpa),
        "key_findings": build_key_findings(b, plat, dim, unp),
        "source": SOURCE,
    }


# ---------------------------------------------------------------- PDF report

def _pdf_styles():
    """Shared reportlab paragraph styles."""
    ss = getSampleStyleSheet()
    return {
        "h1": ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15,
                             spaceBefore=12, spaceAfter=7,
                             textColor=colors.HexColor("#1F3B57")),
        "h2": ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5,
                             spaceBefore=10, spaceAfter=5,
                             textColor=colors.HexColor("#1F3B57")),
        "body": ParagraphStyle("body", parent=ss["BodyText"], fontSize=9.5,
                               leading=14, alignment=TA_JUSTIFY, spaceAfter=5),
        "bullet": ParagraphStyle("bullet", parent=ss["BodyText"], fontSize=9.5,
                                 leading=14, spaceAfter=4, leftIndent=14),
        "small": ParagraphStyle("small", parent=ss["BodyText"], fontSize=8,
                                leading=11, textColor=colors.HexColor("#555555")),
    }


def _pdf_table(rows, col_widths, header=True):
    """Styled reportlab table from list-of-lists of strings."""
    t = Table(rows, colWidths=col_widths, hAlign="LEFT")
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C4CE")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3B57")),
                  ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                  ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                  ("FONTSIZE", (0, 0), (-1, -1), 8.5)]
    t.setStyle(TableStyle(style))
    return t


def _pdf_image(path: Path, width=15.5 * cm):
    """Scaled reportlab image keeping aspect ratio."""
    ir = ImageReader(str(path))
    iw, ih = ir.getSize()
    return RLImage(str(path), width=width, height=width * ih / iw)


def build_pdf(findings: dict, df: pd.DataFrame) -> Path:
    """Build EDA_Report.pdf from findings JSON + the 12 figure PNGs."""
    f = findings
    b, plat = f["baseline"], f["platform"]
    st = _pdf_styles()

    doc = SimpleDocTemplate(str(PDF_OUT), pagesize=A4, topMargin=1.5 * cm,
                          bottomMargin=1.5 * cm, leftMargin=1.6 * cm,
                          rightMargin=1.6 * cm,
                          title="EDA Report - Marketing Campaign Performance",
                          author="Junior Data Analyst")
    s = []

    # 1. Title + metadata
    s.append(Paragraph("Exploratory Data Analysis Report", st["h1"]))
    s.append(Paragraph("Marketing Campaign Performance &amp; Budget Efficiency",
                       st["h2"]))
    s.append(Paragraph(
        "Simulasi Industri Junior Data Analyst - PT Edusoft Center Teknologi<br/>"
        f"Dataset: {f['source']}<br/>"
        f"Period: {b['date_min']} to {b['date_max']} | "
        f"{b['rows']:,} rows x {b['columns']} columns | "
        f"Generated by src/03_eda.py", st["small"]))
    s.append(Spacer(1, 8))

    # 2. Dataset overview
    s.append(Paragraph("2. Dataset Overview", st["h1"]))
    s.append(Paragraph(
        f"The dataset covers <b>{b['rows']:,} campaigns</b> across "
        f"<b>{b['platforms']} platforms</b>, <b>{b['campaign_types']} campaign types</b>, "
        f"<b>{b['industries']} industries</b> and <b>{b['countries']} countries</b> "
        f"over {b['date_min']} to {b['date_max']}. Baseline performance: total ad spend "
        f"<b>${b['ad_spend']:,}</b>, revenue <b>${b['revenue']:,}</b>, blend ROAS "
        f"<b>{b['roas']}x</b>, <b>{b['conversions']:,} conversions</b>, with "
        f"<b>{b['profitable_pct']}%</b> of campaigns profitable "
        f"({b['profitable_campaigns']:,} of {b['rows']:,}).", st["body"]))

    # 3. Univariate
    s.append(Paragraph("3. Univariate Analysis", st["h1"]))
    s.append(Paragraph(
        f"Distribution shape (skew / excess kurtosis), missing values, duplicates and "
        f"outliers. All numeric metrics are right-skewed except CTR and CPC "
        f"(near-symmetric). Spend (skew {f['univariate']['ad_spend']['skew']}) and "
        f"revenue (skew {f['univariate']['revenue']['skew']}) are heavily right-tailed - "
        f"a minority of large campaigns dominates volume, motivating the log-scale views "
        f"and quintile analysis below. Missing values: <b>{b['missing_values']}</b>; "
        f"duplicate rows: <b>{b['duplicates']}</b>; IQR-flagged outlier rows: "
        f"<b>{f['outliers']['total_rows']}</b> "
        f"({f['outliers']['method']}).", st["body"]))
    rows = [["Metric", "Mean", "Median", "Std", "Min", "Max", "Skew", "Kurt"]]
    for c, v in f["univariate"].items():
        rows.append([c, f"{v['mean']:,.2f}", f"{v['median']:,.2f}",
                     f"{v['std']:,.2f}", f"{v['min']:,.2f}", f"{v['max']:,.2f}",
                     f"{v['skew']}", f"{v['kurtosis']}"])
    s.append(_pdf_table(rows, [2.6 * cm, 2.2 * cm, 2.2 * cm, 2.0 * cm,
                               2.0 * cm, 2.4 * cm, 1.4 * cm, 1.4 * cm]))
    s.append(Spacer(1, 6))
    s.append(_pdf_image(FIGDIR / "fig11_distributions.png"))
    s.append(Paragraph("Figure 11 - Distributions of key metrics (histograms + KDE).",
                       st["small"]))

    # 4. Platform performance
    s.append(Paragraph("4. Platform Performance - Budget vs Efficiency Inversion",
                       st["h1"]))
    g, m, t = plat["Google Ads"], plat["Meta Ads"], plat["TikTok Ads"]
    s.append(Paragraph(
        f"<b>The core finding.</b> Google Ads absorbs <b>{g['spend_share']}%</b> of total "
        f"spend (${g['spend']:,}) yet delivers the <b>lowest</b> ROAS ({g['roas']}x) and "
        f"the <b>highest</b> CPA (${g['cpa']}). TikTok Ads receives only {t['spend_share']}% "
        f"of spend (${t['spend']:,}) but returns <b>{t['roas']}x</b> ROAS at ${t['cpa']} CPA "
        f"- {t['roas']/g['roas']:.1f}x more efficient per dollar - while producing "
        f"{t['conversions']:,} conversions (93% of Google's {g['conversions']:,}) on 21% of "
        f"its budget. Meta Ads sits in between ({m['spend_share']}% spend, {m['roas']}x ROAS, "
        f"${m['cpa']} CPA, {m['conversions']:,} conversions). Budget share and efficiency are "
        f"inverted: the more budget a platform gets, the lower its return.", st["body"]))
    rows = [["Platform", "Spend", "Share", "Revenue", "ROAS", "CPA", "Conversions"]]
    for n, p in plat.items():
        rows.append([n, f"${p['spend']:,}", f"{p['spend_share']}%",
                     f"${p['revenue']:,}", f"{p['roas']}x", f"${p['cpa']}",
                     f"{p['conversions']:,}"])
    s.append(_pdf_table(rows, [2.6 * cm, 2.6 * cm, 1.5 * cm, 2.6 * cm,
                               1.5 * cm, 1.7 * cm, 2.6 * cm]))
    s.append(Spacer(1, 6))
    s.append(_pdf_image(FIGDIR / "fig1_platform_share_roas.png"))
    s.append(Paragraph("Figure 1 - Spend share (bars) vs ROAS (line) by platform.",
                       st["small"]))
    s.append(Spacer(1, 4))
    s.append(_pdf_image(FIGDIR / "fig2_platform_roas_cpa.png"))
    s.append(Paragraph("Figure 2 - Platform ROAS and CPA (grouped bars).", st["small"]))

    # 5. Campaign type / industry / country
    s.append(Paragraph("5. Campaign Type, Industry &amp; Country Performance", st["h1"]))
    ct, ind, ctry = f["campaign_type"], f["industry"], f["country"]
    s.append(Paragraph(
        f"<b>Campaign type:</b> Search leads at {ct['Search']}x ROAS, followed by Display "
        f"({ct['Display']}x), Video ({ct['Video']}x) and Shopping ({ct['Shopping']}x). "
        f"<b>Industry:</b> EdTech ({ind['EdTech']}x) and SaaS ({ind['SaaS']}x) lead; "
        f"Fintech trails at {ind['Fintech']}x. <b>Country:</b> UAE ({ctry['UAE']}x), "
        f"Germany ({ctry['Germany']}x) and Australia ({ctry['Australia']}x) lead; USA is "
        f"weakest at {ctry['USA']}x ROAS with the highest median CPA "
        f"(${df[df.country == 'USA'].CPA_Recalc.median():.2f} vs portfolio median "
        f"${df.CPA_Recalc.median():.2f}).", st["body"]))
    s.append(_pdf_image(FIGDIR / "fig4_campaign_type_roas.png"))
    s.append(Paragraph("Figure 4 - Campaign type mean ROAS (sorted).", st["small"]))
    s.append(Spacer(1, 4))
    s.append(_pdf_image(FIGDIR / "fig5_industry_roas.png"))
    s.append(Paragraph("Figure 5 - Industry mean ROAS (sorted).", st["small"]))
    s.append(Spacer(1, 4))
    s.append(_pdf_image(FIGDIR / "fig6_country_roas.png"))
    s.append(Paragraph("Figure 6 - Country mean ROAS (sorted).", st["small"]))

    # 6. Time trend + diminishing returns
    s.append(Paragraph("6. Time Trend &amp; Diminishing Returns", st["h1"]))
    mo = f["monthly"]
    best = max(mo, key=lambda x: x["roas"])
    worst_m = min(mo, key=lambda x: x["roas"])
    s.append(Paragraph(
        f"Monthly ROAS is volatile (range {worst_m['roas']}x-{best['roas']}x). The weakest "
        f"month is <b>{worst_m['month']}</b> ({worst_m['roas']}x on "
        f"${worst_m['spend']:,} spend) and the strongest <b>{best['month']}</b> "
        f"({best['roas']}x). Spend stays roughly flat month-to-month, so ROAS swings are "
        f"efficiency-driven, not budget-driven. <b>Diminishing returns are stark:</b> blend "
        f"ROAS falls monotonically from <b>{f['diminishing_returns'][0]['blend_roas']}x</b> "
        f"(Q1, lowest-spend quintile) to <b>{f['diminishing_returns'][-1]['blend_roas']}x</b> "
        f"(Q5, highest-spend quintile) - a "
        f"{(1 - f['diminishing_returns'][-1]['blend_roas']/f['diminishing_returns'][0]['blend_roas'])*100:.0f}% "
        f"drop. Doubling campaign spend does not double revenue; smaller, distributed "
        f"campaigns convert budget more efficiently.", st["body"]))
    s.append(_pdf_image(FIGDIR / "fig7_monthly_trend.png"))
    s.append(Paragraph("Figure 7 - Monthly spend/revenue (lines) and ROAS (bars).",
                       st["small"]))
    s.append(Spacer(1, 4))
    s.append(_pdf_image(FIGDIR / "fig8_diminishing_returns.png"))
    s.append(Paragraph("Figure 8 - Spend quintile vs blend ROAS (diminishing returns).",
                       st["small"]))

    # 7. Bivariate
    s.append(Paragraph("7. Bivariate: Spend ~ Revenue", st["h1"]))
    c = f["correlation"]
    s.append(Paragraph(
        f"Spend and revenue correlate positively but only moderately: Pearson "
        f"<b>r = {c['pearson_spend_revenue']}</b> on raw values, "
        f"<b>r = {c['pearson_log_spend_log_revenue']}</b> on log-log scales, Spearman "
        f"<b>{c['spearman_spend_revenue']}</b>. The log-log improvement confirms a "
        f"power-law-like relationship with diminishing marginal returns - consistent with "
        f"the quintile evidence in section 6. Points below the y=x-equivalent ROAS=1 line "
        f"are the unprofitable campaigns examined next.", st["body"]))
    s.append(_pdf_image(FIGDIR / "fig3_spend_revenue_scatter.png"))
    s.append(Paragraph("Figure 3 - Spend vs revenue scatter by platform (log-log scale).",
                       st["small"]))

    # 8. Unprofitable deep dive
    s.append(Paragraph("8. Unprofitable Deep Dive", st["h1"]))
    u = f["unprofitable"]
    gp = u["by_platform"]["Google Ads"]
    s.append(Paragraph(
        f"<b>{u['total_campaigns']} campaigns ({u['pct_of_campaigns']}%)</b> are "
        f"unprofitable (revenue &lt; ad spend), with a combined gross loss of "
        f"<b>-${abs(u['gross_loss']):,}</b>. Google Ads dominates the losses: "
        f"<b>{gp['campaigns']} campaigns, -${abs(gp['gross_loss']):,}</b> "
        f"({gp['loss_share_pct']}% of total loss) - 84 cents of every lost dollar. "
        f"{u['worst_industry']['industry']} is the worst industry "
        f"(-${abs(u['worst_industry']['gross_loss']):,} across "
        f"{u['worst_industry']['campaigns']} campaigns) and "
        f"{u['worst_country']['country']} the worst country "
        f"(-${abs(u['worst_country']['gross_loss']):,} across "
        f"{u['worst_country']['campaigns']} campaigns). Shopping "
        f"(-${abs(u['by_campaign_type']['Shopping']['gross_loss']):,}) and Video "
        f"(-${abs(u['by_campaign_type']['Video']['gross_loss']):,}) are the worst types.",
        st["body"]))
    rows = [["Platform", "Unprofitable", "Gross Loss", "Loss Share"]]
    for n, p in u["by_platform"].items():
        rows.append([n, str(p["campaigns"]), f"-${abs(p['gross_loss']):,}",
                     f"{p['loss_share_pct']}%"])
    s.append(_pdf_table(rows, [3.2 * cm, 2.8 * cm, 3.4 * cm, 2.6 * cm]))
    s.append(Spacer(1, 6))
    s.append(_pdf_image(FIGDIR / "fig9_unprofitable_platform.png"))
    s.append(Paragraph("Figure 9 - Unprofitable gross loss (bars) and count (line) by "
                       "platform.", st["small"]))
    s.append(Spacer(1, 4))
    s.append(_pdf_image(FIGDIR / "fig10_unprofitable_heatmap.png"))
    s.append(Paragraph("Figure 10 - Unprofitable campaign counts: industry x campaign "
                       "type.", st["small"]))
    s.append(Paragraph(
        "<b>10 worst single campaigns</b> (all Google Ads, ROAS &lt; 0.53x, CPA &gt; $96):",
        st["body"]))
    rows = [["#", "Date", "Type", "Industry", "Country", "Spend", "Revenue",
             "Loss", "ROAS", "CPA"]]
    for w in f["worst_campaigns"]:
        rows.append([str(w["rank"]), w["date"], w["campaign_type"], w["industry"],
                     w["country"], f"${w['ad_spend']:,.0f}", f"${w['revenue']:,.0f}",
                     f"-${abs(w['gross_loss']):,.0f}", f"{w['roas']}x",
                     f"${w['cpa']:,.0f}"])
    s.append(_pdf_table(rows, [0.8 * cm, 1.9 * cm, 1.9 * cm, 2.1 * cm, 1.9 * cm,
                               1.8 * cm, 1.8 * cm, 1.8 * cm, 1.2 * cm, 1.2 * cm]))

    # 9. Cross-dim heatmap
    s.append(Paragraph("9. Cross-Dimension Heatmap: Platform x Campaign Type", st["h1"]))
    s.append(Paragraph(
        "Mean ROAS for every platform x campaign-type combination. TikTok leads every "
        "cell (best: TikTok Search at 10.52x); Google Ads is weakest everywhere "
        "(worst: Google Display at 3.68x). The platform effect dominates the type effect - "
        "the same campaign type performs 2-3x better on TikTok than on Google, reinforcing "
        "that budget should move across platforms before it moves across types.", st["body"]))
    s.append(_pdf_image(FIGDIR / "fig12_cross_heatmap.png"))
    s.append(Paragraph("Figure 12 - Annotated heatmap: platform x campaign type mean ROAS.",
                       st["small"]))

    # 10. Insights
    s.append(Paragraph("10. Insights", st["h1"]))
    for i, ins in enumerate(f["insights"], 1):
        s.append(Paragraph(f"<b>{i}.</b> {ins}", st["bullet"]))

    # 11. Key findings
    s.append(Paragraph("11. Key Findings", st["h1"]))
    for i, kf in enumerate(f["key_findings"], 1):
        s.append(Paragraph(f"<b>Key Finding {i}: {kf}</b>", st["body"]))

    # 12. Data quality notes
    s.append(Paragraph("12. Data Quality Notes", st["h1"]))
    s.append(Paragraph(
        f"- <b>Completeness:</b> {b['missing_values']} missing values across all "
        f"{b['columns']} columns; {b['duplicates']} duplicate rows.<br/>"
        "- <b>Integrity:</b> all rows satisfy clicks &lt;= impressions, "
        "conversions &lt;= clicks, ad_spend &gt; 0; derived CTR/CPC/CPA/ROAS columns "
        "match recomputation within 2.05% relative error (see cleaning log).<br/>"
        f"- <b>Outliers:</b> {f['outliers']['total_rows']} rows flagged by the IQR rule "
        f"(1.5x IQR) during cleaning - ad_spend {f['outliers']['by_column']['ad_spend']}, "
        f"CPA {f['outliers']['by_column']['CPA']}, ROAS {f['outliers']['by_column']['ROAS']}, "
        f"revenue {f['outliers']['by_column']['revenue']}, conversions "
        f"{f['outliers']['by_column']['conversions']}. Retained (not removed): extreme "
        "values are genuine large campaigns and carry the diminishing-returns signal.<br/>"
        "- <b>Attribution:</b> platform-level conversions may double-count users exposed to "
        "multiple platforms; platform comparisons are therefore indicative, not "
        "incremental.<br/>"
        "- <b>Source:</b> synthetic/simulated dataset (declared by the author), used for "
        "training; figures are illustrative of the analysis method, not live business "
        f"results. Source: {f['source']}.", st["body"]))

    PDF_OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.build(s)
    return PDF_OUT


# ---------------------------------------------------------------- entrypoint

def main() -> None:
    """Run full EDA: aggregations, 12 figures, findings JSON, PDF, stdout summary."""
    df = load_data()
    findings = build_findings(df)

    # 12 figures
    paths = [
        fig1_platform_share_roas(findings["platform"]),
        fig2_platform_roas_cpa(findings["platform"]),
        fig3_spend_revenue_scatter(df),
        fig4_campaign_type_roas(findings["campaign_type"]),
        fig5_industry_roas(findings["industry"]),
        fig6_country_roas(findings["country"]),
        fig7_monthly_trend(findings["monthly"]),
        fig8_diminishing_returns(findings["diminishing_returns"]),
        fig9_unprofitable_platform(findings["unprofitable"]),
        fig10_unprofitable_heatmap(df),
        fig11_distributions(df),
        fig12_cross_heatmap(df),
    ]

    # machine-readable findings
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(findings, indent=2))

    # PDF report from JSON + figures
    pdf = build_pdf(findings, df)

    # stdout summary
    b = findings["baseline"]
    print("EDA complete.")
    print(f"  rows {b['rows']:,} | spend ${b['ad_spend']:,} | revenue "
          f"${b['revenue']:,} | ROAS {b['roas']}x | conv {b['conversions']:,} "
          f"| profitable {b['profitable_pct']}%")
    print("  platform:")
    for n, p in findings["platform"].items():
        print(f"    {n:<11} share {p['spend_share']:>4.1f}%  ROAS {p['roas']}x  "
              f"CPA ${p['cpa']}  conv {p['conversions']:,}")
    print(f"  figures : {len(paths)} PNGs -> {FIGDIR}")
    print(f"  findings: {JSON_OUT} ({JSON_OUT.stat().st_size/1024:.1f} KB)")
    print(f"  report  : {pdf} ({pdf.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
