from __future__ import annotations

import base64
from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

from .analysis import analysis_bundle
from .charts import generate_all_charts
from .clean_hotels import load_hotel_data
from .clean_visitors import load_visitor_data
from .config import (
    DATA_RETRIEVAL_DATE,
    DOCS_DIR,
    FIGURE_DIR,
    HOTEL_DIR,
    HOTEL_SOURCE_URL,
    OUTPUT_DIR,
    PROJECT_ROOT,
    TABLE_DIR,
    VISITOR_DIR,
    VISITOR_SOURCE_URL,
    ensure_directories,
)


STALE_OUTPUTS = [
    "figures/F6_recovery_index_2023.png",
    "01_long_term_trend.png",
    "02_occupancy_by_class.png",
    "03_seasonality_index.png",
    "04_arrivals_vs_occupancy.png",
    "05_forecast_next_4_months.png",
    "06_boxplot_monthly_by_market.png",
    "07_violin_occupancy_by_class.png",
    "08_pie_source_market_share.png",
    "09_stacked_area_market_share.png",
    "10_heatmap_year_month.png",
    "11_ml_model_comparison.png",
    "forecast_interactive.html",
    "forecast_next_4_months.csv",
    "ml_forecast_4m.csv",
    "ml_metrics.csv",
    "visitor_hotel_interactive.html",
    "12_folium_gba_map.html",
    "13_folium_provinces_map.html",
    "gba_clean.csv",
    "group_summary.csv",
    "hotel_guests_clean.csv",
    "hotel_performance_by_class.csv",
    "hotel_performance_clean.csv",
    "monthly_analysis.csv",
    "provinces_clean.csv",
    "seasonality.csv",
    "spending_per_capita_clean.csv",
    "stay_duration_clean.csv",
    "visitor_arrivals_clean.csv",
]


def _remove_stale_outputs() -> list[str]:
    removed: list[str] = []
    for name in STALE_OUTPUTS:
        path = OUTPUT_DIR / name
        if path.exists():
            path.unlink()
            removed.append(name)
    return removed


def _save_tables(
    visitor_monthly: pd.DataFrame,
    markets: pd.DataFrame,
    subgroup: pd.DataFrame,
    hotel_monthly: pd.DataFrame,
    hotel_classes: pd.DataFrame,
    bundle: dict[str, pd.DataFrame],
) -> None:
    visitor_monthly.to_csv(OUTPUT_DIR / "visitor_monthly_clean.csv", index=False, encoding="utf-8-sig")
    markets.to_csv(OUTPUT_DIR / "source_markets_clean.csv", index=False, encoding="utf-8-sig")
    subgroup.to_csv(OUTPUT_DIR / "individual_visit_subgroup.csv", index=False, encoding="utf-8-sig")
    hotel_monthly.to_csv(OUTPUT_DIR / "hotel_occupancy_clean.csv", index=False, encoding="utf-8-sig")
    hotel_classes.to_csv(OUTPUT_DIR / "hotel_occupancy_by_class_clean.csv", index=False, encoding="utf-8-sig")
    bundle["monthly"].to_csv(OUTPUT_DIR / "monthly_integrated.csv", index=False, encoding="utf-8-sig")
    bundle["seasonality"].to_csv(OUTPUT_DIR / "seasonality_recovery.csv", index=False, encoding="utf-8-sig")
    bundle["profiles"].to_csv(OUTPUT_DIR / "calendar_month_profiles.csv", index=False, encoding="utf-8-sig")

    table_names = {
        "t1_coverage": "T1_coverage_and_quality.csv",
        "t2_descriptive": "T2_period_descriptive_statistics.csv",
        "t3_markets": "T3_source_market_composition.csv",
        "t4_correlations": "T4_correlation_by_period.csv",
    }
    for key, filename in table_names.items():
        bundle[key].to_csv(TABLE_DIR / filename, index=False, encoding="utf-8-sig")


def _quality_report(
    visitor_monthly: pd.DataFrame,
    markets: pd.DataFrame,
    hotel_monthly: pd.DataFrame,
    hotel_classes: pd.DataFrame,
    bundle: dict[str, pd.DataFrame],
    removed: list[str],
) -> str:
    monthly = bundle["monthly"]
    class_counts = hotel_classes.groupby("hotel_class")["month"].nunique().sort_index()
    text = f"""# Data Quality Report

## Scope

The available raw files cover visitor arrivals from {visitor_monthly.month.min()} to {visitor_monthly.month.max()} and hotel occupancy from {hotel_monthly.month.min()} to {hotel_monthly.month.max()}. The integrated analysis contains {len(monthly)} continuous months, including the supplemented January 2025 hotel workbook.

## Critical Corrections

- The newly supplied 2019 to August 2021 workbooks restore a complete 2019 monthly baseline. The June 2020 visitor workbook uses the non-standard filename suffix `M6`; the parser accepts both one- and two-digit month tokens.
- Current-month columns are selected from the workbook header year. This prevents 2025 and 2026 files from being read as prior-year values after the DSEC column order changed.
- The Individual Visit Scheme is retained as a Mainland subgroup but excluded from source-market totals. Source-market sums reconcile to the published total for every month.
- Hong Kong and Taiwan label changes are normalized across workbook versions.
- Apartment and economical-accommodation labels are normalized to one category.
- Forecast and machine-learning outputs were removed because they were outside the approved core scope and failed basic predictive validation.

## Validation Results

- Visitor month-measure keys are unique: passed.
- Hotel month keys are unique: passed.
- Visitor total equals overnight plus same-day visitors within one person: passed for {len(visitor_monthly)} months.
- Source-market counts excluding the Individual Visit Scheme subgroup equal the published total within one person: passed for {len(visitor_monthly)} months.
- Occupancy rates remain within 0 to 100 percent: passed for {len(hotel_monthly)} months.
- Integrated merge is one-to-one on month: passed for {len(monthly)} months.

## Hotel Class Coverage

{class_counts.to_frame("months").to_markdown()}

## Remaining Limitations

- The January 2025 hotel workbook was supplied separately and is included in the packaged raw data and all integrated calculations.
- 2026 contains January to September only. Calendar-month comparisons label 2026 as year-to-date and avoid annual totals.
- Period labels are descriptive. They do not identify causal effects of the pandemic or policy changes.
- Quarterly spending files remain in the data package but are outside the three visitor-arrival and hotel-performance research questions in this report.
- Geographic maps and visitor forecasting were removed from the core report because they were not required to answer the three research questions and introduced unsupported interpretation.

## Removed Stale Outputs

{chr(10).join(f'- {name}' for name in removed) if removed else '- None'}
"""
    (DOCS_DIR / "quality_report.md").write_text(text, encoding="utf-8")
    return text


def _img_data(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def _interactive_trend(monthly: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly["date"], y=monthly["total_visitors"], name="Total visitors", mode="lines+markers", line=dict(color="#0072B2")))
    fig.add_trace(go.Scatter(x=monthly["date"], y=monthly["overnight_visitors"], name="Overnight visitors", mode="lines+markers", line=dict(color="#009E73")))
    fig.add_trace(go.Scatter(x=monthly["date"], y=monthly["same_day_visitors"], name="Same-day visitors", mode="lines+markers", line=dict(color="#E69F00")))
    fig.update_layout(title="Monthly visitor arrivals by type", xaxis_title="Month", yaxis_title="Visitors", hovermode="x unified", template="plotly_white", height=480)
    return fig


def _interactive_scatter(monthly: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    colors = {
        "Baseline 2019": "#009E73",
        "Disruption 2020-2022": "#E69F00",
        "Recovery 2023+": "#0072B2",
    }
    for period, data in monthly.groupby("period", sort=False):
        fig.add_trace(
            go.Scatter(
                x=data["overnight_visitors"],
                y=data["occupancy_rate"],
                text=data["month"],
                mode="markers",
                name=f"{period} (n={len(data)})",
                marker=dict(size=9, color=colors[period], opacity=0.8),
                hovertemplate="%{text}<br>Overnight visitors: %{x:,}<br>Occupancy: %{y:.1%}<extra></extra>",
            )
        )
    fig.update_layout(title="Overnight visitors and hotel occupancy", xaxis_title="Overnight visitors", yaxis_title="Occupancy rate", template="plotly_white", height=480)
    fig.update_yaxes(tickformat=".0%")
    return fig


def _format_correlation_table(t4: pd.DataFrame) -> str:
    table = t4.copy()
    table["pearson_r"] = table["pearson_r"].map(lambda value: f"{value:.3f}")
    table["spearman_rho"] = table["spearman_rho"].map(lambda value: f"{value:.3f}")
    return table.to_html(index=False, classes="data-table", border=0)


def _generate_html(bundle: dict[str, pd.DataFrame], figure_paths: dict[str, Path]) -> Path:
    monthly = bundle["monthly"]
    t3 = bundle["t3_markets"]
    t4 = bundle["t4_correlations"]
    integrated_total = int(monthly["total_visitors"].sum())
    average_occupancy = monthly["occupancy_rate"].mean()
    peak = monthly.loc[monthly["total_visitors"].idxmax()]
    trough = monthly.loc[monthly["total_visitors"].idxmin()]
    overall_corr = t4[(t4["period"] == "Overall") & (t4["visitor_measure"] == "Overnight visitors")].iloc[0]
    recovery_top = t3[t3["period"] == "Recovery 2023+"].nlargest(3, "composition_share")
    top_text = ", ".join(f"{row.source_market} {row.composition_share:.1%}" for row in recovery_top.itertuples())
    recent_profile = bundle["profiles"][bundle["profiles"]["profile_period"] == "Recent 2025-2026"]
    peak_profile = recent_profile.loc[recent_profile["mean_visitors"].idxmax()]

    plotly_trend = pio.to_html(_interactive_trend(monthly), full_html=False, include_plotlyjs="inline", config={"displaylogo": False, "responsive": True})
    plotly_scatter = pio.to_html(_interactive_scatter(monthly), full_html=False, include_plotlyjs=False, config={"displaylogo": False, "responsive": True})
    figures = {key: _img_data(path) for key, path in figure_paths.items()}

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Macao Visitor Arrivals and Hotel Performance - Team 04</title>
<style>
  :root {{ --blue:#173f6d; --accent:#0072B2; --ink:#20252b; --muted:#59636e; --bg:#f4f6f8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:Arial,"Microsoft YaHei",sans-serif; color:var(--ink); background:var(--bg); line-height:1.55; }}
  header {{ background:var(--blue); color:white; padding:42px 24px; }}
  header div, main {{ max-width:1180px; margin:auto; }}
  h1 {{ margin:0 0 8px; font-size:32px; }}
  header p {{ margin:0; opacity:.9; }}
  main {{ padding:28px 24px 50px; }}
  .cards {{ display:grid; grid-template-columns:repeat(4,1fr); gap:14px; margin-bottom:28px; }}
  .card, section, .figure, .interactive {{ background:white; border:1px solid #dde3e8; border-radius:8px; }}
  .card {{ padding:16px; }} .card span {{ color:var(--muted); font-size:13px; display:block; }} .card strong {{ font-size:22px; color:var(--blue); }}
  section {{ padding:24px; margin:0 0 22px; break-inside:avoid; }}
  h2 {{ margin:0 0 10px; font-size:23px; color:var(--blue); }}
  h3 {{ margin:20px 0 8px; font-size:17px; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
  .figure {{ padding:14px; margin-top:14px; break-inside:avoid; }}
  .figure img {{ width:100%; height:auto; display:block; }}
  .figure p, .note {{ color:var(--muted); font-size:14px; }}
  .interactive {{ padding:10px; margin-top:14px; }}
  .data-table {{ width:100%; border-collapse:collapse; margin-top:12px; font-size:13px; }}
  .data-table th {{ background:var(--blue); color:white; text-align:left; }}
  .data-table th, .data-table td {{ padding:8px 9px; border:1px solid #d9d9d9; }}
  .data-table tr:nth-child(even) td {{ background:#f4f7fa; }}
  a {{ color:var(--accent); }}
  footer {{ max-width:1180px; margin:auto; padding:0 24px 35px; color:var(--muted); font-size:13px; }}
  @media (max-width:850px) {{ .cards,.grid {{ grid-template-columns:1fr; }} }}
  @media print {{
    body {{ background:white; font-size:10.5pt; }} header {{ padding:24px; }} main {{ padding:18px 20px; }}
    .cards {{ grid-template-columns:repeat(4,1fr); }} .interactive {{ display:none; }}
    section {{ border:none; padding:0; margin-bottom:24px; }} .figure {{ border:none; padding:0; }}
    a {{ color:inherit; text-decoration:none; }} @page {{ size:A4; margin:14mm; }}
  }}
</style>
</head>
<body>
<header><div>
  <h1>Macao Visitor Arrivals and Hotel Performance</h1>
  <p>CISC7204 Data Science and Data Visualization - Class G Team 04</p>
</div></header>
<main>
  <div class="cards">
    <div class="card"><span>Integrated months</span><strong>{len(monthly)}</strong></div>
    <div class="card"><span>Common coverage</span><strong style="font-size:16px">{escape(monthly.month.min())} to {escape(monthly.month.max())}</strong></div>
    <div class="card"><span>Aligned cumulative arrivals</span><strong>{integrated_total/1e6:.2f} M</strong></div>
    <div class="card"><span>Mean hotel occupancy</span><strong>{average_occupancy:.1%}</strong></div>
  </div>

  <section>
    <h2>Scope and data quality</h2>
    <p>The updated monthly package provides a complete visitor-arrival and hotel-occupancy series from {escape(monthly.month.min())} to {escape(monthly.month.max())}. The supplemented January 2025 hotel workbook is included, so integrated calculations use all {len(monthly)} continuous months shared by both core datasets.</p>
    <p>Current-month values are selected from the workbook header year. The Individual Visit Scheme is treated as a subgroup of Mainland China and is never added to source-market totals. Monthly source-market counts and visitor-type counts reconcile to the published totals.</p>
  </section>

  <section>
    <h2>RQ1 Trends and calendar-month patterns</h2>
    <p>Visitor arrivals and hotel occupancy fell sharply during the 2020-2022 disruption period and increased from 2023 onward. The lowest observed monthly total is {int(trough.total_visitors):,} visitors in {escape(trough.month)}, and the largest is {int(peak.total_visitors):,} in {escape(peak.month)}. Calendar-month profiles are presented separately within the recovery period; the most recent profile peaks in calendar month {int(peak_profile.month_of_year)}. These are descriptive patterns, not causal effects.</p>
    <div class="grid">
      <div class="figure"><img src="data:image/png;base64,{figures['F1']}" alt="Visitor arrivals and occupancy trends"><p>Separate panels avoid a dual-axis comparison. The orange line is a labelled three-month moving average.</p></div>
      <div class="figure"><img src="data:image/png;base64,{figures['F2']}" alt="Calendar month visitor profiles"><p>Profiles separate early and recent recovery years instead of pooling the disruption period into a single seasonal index.</p></div>
    </div>
    <div class="interactive">{plotly_trend}</div>
  </section>

  <section>
    <h2>RQ2 Visitor composition</h2>
    <p>During the recovery period, the three largest source markets are {escape(top_text)}. Market shares use mutually exclusive categories; the Individual Visit Scheme is excluded from the denominator because it is contained within Mainland China.</p>
    <div class="grid">
      <div class="figure"><img src="data:image/png;base64,{figures['F3']}" alt="Source market composition"><p>The left panel compares baseline, disruption and recovery shares using 100 percent stacked bars. The right panel shows the largest recovery-period markets.</p></div>
      <div class="figure"><img src="data:image/png;base64,{figures['F4']}" alt="Same-day and overnight visitors"><p>Counts and overnight share are shown separately so that changes in volume are not confused with changes in composition.</p></div>
    </div>
  </section>

  <section>
    <h2>RQ3 Overnight visitors and hotel occupancy</h2>
    <p>Across the common monthly observations, overnight visitors and hotel occupancy have Pearson r={overall_corr.pearson_r:.3f} and Spearman rho={overall_corr.spearman_rho:.3f} (n={int(overall_corr.n)}). The table reports the same association by analytical period and includes total visitors as a sensitivity analysis. These statistics describe co-movement and do not establish causation.</p>
    <div class="grid">
      <div class="figure"><img src="data:image/png;base64,{figures['F5']}" alt="Overnight visitors and hotel occupancy scatterplot"><p>Points are coloured by analytical period and the sample size is shown in the legend.</p></div>
      <div class="figure"><img src="data:image/png;base64,{figures['F6']}" alt="Recovery index heatmap"><p>The recovery index uses the same calendar month in 2019 as 100 and leaves unobserved 2026 months blank.</p></div>
    </div>
    {_format_correlation_table(t4)}
    <div class="interactive">{plotly_scatter}</div>
  </section>

  <section>
    <h2>Methods sources and limitations</h2>
    <p>Visitor arrivals: <a href="{VISITOR_SOURCE_URL}">DSEC Visitor Arrivals</a>. Hotel occupancy: <a href="{HOTEL_SOURCE_URL}">DSEC Package Tours and Hotel Occupancy Rate</a>. Local files were audited on {DATA_RETRIEVAL_DATE}. Counts are persons and occupancy is a percentage of available guest rooms.</p>
    <ul>
      <li>The updated package contains a complete 2019 monthly baseline and continuous visitor coverage through September 2026.</li>
      <li>The January 2025 hotel workbook was supplied separately and is included in the packaged data and integrated calculations.</li>
      <li>2026 is year-to-date through September, so annual totals are not compared.</li>
      <li>Aggregate monthly associations may reflect omitted factors such as room supply, prices, events and policy changes.</li>
      <li>Forecasts and machine-learning predictions are intentionally excluded because they are outside the core research questions and were not supported by valid predictive performance.</li>
    </ul>
  </section>
</main>
<footer>Generated from reviewed result tables. Source: Statistics and Census Service of Macao SAR.</footer>
</body>
</html>"""
    path = OUTPUT_DIR / "report.html"
    path.write_text(html, encoding="utf-8")
    return path


def _summary(bundle: dict[str, pd.DataFrame]) -> str:
    monthly = bundle["monthly"]
    t4 = bundle["t4_correlations"]
    overall = t4[(t4.period == "Overall") & (t4.visitor_measure == "Overnight visitors")].iloc[0]
    peak = monthly.loc[monthly.total_visitors.idxmax()]
    text = (
        "Corrected analysis summary\n"
        "==========================\n"
        f"Integrated coverage: {monthly.month.min()} to {monthly.month.max()} ({len(monthly)} months)\n"
        f"Peak monthly arrivals: {int(peak.total_visitors):,} in {peak.month}\n"
        f"Mean hotel occupancy: {monthly.occupancy_rate.mean():.1%}\n"
        f"Overnight visitors vs occupancy: Pearson r={overall.pearson_r:.3f}, "
        f"Spearman rho={overall.spearman_rho:.3f}, n={int(overall.n)}\n"
        "Interpretation: association only; no causal inference.\n"
    )
    (OUTPUT_DIR / "analysis_summary.txt").write_text(text, encoding="utf-8")
    return text


def run_pipeline() -> dict[str, object]:
    ensure_directories()
    removed = _remove_stale_outputs()
    visitor_monthly, markets, subgroup = load_visitor_data(VISITOR_DIR)
    hotel_monthly, hotel_classes = load_hotel_data(HOTEL_DIR)
    bundle = analysis_bundle(visitor_monthly, hotel_monthly, markets)
    _save_tables(visitor_monthly, markets, subgroup, hotel_monthly, hotel_classes, bundle)
    figure_paths = generate_all_charts(bundle, FIGURE_DIR)
    quality_report = _quality_report(visitor_monthly, markets, hotel_monthly, hotel_classes, bundle, removed)
    report_path = _generate_html(bundle, figure_paths)
    summary = _summary(bundle)
    return {
        "project_root": PROJECT_ROOT,
        "report_path": report_path,
        "figure_paths": figure_paths,
        "removed_stale_outputs": removed,
        "quality_report": quality_report,
        "summary": summary,
        **bundle,
    }


if __name__ == "__main__":
    result = run_pipeline()
    print(result["summary"])
    print(f"HTML report: {result['report_path']}")

