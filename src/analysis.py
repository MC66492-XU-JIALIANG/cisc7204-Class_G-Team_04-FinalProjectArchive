from __future__ import annotations

import numpy as np
import pandas as pd


def period_label(month: str) -> str:
    if month <= "2019-12":
        return "Baseline 2019"
    if month <= "2022-12":
        return "Disruption 2020-2022"
    return "Recovery 2023+"


def profile_label(year: int) -> str | None:
    if year in (2023, 2024):
        return "Early recovery 2023-2024"
    if year in (2025, 2026):
        return "Recent 2025-2026"
    return None


def integrate_monthly(visitor_monthly: pd.DataFrame, hotel_monthly: pd.DataFrame) -> pd.DataFrame:
    monthly = visitor_monthly.merge(
        hotel_monthly[["month", "occupancy_rate"]],
        on="month",
        how="inner",
        validate="one_to_one",
    ).sort_values("month").reset_index(drop=True)
    monthly["date"] = pd.to_datetime(monthly["month"], format="%Y-%m")
    monthly["year"] = monthly["date"].dt.year
    monthly["month_of_year"] = monthly["date"].dt.month
    monthly["period"] = monthly["month"].map(period_label)
    monthly["profile_period"] = monthly["year"].map(profile_label)
    monthly["overnight_share"] = monthly["overnight_visitors"] / monthly["total_visitors"]
    monthly["total_visitors_ma3"] = monthly["total_visitors"].rolling(3, min_periods=1).mean()
    monthly["visitor_yoy_pct"] = monthly["total_visitors"].pct_change(12) * 100
    monthly["occupancy_yoy_pp"] = monthly["occupancy_rate"].diff(12) * 100

    baseline_2019 = (
        monthly[monthly["year"] == 2019]
        .set_index("month_of_year")["total_visitors"]
        .to_dict()
    )
    if len(baseline_2019) != 12:
        raise ValueError("A complete 12-month 2019 visitor baseline is required")
    monthly["recovery_index_2019"] = monthly.apply(
        lambda row: (
            row["total_visitors"] / baseline_2019[row["month_of_year"]] * 100
            if row["year"] >= 2020 and row["month_of_year"] in baseline_2019
            else np.nan
        ),
        axis=1,
    )
    return monthly


def coverage_table(visitor_monthly: pd.DataFrame, hotel_monthly: pd.DataFrame, monthly: pd.DataFrame) -> pd.DataFrame:
    visitor_periods = set(pd.period_range(visitor_monthly.month.min(), visitor_monthly.month.max(), freq="M").astype(str))
    hotel_periods = set(pd.period_range(hotel_monthly.month.min(), hotel_monthly.month.max(), freq="M").astype(str))
    visitor_missing = sorted(visitor_periods - set(visitor_monthly.month))
    hotel_missing = sorted(hotel_periods - set(hotel_monthly.month))
    rows = [
        {
            "dataset": "Visitor arrivals",
            "start_month": visitor_monthly.month.min(),
            "end_month": visitor_monthly.month.max(),
            "observations": len(visitor_monthly),
            "missing_months": ", ".join(visitor_missing) or "None",
            "key_validation": "Passed",
        },
        {
            "dataset": "Hotel occupancy",
            "start_month": hotel_monthly.month.min(),
            "end_month": hotel_monthly.month.max(),
            "observations": len(hotel_monthly),
            "missing_months": ", ".join(hotel_missing) or "None",
            "key_validation": "Passed",
        },
        {
            "dataset": "Integrated monthly",
            "start_month": monthly.month.min(),
            "end_month": monthly.month.max(),
            "observations": len(monthly),
            "missing_months": ", ".join(sorted(set(visitor_monthly.month) - set(monthly.month))) or "None",
            "key_validation": "One-to-one merge passed",
        },
    ]
    return pd.DataFrame(rows)


def descriptive_table(monthly: pd.DataFrame) -> pd.DataFrame:
    measures = {
        "total_visitors": "Total visitors",
        "overnight_visitors": "Overnight visitors",
        "same_day_visitors": "Same-day visitors",
        "occupancy_rate": "Hotel occupancy rate",
    }
    rows: list[dict] = []
    for period, period_df in monthly.groupby("period", sort=False):
        for column, label in measures.items():
            series = period_df[column].dropna()
            rows.append(
                {
                    "period": period,
                    "measure": label,
                    "n": len(series),
                    "mean": series.mean(),
                    "median": series.median(),
                    "minimum": series.min(),
                    "maximum": series.max(),
                }
            )
    return pd.DataFrame(rows)


def source_market_table(markets: pd.DataFrame) -> pd.DataFrame:
    data = markets.copy()
    data["period"] = data["month"].map(period_label)
    summary = (
        data.groupby(["period", "source_market"], as_index=False)
        .agg(visitor_count=("visitor_count", "sum"), n_months=("month", "nunique"))
    )
    summary["period_total"] = summary.groupby("period")["visitor_count"].transform("sum")
    summary["composition_share"] = summary["visitor_count"] / summary["period_total"]
    return summary.sort_values(["period", "composition_share"], ascending=[True, False]).reset_index(drop=True)


def correlation_table(monthly: pd.DataFrame) -> pd.DataFrame:
    groups: list[tuple[str, pd.DataFrame]] = [("Overall", monthly)]
    groups.extend((period, period_df) for period, period_df in monthly.groupby("period", sort=False))
    rows: list[dict] = []
    for period, period_df in groups:
        for visitor_column, visitor_label in (
            ("overnight_visitors", "Overnight visitors"),
            ("total_visitors", "Total visitors sensitivity"),
        ):
            pair = period_df[[visitor_column, "occupancy_rate"]].dropna()
            rows.append(
                {
                    "period": period,
                    "visitor_measure": visitor_label,
                    "n": len(pair),
                    "pearson_r": pair[visitor_column].corr(pair["occupancy_rate"], method="pearson"),
                    "spearman_rho": pair[visitor_column].corr(pair["occupancy_rate"], method="spearman"),
                    "interpretation": "Association only; no causal inference",
                }
            )
    return pd.DataFrame(rows)


def seasonality_table(monthly: pd.DataFrame) -> pd.DataFrame:
    recovery = monthly[monthly["period"] == "Recovery 2023+"].copy()
    summary = (
        recovery.groupby("month_of_year", as_index=False)
        .agg(mean_visitors=("total_visitors", "mean"), n=("total_visitors", "size"))
    )
    summary["season_index"] = summary["mean_visitors"] / recovery["total_visitors"].mean()
    return summary


def profile_table(monthly: pd.DataFrame) -> pd.DataFrame:
    data = monthly.dropna(subset=["profile_period"]).copy()
    return (
        data.groupby(["profile_period", "month_of_year"], as_index=False)
        .agg(mean_visitors=("total_visitors", "mean"), n=("total_visitors", "size"))
    )


def analysis_bundle(
    visitor_monthly: pd.DataFrame,
    hotel_monthly: pd.DataFrame,
    markets: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    monthly = integrate_monthly(visitor_monthly, hotel_monthly)
    return {
        "monthly": monthly,
        "t1_coverage": coverage_table(visitor_monthly, hotel_monthly, monthly),
        "t2_descriptive": descriptive_table(monthly),
        "t3_markets": source_market_table(markets),
        "t4_correlations": correlation_table(monthly),
        "seasonality": seasonality_table(monthly),
        "profiles": profile_table(monthly),
    }

