from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.ticker import FuncFormatter


PALETTE = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "red": "#D55E00",
    "purple": "#CC79A7",
    "gray": "#666666",
}


def configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams["font.sans-serif"] = [
        "Microsoft YaHei",
        "Noto Sans CJK SC",
        "SimHei",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False


def _source_note(fig: plt.Figure, period: str) -> None:
    fig.text(
        0.01,
        0.005,
        f"Source: Statistics and Census Service of Macao SAR (DSEC). Coverage: {period}.",
        ha="left",
        va="bottom",
        fontsize=8,
        color="#555555",
    )


def _save(fig: plt.Figure, path: Path) -> None:
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_f1(monthly: pd.DataFrame, out: Path) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(11.5, 7.5), sharex=True)
    axes[0].plot(monthly["date"], monthly["total_visitors"] / 1e6, color=PALETTE["blue"], marker="o", ms=3, label="Monthly total")
    axes[0].plot(monthly["date"], monthly["total_visitors_ma3"] / 1e6, color=PALETTE["orange"], lw=2, label="3-month moving average")
    axes[0].set_ylabel("Visitor arrivals (millions)")
    axes[0].set_title("Monthly visitor arrivals")
    axes[0].legend(frameon=False, ncol=2)

    axes[1].plot(monthly["date"], monthly["occupancy_rate"], color=PALETTE["green"], marker="o", ms=3)
    axes[1].set_ylabel("Occupancy rate")
    axes[1].set_xlabel("Month")
    axes[1].set_title("Published total hotel occupancy rate")
    axes[1].yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0%}"))
    fig.suptitle("F1 Visitor arrivals and hotel occupancy over time", fontsize=15, fontweight="bold")
    _source_note(fig, f"{monthly.month.min()} to {monthly.month.max()}; 93 continuous months")
    fig.tight_layout(rect=[0, 0.035, 1, 0.96])
    _save(fig, out)


def chart_f2(profiles: pd.DataFrame, monthly: pd.DataFrame, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 5.7))
    colors = [PALETTE["blue"], PALETTE["orange"]]
    markers = ["o", "s"]
    for (period, data), color, marker in zip(profiles.groupby("profile_period", sort=False), colors, markers):
        ax.plot(data["month_of_year"], data["mean_visitors"] / 1e6, marker=marker, lw=2, color=color, label=period)
    ax.set_xticks(range(1, 13))
    ax.set_xlabel("Calendar month")
    ax.set_ylabel("Mean visitor arrivals (millions)")
    ax.set_title("F2 Calendar-month profiles within the recovery period")
    ax.legend(frameon=False)
    ax.text(0.01, 0.02, "Profiles are descriptive; 2026 contains January-September only.", transform=ax.transAxes, fontsize=9, color="#555555")
    _source_note(fig, f"Recovery observations from 2023-01 to {monthly.month.max()}")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    _save(fig, out)


def _market_display_table(t3: pd.DataFrame) -> pd.DataFrame:
    overall = t3.groupby("source_market", as_index=False)["visitor_count"].sum().nlargest(5, "visitor_count")
    top = overall["source_market"].tolist()
    display = t3.copy()
    display["display_market"] = display["source_market"].where(display["source_market"].isin(top), "Other")
    display = display.groupby(["period", "display_market"], as_index=False)["visitor_count"].sum()
    display["share"] = display["visitor_count"] / display.groupby("period")["visitor_count"].transform("sum")
    return display


def chart_f3(t3: pd.DataFrame, monthly: pd.DataFrame, out: Path) -> None:
    display = _market_display_table(t3)
    pivot = display.pivot(index="period", columns="display_market", values="share").fillna(0)
    order = [name for name in ["中國內地", "香港", "台灣", "菲律賓", "韓國", "Other"] if name in pivot.columns]
    pivot = pivot[order]
    colors = sns.color_palette("colorblind", len(order))

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6), gridspec_kw={"width_ratios": [1.1, 1]})
    bottom = np.zeros(len(pivot))
    x = np.arange(len(pivot))
    for market, color in zip(order, colors):
        values = pivot[market].to_numpy()
        axes[0].bar(x, values, bottom=bottom, label=market, color=color)
        bottom += values
    axes[0].set_xticks(x, pivot.index, rotation=10)
    axes[0].set_ylabel("Composition share")
    axes[0].yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0%}"))
    axes[0].set_title("Period composition")
    axes[0].legend(frameon=False, fontsize=8, ncol=2)

    recovery = t3[t3["period"] == "Recovery 2023+"].nlargest(8, "composition_share").sort_values("composition_share")
    axes[1].barh(recovery["source_market"], recovery["composition_share"], color=PALETTE["blue"])
    axes[1].xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0%}"))
    axes[1].set_xlabel("Share of recovery-period arrivals")
    axes[1].set_title("Largest recovery-period markets")
    fig.suptitle("F3 Source-market composition", fontsize=15, fontweight="bold")
    _source_note(
        fig,
        f"{monthly.month.min()} to {monthly.month.max()}; Individual Visit Scheme excluded because it is a Mainland subgroup",
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.95])
    _save(fig, out)


def chart_f4(monthly: pd.DataFrame, out: Path) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(11.5, 7.5), sharex=True)
    axes[0].stackplot(
        monthly["date"],
        monthly["overnight_visitors"] / 1e6,
        monthly["same_day_visitors"] / 1e6,
        labels=["Overnight", "Same-day"],
        colors=[PALETTE["blue"], PALETTE["orange"]],
        alpha=0.85,
    )
    axes[0].set_ylabel("Visitors (millions)")
    axes[0].set_title("Monthly visitor type counts")
    axes[0].legend(frameon=False, ncol=2)

    axes[1].plot(monthly["date"], monthly["overnight_share"], color=PALETTE["green"], lw=2, marker="o", ms=3)
    axes[1].set_ylabel("Overnight share")
    axes[1].set_xlabel("Month")
    axes[1].yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0%}"))
    axes[1].set_title("Overnight visitors as a share of total arrivals")
    fig.suptitle("F4 Same-day and overnight visitors", fontsize=15, fontweight="bold")
    _source_note(fig, f"{monthly.month.min()} to {monthly.month.max()}")
    fig.tight_layout(rect=[0, 0.04, 1, 0.95])
    _save(fig, out)


def chart_f5(monthly: pd.DataFrame, t4: pd.DataFrame, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.2, 6.3))
    colors = {
        "Baseline 2019": PALETTE["green"],
        "Disruption 2020-2022": PALETTE["orange"],
        "Recovery 2023+": PALETTE["blue"],
    }
    for period, data in monthly.groupby("period", sort=False):
        ax.scatter(data["overnight_visitors"] / 1e6, data["occupancy_rate"], label=f"{period} (n={len(data)})", alpha=0.8, color=colors[period], edgecolor="white", linewidth=0.4)
    ax.set_xlabel("Overnight visitors (millions)")
    ax.set_ylabel("Hotel occupancy rate")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0%}"))
    ax.set_title("F5 Overnight visitors and hotel occupancy")
    ax.legend(frameon=False)
    overall = t4[(t4["period"] == "Overall") & (t4["visitor_measure"] == "Overnight visitors")].iloc[0]
    ax.text(
        0.02,
        0.98,
        f"Overall Pearson r={overall.pearson_r:.3f}; Spearman rho={overall.spearman_rho:.3f}; n={int(overall.n)}\nAssociation only; no causal inference.",
        transform=ax.transAxes,
        va="top",
        fontsize=9,
        color="#333333",
    )
    _source_note(fig, f"{monthly.month.min()} to {monthly.month.max()}")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    _save(fig, out)


def chart_f6(monthly: pd.DataFrame, out: Path) -> None:
    data = monthly.dropna(subset=["recovery_index_2019"]).copy()
    pivot = data.pivot(index="year", columns="month_of_year", values="recovery_index_2019").reindex(columns=range(1, 13))
    fig, ax = plt.subplots(figsize=(11.5, 4.4))
    sns.heatmap(
        pivot,
        annot=True,
        fmt=".0f",
        cmap="RdYlGn",
        center=100,
        vmin=0,
        vmax=140,
        linewidths=0.5,
        linecolor="white",
        cbar_kws={"label": "Index (same month in 2019 = 100)"},
        ax=ax,
    )
    ax.set_xlabel("Calendar month")
    ax.set_ylabel("Year")
    ax.set_title("F6 Visitor recovery index relative to the same month in 2019")
    _source_note(fig, f"2020-01 to {monthly.month.max()}; missing future months left blank")
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    _save(fig, out)


def generate_all_charts(bundle: dict[str, pd.DataFrame], figure_dir: Path) -> dict[str, Path]:
    configure_style()
    figure_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "F1": figure_dir / "F1_trends_and_occupancy.png",
        "F2": figure_dir / "F2_calendar_month_profiles.png",
        "F3": figure_dir / "F3_source_market_composition.png",
        "F4": figure_dir / "F4_visitor_type_composition.png",
        "F5": figure_dir / "F5_overnight_vs_occupancy.png",
        "F6": figure_dir / "F6_recovery_index_2019.png",
    }
    chart_f1(bundle["monthly"], paths["F1"])
    chart_f2(bundle["profiles"], bundle["monthly"], paths["F2"])
    chart_f3(bundle["t3_markets"], bundle["monthly"], paths["F3"])
    chart_f4(bundle["monthly"], paths["F4"])
    chart_f5(bundle["monthly"], bundle["t4_correlations"], paths["F5"])
    chart_f6(bundle["monthly"], paths["F6"])
    return paths

