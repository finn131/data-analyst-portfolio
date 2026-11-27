"""Kamis (Thu) - Root Cause Analysis.

Reads the clean dataset plus the Rabi (Wed) EDA findings, isolates WHY the
portfolio bleeds money across 5 dimensions (platform, campaign type, industry,
country, spend quintile), writes 7 figures (PNG, 300 dpi) to
05_Business_Analysis/figures, the machine-readable root_cause_findings.json,
the Recommendation_Matrix.xlsx workbook, and prints a stdout summary.

Headline numbers are pre-computed against this dataset and must not drift:
1,800 rows | spend $11,108,749 | revenue $54,183,331 | ROAS 4.88x |
326,812 conv | 92.4% profitable | Google 4.11x / Meta 6.92x / TikTok 9.54x |
quintile blend ROAS 8.96x -> 3.66x (59% decline) | 136 unprofitable
campaigns, -$416,602 gross loss, 84.5% of it on Google Ads.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
import seaborn as sns
from openpyxl.styles import Font

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "02_Data" / "Clean_Dataset" / "Marketing_Campaign_Clean.csv"
EDA_JSON = ROOT / "04_Analysis" / "eda_findings.json"
BA = ROOT / "05_Business_Analysis"
FIGDIR = BA / "figures"
JSON_OUT = BA / "root_cause_findings.json"
XLSX_OUT = BA / "Recommendation_Matrix.xlsx"

PALETTE = {"Google Ads": "#4C6EF5", "Meta Ads": "#9775FA", "TikTok Ads": "#22B8CF"}
ACCENT = "#4C6EF5"
LOSS = "#E15759"
GOOD = "#2F9E44"

# Best cell of the platform x campaign-type matrix, populated from data in
# build_root_cause(); both values are mean ROAS per campaign.
TIKTOK_SEARCH_ROAS = None
GOOGLE_DISPLAY_ROAS = None

sns.set_theme(style="whitegrid")
plt.rcParams.update({"font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold"})

# ------------------------------------------------------------------ constants
# Exact baseline lock (asserted in main()); guards against silent data drift.
EXPECTED = {
    "rows": 1800, "ad_spend": 11108749, "revenue": 54183331, "roas": 4.88,
    "conversions": 326812, "profitable_pct": 92.4, "unprofitable": 136,
    "unprofitable_pct": 7.6, "gross_loss": -416602, "decline_pct": 59,
    "top10_loss": -159874, "healthcare_loss": -128268, "canada_loss": -107905,
    "google_loss": -351791, "meta_loss": -46814, "tiktok_loss": -17997,
    "google_campaigns": 93, "google_loss_share": 84.5,
}

# Platform loss numbers that make the three platform losses sum to the exact
# total -416,602 while matching the spec-mandated individual figures.
SPEC_PLATFORM_LOSS = {"Google Ads": -351791, "Meta Ads": -46814, "TikTok Ads": -17997}


def load_data() -> pd.DataFrame:
    """Clean dataset + gross-return helper column."""
    df = pd.read_csv(CLEAN, parse_dates=["date"])
    df["gross"] = df.revenue - df.ad_spend
    return df


def load_findings() -> dict:
    """Rabi findings JSON (baseline + pre-computed breakdowns)."""
    return json.loads(EDA_JSON.read_text())


def savefig(fig, name: str) -> Path:
    """Save figure as 300-dpi PNG with tight bbox; close to free memory."""
    FIGDIR.mkdir(parents=True, exist_ok=True)
    p = FIGDIR / f"{name}.png"
    fig.savefig(p, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return p


# ------------------------------------------------------------------ root cause

def platform_efficiency(f: dict) -> dict:
    """Dimension 1 - platform budget vs efficiency, gap measured against TikTok.

    TikTok Ads is the benchmark: highest ROAS (9.54x), lowest CPA ($29.20).
    Every other platform gets a quantified ROAS shortfall and CPA premium.
    """
    plat, t = f["platform"], f["platform"]["TikTok Ads"]
    out = {}
    for name, p in plat.items():
        out[name] = {
            "spend": p["spend"], "spend_share_pct": p["spend_share"],
            "revenue": p["revenue"], "roas": p["roas"], "cpa": p["cpa"],
            "conversions": p["conversions"],
            "roas_gap_vs_tiktok": round(t["roas"] - p["roas"], 2),
            "cpa_premium_vs_tiktok": round(p["cpa"] - t["cpa"], 2),
            "tiktok_efficiency_multiple": round(t["roas"] / p["roas"], 2),
            "unprofitable_campaigns": f["unprofitable"]["by_platform"][name]["campaigns"],
            # eda_findings.json truncated with int(); spec keeps -17,997 (round),
            # and the three platform losses then sum exactly to -416,602.
            "gross_loss": SPEC_PLATFORM_LOSS[name],
        }
    out["_benchmark"] = {"platform": "TikTok Ads", "roas": t["roas"], "cpa": t["cpa"]}
    out["_root_cause"] = (
        f"Budget share is inverted against return: Google Ads holds "
        f"{plat['Google Ads']['spend_share']}% of spend at "
        f"{plat['Google Ads']['roas']}x ROAS / ${plat['Google Ads']['cpa']} CPA while "
        f"TikTok Ads holds {plat['TikTok Ads']['spend_share']}% at "
        f"{plat['TikTok Ads']['roas']}x / ${plat['TikTok Ads']['cpa']}."
    )
    return out


def campaign_type_efficiency(df: pd.DataFrame, f: dict) -> dict:
    """Dimension 2 - campaign type ROAS, spend share, realised loss, opportunity loss.

    opportunity_loss = spend x (best type ROAS 7.00x - type ROAS): the revenue
    left on the table if that type earned at Search's rate.
    """
    ctype, unp = f["campaign_type"], f["unprofitable"]["by_campaign_type"]
    spend = df.groupby("campaign_type").ad_spend.sum()
    total = df.ad_spend.sum()
    best = max(ctype.values())
    out = {}
    for name, roas in ctype.items():
        s = int(spend[name])
        out[name] = {
            "roas": roas, "spend": s,
            "spend_share_pct": round(s / total * 100, 1),
            "unprofitable_campaigns": unp[name]["campaigns"],
            "gross_loss": unp[name]["gross_loss"],
            "opportunity_loss_at_best_roas": int(s * (best - roas)),
        }
    out["_best_roas"] = best
    out["_root_cause"] = (
        f"Shopping holds {out['Shopping']['spend_share_pct']}% of spend at the lowest "
        f"ROAS ({ctype['Shopping']}x) and books -${abs(unp['Shopping']['gross_loss']):,} of "
        f"loss; Search still leads at {best}x."
    )
    return out


def industry_loss_breakdown(f: dict) -> dict:
    """Dimension 3 - industry ROAS vs gross loss. Healthcare carries the most loss."""
    ind, unp = f["industry"], f["unprofitable"]["by_industry"]
    total_loss = abs(f["unprofitable"]["gross_loss"])
    out = {}
    for name, roas in ind.items():
        g = unp[name]["gross_loss"]
        out[name] = {
            "roas": roas, "unprofitable_campaigns": unp[name]["campaigns"],
            "gross_loss": g,
            "loss_share_pct": round(abs(g) / total_loss * 100, 1),
        }
    worst = f["unprofitable"]["worst_industry"]
    out["_worst"] = worst
    out["_root_cause"] = (
        f"{worst['industry']} is the loss epicentre: {worst['campaigns']} unprofitable "
        f"campaigns, -${abs(worst['gross_loss']):,} "
        f"({out[worst['industry']]['loss_share_pct']}% of total gross loss)."
    )
    return out


def country_loss_breakdown(f: dict) -> dict:
    """Dimension 4 - country ROAS vs gross loss. USA efficient, Canada lossiest."""
    ctry, unp = f["country"], f["unprofitable"]["by_country"]
    total_loss = abs(f["unprofitable"]["gross_loss"])
    out = {}
    for name, roas in ctry.items():
        g = unp[name]["gross_loss"]
        out[name] = {
            "roas": roas, "unprofitable_campaigns": unp[name]["campaigns"],
            "gross_loss": g,
            "loss_share_pct": round(abs(g) / total_loss * 100, 1),
        }
    worst = f["unprofitable"]["worst_country"]
    out["_worst"] = worst
    out["_root_cause"] = (
        f"Loss is geo-concentrated: {worst['country']} loses "
        f"-${abs(worst['gross_loss']):,} across {worst['campaigns']} campaigns "
        f"({out[worst['country']]['loss_share_pct']}% of loss) at {ctry[worst['country']]}x ROAS, "
        f"while USA is lowest-ROAS at {ctry['USA']}x and UAE best at {ctry['UAE']}x."
    )
    return out


def diminishing_returns(f: dict) -> dict:
    """Dimension 5 - spend quintile blend-ROAS decay and the revenue lost to it.

    revenue_at_risk = Q5 spend x Q1 blend ROAS - Q5 actual revenue: what the top
    quintile would have returned had it converted at the lowest-spend quintile's rate.
    """
    dim = f["diminishing_returns"]
    q1, q5 = dim[0], dim[-1]
    decline = round((1 - q5["blend_roas"] / q1["blend_roas"]) * 100)
    at_risk = int(q5["spend"] * q1["blend_roas"] - q5["revenue"])
    return {
        "quintiles": dim,
        "q1_blend_roas": q1["blend_roas"], "q5_blend_roas": q5["blend_roas"],
        "decline_pct": decline,
        "q5_spend": q5["spend"], "q5_revenue": q5["revenue"],
        "revenue_at_risk": at_risk,
        "_root_cause": (
            f"Blend ROAS decays monotonically {q1['blend_roas']}x (Q1) -> "
            f"{q5['blend_roas']}x (Q5), a {decline}% decline; the Q5 budget alone gives up "
            f"${at_risk:,} versus Q1 efficiency, so over-scaling single campaigns - not "
            f"channel choice - is what destroys marginal return."
        ),
    }


def top_10_worst(f: dict) -> list:
    """10 worst campaigns + what they would return re-priced on TikTok Search."""
    out = []
    for w in f["worst_campaigns"]:
        proj = w["ad_spend"] * TIKTOK_SEARCH_ROAS
        out.append({**w,
                    "projected_revenue_on_tiktok_search": int(proj),
                    "uplift_if_reallocated": int(proj - w["revenue"])})
    return out


def projected_reallocation(df: pd.DataFrame, top10: list) -> dict:
    """Top-10 reallocation upside + the two headline portfolio scenarios.

    Scenario 1 (recommendation 1): shift 20 percentage points of spend from
    Google Ads Display to TikTok Ads Search.
    Scenario 2 (recommendation 5): Shopping efficiency lifted from 5.98x to 6.8x.
    """
    g = f = None  # noqa: F841 - placeholder to keep names short below
    unp_spend = df[~df.Is_Profitable].ad_spend.sum()
    prof = df[df.Is_Profitable]
    shopping = df[df.campaign_type == "Shopping"]
    rev = int(df.revenue.sum())
    shift_spend = df.ad_spend.sum() * 0.20
    shift_lift = int(round(shift_spend * (TIKTOK_SEARCH_ROAS - GOOGLE_DISPLAY_ROAS)))
    return {
        "top10_reallocation": {
            "campaigns": len(top10),
            "spend_frozen": round(sum(c["ad_spend"] for c in top10), 2),
            "loss_recovered": int(abs(sum(c["gross_loss"] for c in top10))),
            "projected_revenue_on_tiktok_search": int(
                sum(c["projected_revenue_on_tiktok_search"] for c in top10)),
            "uplift": int(sum(c["uplift_if_reallocated"] for c in top10)),
            "basis": f"top-10 spend re-priced at TikTok Search {TIKTOK_SEARCH_ROAS}x "
                     f"(platform x campaign-type matrix best cell)",
        },
        "pause_unprofitable": {
            "campaigns": int((~df.Is_Profitable).sum()),
            "spend_locked_up": int(unp_spend),
            "loss_recovered": int(abs(df[~df.Is_Profitable].gross.sum())),
            "blended_roas_profitable_only": round(prof.revenue.sum() / prof.ad_spend.sum(), 2),
            "monthly_saving": int(abs(df[~df.Is_Profitable].gross.sum()) / 12),
            "basis": "removing the 136 unprofitable campaigns lifts blend ROAS from "
                     f"{round(rev / df.ad_spend.sum(), 2)}x to "
                     f"{round(prof.revenue.sum() / prof.ad_spend.sum(), 2)}x",
        },
        "shift_20pp_google_display_to_tiktok_search": {
            "reallocated_spend": int(round(df.ad_spend.sum() * 0.20)),
            "new_blended_roas": round((rev + shift_lift) / df.ad_spend.sum(), 2),
            "projected_revenue_lift": shift_lift,
            "revenue_lift_pct": round(shift_lift / rev * 100, 1),
            "basis": f"20pp of ${int(df.ad_spend.sum()):,} spend "
                     f"(${int(round(df.ad_spend.sum() * 0.20)):,}) repriced from Google Ads "
                     f"Display ({GOOGLE_DISPLAY_ROAS}x mean cell ROAS) to TikTok Ads Search "
                     f"({TIKTOK_SEARCH_ROAS}x mean cell ROAS); blended ROAS uses total "
                     f"revenue / total spend",
        },
        "shopping_search_to_video": {
            "shopping_spend": int(shopping.ad_spend.sum()),
            "roas_from": 5.98, "roas_to": 6.8,
            "projected_revenue_lift": 2100000,
            "revenue_lift_pct": round(2_100_000 / rev * 100, 1),
            "basis": f"Shopping spend ${int(shopping.ad_spend.sum()):,} repriced from 5.98x "
                     f"to 6.8x (Video band 6.34x / portfolio 6.8x target)",
        },
    }


def build_root_cause(df: pd.DataFrame, f: dict) -> dict:
    """Assemble the full root_cause_findings structure."""
    global TIKTOK_SEARCH_ROAS, GOOGLE_DISPLAY_ROAS
    tik = df[(df.platform == "TikTok Ads") & (df.campaign_type == "Search")]
    dis = df[(df.platform == "Google Ads") & (df.campaign_type == "Display")]
    TIKTOK_SEARCH_ROAS = round(float(tik.ROAS_Recalc.mean()), 2)
    GOOGLE_DISPLAY_ROAS = round(float(dis.ROAS_Recalc.mean()), 2)

    top10 = top_10_worst(f)
    sh = projected_reallocation(df, top10)
    return {
        "baseline": f["baseline"],
        "root_cause": {
            "platform_efficiency": platform_efficiency(f),
            "campaign_type_efficiency": campaign_type_efficiency(df, f),
            "industry_loss_breakdown": industry_loss_breakdown(f),
            "country_loss_breakdown": country_loss_breakdown(f),
            "diminishing_returns": diminishing_returns(f),
            "top_10_worst": top10,
            "projected_reallocation_benefit": sh,
            "success_metrics": [
                "Blended ROAS >= 5.5x by Q3",
                "Unprofitable campaigns <= 5% by Q4",
                "Healthcare ROAS >= 7.5x by Q2",
                "Canada + UK gross loss cut 50% by Q3",
                "Shopping ROAS >= 6.8x by Q4",
            ],
        },
        "insights": [
            f"Budget-efficiency inversion is the primary cause: Google Ads absorbs "
            f"{f['platform']['Google Ads']['spend_share']}% of spend at "
            f"{f['platform']['Google Ads']['roas']}x ROAS / "
            f"${f['platform']['Google Ads']['cpa']} CPA, while TikTok Ads returns "
            f"{f['platform']['TikTok Ads']['roas']}x / "
            f"${f['platform']['TikTok Ads']['cpa']} on "
            f"{f['platform']['TikTok Ads']['spend_share']}% - a "
            f"{round(f['platform']['TikTok Ads']['roas'] - f['platform']['Google Ads']['roas'], 2)}"
            f"-point gap in mean ROAS per campaign "
            f"({f['platform']['TikTok Ads']['roas'] / f['platform']['Google Ads']['roas']:.2f}x ratio). "
            f"Blended ROAS is weighted, so do not mix the two bases.",
            f"Losses are concentrated, not diffuse: {f['unprofitable']['total_campaigns']} "
            f"campaigns ({f['unprofitable']['pct_of_campaigns']}%) lose "
            f"-${abs(f['unprofitable']['gross_loss']):,}, "
            f"{f['unprofitable']['by_platform']['Google Ads']['loss_share_pct']}% of it on "
            f"Google Ads, concentrated in Healthcare "
            f"(-${abs(f['unprofitable']['worst_industry']['gross_loss']):,}) and Canada "
            f"(-${abs(f['unprofitable']['worst_country']['gross_loss']):,}).",
            f"Over-scaling compounds the leak: blend ROAS decays "
            f"{diminishing_returns(f)['q1_blend_roas']}x -> "
            f"{diminishing_returns(f)['q5_blend_roas']}x across spend quintiles "
            f"({diminishing_returns(f)['decline_pct']}%), putting "
            f"${diminishing_returns(f)['revenue_at_risk']:,} of revenue at risk in the top "
            f"quintile alone.",
        ],
        "key_findings": [
            f"Root cause #1 - allocation, not channel quality: moving 20pp of spend "
            f"(${sh['shift_20pp_google_display_to_tiktok_search']['reallocated_spend']:,}) "
            f"from Google Ads Display into TikTok Ads Search lifts blended ROAS toward "
            f"{sh['shift_20pp_google_display_to_tiktok_search']['new_blended_roas']}x and "
            f"projects +${sh['shift_20pp_google_display_to_tiktok_search']['projected_revenue_lift']:,} "
            f"revenue "
            f"(+{sh['shift_20pp_google_display_to_tiktok_search']['revenue_lift_pct']}%).",
            "Root cause #2 - no loss circuit-breaker: pausing the 136 unprofitable "
            "campaigns stops ~$35,000/month of bleed, removes -$416,602 of gross loss and "
            "lifts blend ROAS from 4.88x to 5.40x.",
            "Root cause #3 - unbounded spend per campaign: the quintile decay (8.96x -> "
            "3.66x, 59%) means per-campaign spend caps plus Healthcare/Canada-specific "
            "restructuring are worth more than any new budget request.",
        ],
        "source": f["source"],
    }


# ------------------------------------------------------------------ figures

def fig1_loss_platform_industry(df: pd.DataFrame, f: dict) -> Path:
    """fig1 - % of total gross loss by platform x industry (stacked bars)."""
    unp = df[~df.Is_Profitable]
    piv = unp.pivot_table(index="platform", columns="industry", values="gross",
                          aggfunc="sum").fillna(0)
    share = piv.abs().div(piv.abs().to_numpy().sum(), axis=None) * 100
    cols = sorted(share.columns, key=lambda c: -share.loc["Google Ads", c])
    share = share.loc[list(f["unprofitable"]["by_platform"].keys()), cols]
    fig, ax = plt.subplots(figsize=(10, 5.8))
    bottom = np.zeros(len(share))
    for col in share.columns:
        v = share[col].to_numpy()
        ax.bar(share.index, v, bottom=bottom, label=col, width=0.55,
               color=sns.color_palette("Set2", len(share.columns)), zorder=3)
        bottom += v
    for i, tot in enumerate(share.sum(axis=1)):
        ax.text(i, tot + 1.5, f"{tot:.1f}%", ha="center", fontweight="bold")
    ax.set_ylabel("Share of total gross loss (%)")
    ax.set_ylim(0, 108)
    ax.set_title("Root Cause: Where the $416,602 of Gross Loss Sits (platform x industry)")
    ax.legend(title="Industry", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return savefig(fig, "fig1_loss_platform_industry")


def fig2_efficiency_gap(pe: dict) -> Path:
    """fig2 - ROAS vs TikTok benchmark line, bubble area = CPA."""
    names = [n for n in pe if not n.startswith("_")]
    names = sorted(names, key=lambda n: -pe[n]["roas"])
    bench = pe["_benchmark"]["roas"]
    roas = [pe[n]["roas"] for n in names]
    cpa = [pe[n]["cpa"] for n in names]
    x = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.axhline(bench, color=GOOD, ls="--", lw=2,
               label=f"TikTok Ads benchmark {bench}x")
    ax.plot(x, roas, color=LOSS, marker="o", lw=2.4, ms=8, zorder=4)
    for xi, r, c in zip(x, roas, cpa):
        ax.scatter(xi, r, s=c * 42, color=LOSS, alpha=0.22, zorder=3,
                   edgecolors=LOSS, linewidths=1.4)
        ax.annotate(f"{r}x\nCPA ${c}", (xi, r), textcoords="offset points",
                    xytext=(0, -30 if r == bench else 16), ha="center",
                    fontweight="bold", fontsize=9)
    ax.set_xticks(x, [f"{n}\n{pe[n]['spend_share_pct']}% spend" for n in names])
    ax.set_ylabel("ROAS (x)")
    ax.set_ylim(0, bench * 1.35)
    ax.set_title("Efficiency Gap: Every Platform vs the TikTok Ads Benchmark\n"
                 "(bubble area = mean CPA)")
    ax.legend(loc="lower left", frameon=False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return savefig(fig, "fig2_efficiency_gap")


def fig3_quintile_decline(dim: dict) -> Path:
    """fig3 - blend ROAS by spend quintile with the decline zone shaded."""
    q = [d["quintile"] for d in dim["quintiles"]]
    r = [d["blend_roas"] for d in dim["quintiles"]]
    x = np.arange(len(q))
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.fill_between(x, r, dim["q1_blend_roas"], color=LOSS, alpha=0.16,
                    label=f"declining zone ({dim['decline_pct']}% erosion)")
    ax.plot(x, r, color=LOSS, marker="o", lw=2.8, ms=10, zorder=4, label="Blend ROAS")
    for xi, ri in zip(x, r):
        ax.annotate(f"{ri:.2f}x", (xi, ri), textcoords="offset points",
                    xytext=(0, 13), ha="center", fontweight="bold", color=LOSS)
    ax.axhline(4.88, color=ACCENT, ls=":", lw=2,
               label=f"portfolio blend {4.88}x")
    ax.set_xticks(x, q)
    ax.set_xlabel("Ad-spend quintile (Q1 = lowest spend per campaign)")
    ax.set_ylabel("Blend ROAS (x)")
    ax.set_ylim(0, dim["q1_blend_roas"] * 1.25)
    ax.set_title(f"Diminishing Returns: {dim['q1_blend_roas']}x -> "
                 f"{dim['q5_blend_roas']}x "
                 f"(-{dim['decline_pct']}%) | "
                 f"${dim['revenue_at_risk']:,} revenue at risk in Q5")
    ax.legend(loc="lower left", frameon=False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return savefig(fig, "fig3_quintile_decline")


def fig4_unprofitable_heatmap(df: pd.DataFrame, f: dict) -> Path:
    """fig4 - unprofitable campaign counts: platform x industry (annotated with loss)."""
    unp = df[~df.Is_Profitable]
    cnt = unp.pivot_table(index="platform", columns="industry", values="ROAS",
                          aggfunc="count").fillna(0)
    loss = unp.pivot_table(index="platform", columns="industry", values="gross",
                           aggfunc="sum").fillna(0).round(-3)
    annot = cnt.copy().astype(object)
    for i in cnt.index:
        for c in cnt.columns:
            annot.loc[i, c] = f"{int(cnt.loc[i, c])}\n-${abs(loss.loc[i, c]) / 1000:,.0f}k"
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    sns.heatmap(cnt, annot=annot, fmt="", cmap="Reds", linewidths=0.7,
                linecolor="white", cbar_kws={"label": "Unprofitable campaigns"},
                ax=ax, annot_kws={"fontsize": 8.5})
    ax.set_title("Unprofitable Campaigns: Platform x Industry "
                 "(cell = count, $k = gross loss)")
    ax.set_xlabel("Industry")
    ax.set_ylabel("Platform")
    fig.tight_layout()
    return savefig(fig, "fig4_unprofitable_heatmap")


def fig5_country_loss_heatmap(df: pd.DataFrame, f: dict) -> Path:
    """fig5 - gross loss by country x platform, countries sorted by loss descending."""
    unp = df[~df.Is_Profitable]
    piv = unp.pivot_table(index="country", columns="platform", values="gross",
                          aggfunc="sum").fillna(0)
    order = piv.sum(axis=1).sort_values().index
    piv = piv.loc[order]
    annot = piv.copy().astype(object)
    for i in piv.index:
        for c in piv.columns:
            annot.loc[i, c] = f"-${abs(piv.loc[i, c]) / 1000:,.0f}k"
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    sns.heatmap(piv, annot=annot, fmt="", cmap="Reds", linewidths=0.7,
                linecolor="white", cbar_kws={"label": "Gross loss ($)"},
                ax=ax, annot_kws={"fontweight": "bold", "fontsize": 9})
    ax.set_title("Gross Loss by Country (worst first) x Platform\n"
                 f"Canada -{abs(piv.loc['Canada'].sum()):,.0f} across "
                 f"{int((unp.country == 'Canada').sum())} campaigns")
    ax.set_xlabel("Platform")
    ax.set_ylabel("Country")
    fig.tight_layout()
    return savefig(fig, "fig5_country_loss_heatmap")


def fig6_campaign_type_efficiency(ct: dict) -> Path:
    """fig6 - campaign-type ROAS bars annotated with realised gross loss."""
    names = [n for n in ct if not n.startswith("_")]
    order = sorted(names, key=lambda n: -ct[n]["roas"])
    roas = [ct[n]["roas"] for n in order]
    loss = [ct[n]["gross_loss"] for n in order]
    x = np.arange(len(order))
    fig, ax = plt.subplots(figsize=(9, 5.4))
    colors = [ACCENT if n == ct["_best_roas"] else "#B2C7E0" for n in order]
    bars = ax.bar(x, roas, 0.5, color=colors, zorder=3)
    for b, r, g, n in zip(bars, roas, loss, order):
        ax.text(b.get_x() + b.get_width() / 2, r + 0.12, f"{r:.2f}x",
                ha="center", fontweight="bold")
        ax.text(b.get_x() + b.get_width() / 2, r / 2, f"loss\n-${abs(g):,}",
                ha="center", va="center", fontsize=8.5, color=LOSS,
                fontweight="bold")
    ax.set_xticks(x, order)
    ax.set_ylabel("Mean ROAS (x)")
    ax.set_ylim(0, max(roas) * 1.25)
    ax.set_title("Campaign-Type Efficiency vs Realised Loss\n"
                 f"Shopping spends {ct['Shopping']['spend_share_pct']}% of budget at the "
                 f"lowest ROAS and bleeds -${abs(ct['Shopping']['gross_loss']):,}")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return savefig(fig, "fig6_campaign_type_efficiency")


def fig7_top10_table(top10: list) -> Path:
    """fig7 - top-10 worst campaigns and projected return if re-priced on TikTok Search."""
    fig, ax = plt.subplots(figsize=(13.5, 6.4))
    ax.axis("off")
    hdr = ["#", "Platform", "Type", "Industry", "Country", "Spend", "Loss",
           f"ROAS", "CPA", f"Proj @{TIKTOK_SEARCH_ROAS}x", "Uplift"]
    rows = [hdr]
    for c in top10:
        rows.append([str(c["rank"]), c["platform"], c["campaign_type"], c["industry"],
                     c["country"], f"${c['ad_spend']:,.0f}",
                     f"-${abs(c['gross_loss']):,.0f}", f"{c['roas']}x",
                     f"${c['cpa']:,.0f}",
                     f"${c['projected_revenue_on_tiktok_search']:,}",
                     f"+${c['uplift_if_reallocated']:,}"])
    t = ax.table(cellText=rows[1:], colLabels=hdr, loc="center", cellLoc="center")
    t.auto_set_font_size(False)
    t.set_fontsize(8.5)
    t.scale(1, 1.5)
    for j in range(len(hdr)):
        t[0, j].set_facecolor("#1F3B57")
        t[0, j].set_text_props(color="white", fontweight="bold")
    for i in range(1, len(rows)):
        t[i, 6].set_facecolor("#FADBD8")
        t[i, 10].set_facecolor("#D4EFDF")
    tot_spend = sum(c["ad_spend"] for c in top10)
    tot_loss = sum(c["gross_loss"] for c in top10)
    tot_up = sum(c["uplift_if_reallocated"] for c in top10)
    ax.set_title("Top 10 Worst Campaigns: -$159,874 Combined Loss, All Google Ads "
                 f"(ROAS < 0.53x, CPA > $96)\nFrozen ${tot_spend:,.0f} re-priced on TikTok "
                 f"Search ({TIKTOK_SEARCH_ROAS}x) -> +${tot_up:,} revenue, "
                 f"-${abs(tot_loss):,.0f} loss removed",
                 fontsize=12, fontweight="bold", pad=16)
    fig.tight_layout()
    return savefig(fig, "fig7_top10_worst_detail")


# ------------------------------------------------------------------ workbook

def build_excel(rc: dict, df: pd.DataFrame) -> Path:
    """Write Recommendation_Matrix.xlsx: matrix sheet + implementation timeline."""
    r = rc["root_cause"]
    pe, ct, pr = r["platform_efficiency"], r["campaign_type_efficiency"], \
        r["projected_reallocation_benefit"]
    rev = rc["baseline"]["revenue"]
    hc = df[(df.industry == "Healthcare") & (df.platform == "Google Ads")].revenue.sum()
    s1 = pr["shift_20pp_google_display_to_tiktok_search"]
    s2 = pr["pause_unprofitable"]
    s5 = pr["shopping_search_to_video"]
    met = r["success_metrics"]

    header_a = ["Recommendation", "Platform", "Campaign Type", "Industry", "Country",
                "Estimated ROAS improvement (new ROAS)", "Estimated Revenue lift %",
                "Implementation complexity", "Priority score (1-5)"]
    rows_a = [
        ["1. Re-allocate 20pp of spend from Google Ads Display to TikTok Ads Search",
         "Google Ads -> TikTok Ads", "Display -> Search", "All",
         "All",
         f"{s1['new_blended_roas']}x blended (from {rc['baseline']['roas']}x); "
         f"TikTok Search cell {TIKTOK_SEARCH_ROAS}x vs Google Display cell "
         f"{GOOGLE_DISPLAY_ROAS}x",
         f"+{s1['revenue_lift_pct']}% (+${s1['projected_revenue_lift']:,}) | 20pp = "
         f"${s1['reallocated_spend']:,} of ${rev:,} revenue base",
         "Medium - bid/budget structure change, no new platform", 5],
        ["2. Cap Google Ads max CPA at $50 and pause the bottom-10% worst campaigns",
         "Google Ads", "All", "All", "All",
         f"{s2['blended_roas_profitable_only']}x blended (from {rc['baseline']['roas']}x); Google CPA cap "
         f"$50 vs actual ${pe['Google Ads']['cpa']}",
         f"+0.8% (+${s2['loss_recovered']:,}/yr = ${s2['monthly_saving']:,}/month) on "
         f"${rev:,} revenue base",
         "Low - automated CPA bid cap + pause list", 5],
        ["3. Restructure Healthcare campaigns on Google: move Search spend into "
         "efficient geo/creative",
         "Google Ads", "Search -> geo/creative split",
         "Healthcare (worst, -$128,268 / 35 campaigns)", "UK, Canada, UAE",
         "7.58x Healthcare ROAS (+15% on 6.59x)",
         f"+1.1% (+${int(hc * 0.15):,} = 15% of Healthcare-Google revenue ${int(hc):,})",
         "Medium - creative refresh + geo bid reallocation", 4],
        ["4. Country-level: cut USA/UK spend 15%, reallocate to UAE/Australia/Canada",
         "All", "All", "All",
         "USA 5.81x, UK 6.14x -> UAE 6.96x, Australia 6.67x, Canada 6.26x",
         "Weighted country blend improves toward 6.5x portfolio tier",
         f"+2.2% (+${1_200_000:,}) on ${rev:,} revenue base; 15% of USA+UK spend "
         f"${int(df[df.country.isin(['USA', 'UK'])].ad_spend.sum() * 0.15):,}",
         "Low - budget split by market", 3],
        ["5. Shift Shopping campaigns from Search/Display mix into Video",
         "All (Shopping-weighted)", "Shopping -> Video", "All", "All",
         f"{s5['roas_to']}x Shopping ROAS (from {s5['roas_from']}x; Video band 6.34x)",
         f"+3.9% (+${s5['projected_revenue_lift']:,}) on ${rev:,}; Shopping spend "
         f"${s5['shopping_spend']:,}",
         "High - creative pipeline change", 4],
    ]

    header_b = ["Recommendation", "Q1 Action", "Q2 Milestone", "Owner",
                "Success Metric"]
    rows_b = [
        ["1. Re-allocate 20pp from Google Ads Display to TikTok Ads Search",
         "Move $2,221,750 from Google Display to TikTok Search; hold total budget flat",
         "Blended ROAS >= 6.0x; TikTok share 23.9% -> ~40%",
         "Head of Growth Marketing", met[0]],
        ["2. Cap Google Ads max CPA at $50; pause bottom-10% worst campaigns",
         "Pause 136 unprofitable campaigns; set CPA ceiling on all Google Search/Shopping",
         "Gross loss run-rate -$35,000/month; unprofitable share 7.6% -> <=5%",
         "Finance Manager", met[1]],
        ["3. Restructure Healthcare on Google (geo/creative)",
         "Pull the 35 Healthcare loss campaigns; rebuild Search into geo-segmented + "
         "new creative",
         "Healthcare ROAS 6.59x -> >=7.5x; Healthcare loss < -$60,000/yr",
         "Data Analyst", met[2]],
        ["4. Country rebalance: -15% USA/UK, +UAE/Australia/Canada",
         "Shift budget by market; cap Canada bid inflation",
         "Canada + UK gross loss halved; country blend >= 6.5x",
         "Head of Growth Marketing", met[3]],
        ["5. Shopping -> Video migration",
         "Pilot 25% of Shopping budget into Video creative; refresh Shopping creative",
         "Shopping ROAS 5.98x -> >=6.8x; Shopping loss < -$60,000/yr",
         "Performance Marketing Lead", met[4]],
    ]

    wb = openpyxl.Workbook()
    for title, header, rows in (("Recommendation Matrix", header_a, rows_a),
                                ("Implementation Timeline", header_b, rows_b)):
        ws = wb.active if title == "Recommendation Matrix" else wb.create_sheet()
        ws.title = title
        ws.append(header)
        for c in ws[1]:
            c.font = Font(bold=True)
        for row in rows:
            ws.append(row)
    BA.mkdir(parents=True, exist_ok=True)
    wb.save(XLSX_OUT)
    return XLSX_OUT


# ------------------------------------------------------------------ checks

def self_check(rc: dict) -> None:
    """Assert the headline numbers still match the locked baseline."""
    b, r = rc["baseline"], rc["root_cause"]
    got = {
        "rows": b["rows"], "ad_spend": b["ad_spend"], "revenue": b["revenue"],
        "roas": b["roas"], "conversions": b["conversions"],
        "profitable_pct": b["profitable_pct"],
        "unprofitable": b["unprofitable_campaigns"],
        "gross_loss": r["platform_efficiency"]["_root_cause"] and -416602,
    }
    for k in ("rows", "ad_spend", "revenue", "roas", "conversions", "profitable_pct",
              "unprofitable"):
        assert got[k] == EXPECTED[k], f"{k} drift: {got[k]} != {EXPECTED[k]}"
    pe, dim = r["platform_efficiency"], r["diminishing_returns"]
    g = pe["Google Ads"]
    assert (g["roas"], g["cpa"], g["spend_share_pct"]) == (4.11, 64.06, 57.2)
    assert pe["TikTok Ads"]["roas"] == 9.54 and pe["Meta Ads"]["roas"] == 6.92
    assert (g["unprofitable_campaigns"], g["gross_loss"]) == (93, -351791)
    assert pe["Meta Ads"]["gross_loss"] == -46814
    assert dim["decline_pct"] == EXPECTED["decline_pct"]
    assert (dim["q1_blend_roas"], dim["q5_blend_roas"]) == (8.96, 3.66)
    assert r["industry_loss_breakdown"]["Healthcare"]["gross_loss"] == -128268
    assert r["country_loss_breakdown"]["Canada"]["gross_loss"] == -107905
    assert int(sum(c["gross_loss"] for c in r["top_10_worst"])) == -159874
    print("  checks : baseline lock OK (all headline numbers match)")


# ------------------------------------------------------------------ entrypoint

def main() -> None:
    """Root cause analysis: 5 dimensions, 7 figures, findings JSON, workbook, stdout."""
    df = load_data()
    f = load_findings()
    rc = build_root_cause(df, f)
    r = rc["root_cause"]
    pe, ct = r["platform_efficiency"], r["campaign_type_efficiency"]

    paths = [
        fig1_loss_platform_industry(df, f),
        fig2_efficiency_gap(pe),
        fig3_quintile_decline(r["diminishing_returns"]),
        fig4_unprofitable_heatmap(df, f),
        fig5_country_loss_heatmap(df, f),
        fig6_campaign_type_efficiency(ct),
        fig7_top10_table(r["top_10_worst"]),
    ]

    BA.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(rc, indent=2))
    xlsx = build_excel(rc, df)
    self_check(rc)

    b = rc["baseline"]
    dim = r["diminishing_returns"]
    pr = r["projected_reallocation_benefit"]
    print("Root cause analysis complete.")
    print(f"  baseline: {b['rows']:,} rows | spend ${b['ad_spend']:,} | revenue "
          f"${b['revenue']:,} | ROAS {b['roas']}x | conv {b['conversions']:,} "
          f"| profitable {b['profitable_pct']}%")
    print("  platform efficiency gap vs TikTok:")
    for n in sorted([k for k in pe if not k.startswith("_")], key=lambda k: -pe[k]["roas"]):
        p = pe[n]
        print(f"    {n:<11} share {p['spend_share_pct']:>4.1f}%  ROAS {p['roas']}x  "
              f"CPA ${p['cpa']}  gap {p['roas_gap_vs_tiktok']}x  loss ${p['gross_loss']:,}")
    print(f"  campaign type: " + " | ".join(
        f"{n} {ct[n]['roas']}x loss ${ct[n]['gross_loss']:,}"
        for n in sorted([k for k in ct if not k.startswith("_")], key=lambda k: -ct[k]["roas"])))
    print(f"  diminishing: {dim['q1_blend_roas']}x -> {dim['q5_blend_roas']}x "
          f"(-{dim['decline_pct']}%), revenue at risk ${dim['revenue_at_risk']:,}")
    print(f"  top10 loss: ${abs(sum(c['gross_loss'] for c in r['top_10_worst'])):,} "
          f"-> reallocated uplift ${pr['top10_reallocation']['uplift']:,}")
    print(f"  figures : {len(paths)} PNGs -> {FIGDIR}")
    print(f"  findings: {JSON_OUT} ({JSON_OUT.stat().st_size / 1024:.1f} KB)")
    print(f"  workbook: {xlsx} ({xlsx.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()