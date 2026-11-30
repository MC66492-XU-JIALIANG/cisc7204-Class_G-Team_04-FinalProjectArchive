from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd


SHEET_TYPES = {
    "1": "total_visitors",
    "5": "same_day_visitors",
    "9": "overnight_visitors",
}

MARKET_NORMALIZATION = {
    "香港特區": "香港",
    "香港特別行政區": "香港",
    "台灣地區": "台灣",
}


def extract_year_month(filename: str) -> tuple[int, int]:
    # Most DSEC files use a zero-padded month, but the supplied June 2020
    # workbook is named C_MV_TAB_2020_M6.xlsx. Accept both M6 and M06.
    match = re.search(r"(20\d{2})_M(\d{1,2})(?!\d)", filename)
    if not match:
        raise ValueError(f"Cannot parse year and month from {filename}")
    year, month = int(match.group(1)), int(match.group(2))
    if not 1 <= month <= 12:
        raise ValueError(f"Invalid month in {filename}")
    return year, month


def clean_number(value: object) -> float:
    """Parse DSEC cells while keeping zero and unavailable values distinct.

    DSEC uses '-' for a published nil value in these tables. '..' and '...'
    are treated as unavailable and remain missing.
    """
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    text = str(value).strip().replace(" ", "").replace(",", "").replace("\u00a0", "")
    if text in {"", "nan", "..", "..."}:
        return np.nan
    if text == "-":
        return 0.0
    try:
        return float(text)
    except ValueError:
        return np.nan


def _header_year(value: object) -> int | None:
    if isinstance(value, pd.Timestamp):
        return int(value.year)
    if isinstance(value, (int, float)) and 2000 <= value <= 2100:
        return int(value)
    match = re.search(r"20\d{2}", str(value))
    return int(match.group()) if match else None


def find_total_row(df: pd.DataFrame) -> int:
    for row in range(len(df)):
        if "總數" in str(df.iloc[row, 0]):
            return row
    raise ValueError("Published total row was not found")


def select_current_value_column(df: pd.DataFrame, total_row: int, target_year: int) -> int:
    """Select the current-month value column from the table header.

    Column order changes in 2025. The smallest numeric column whose header
    explicitly contains the file year is the current-month column; later
    matching columns are cumulative values.
    """
    candidates: list[int] = []
    for col in range(1, df.shape[1]):
        value = clean_number(df.iloc[total_row, col])
        if pd.isna(value):
            continue
        header_matches = any(
            _header_year(df.iloc[row, col]) == target_year
            for row in range(max(0, total_row - 9), total_row)
        )
        if header_matches:
            candidates.append(col)
    if not candidates:
        raise ValueError(f"No value column matched target year {target_year}")
    return min(candidates)


def _first_label(df: pd.DataFrame, row: int) -> str:
    for col in range(min(3, df.shape[1])):
        raw = df.iloc[row, col]
        if pd.isna(raw):
            continue
        text = str(raw).strip()
        if text and text.lower() != "nan":
            return text.split("\n")[0].strip()
    return ""


def normalize_market(label: str) -> str:
    label = label.strip()
    return MARKET_NORMALIZATION.get(label, label)


def _parse_sheet(path: Path, sheet_name: str, measure_name: str) -> tuple[dict, list[dict]]:
    year, month = extract_year_month(path.stem)
    df = pd.read_excel(path, sheet_name=sheet_name, header=None)
    total_row = find_total_row(df)
    value_col = select_current_value_column(df, total_row, year)
    total = clean_number(df.iloc[total_row, value_col])
    if pd.isna(total) or total < 0:
        raise ValueError(f"Invalid published total in {path.name} sheet {sheet_name}")

    month_key = f"{year}-{month:02d}"
    summary = {
        "month": month_key,
        "measure": measure_name,
        "published_total": int(round(total)),
        "source_file": path.name,
        "source_sheet": sheet_name,
        "value_column": value_col,
    }

    categories: list[dict] = []
    if measure_name != "total_visitors":
        return summary, categories

    for row in range(total_row + 1, len(df)):
        first_cells = " ".join(str(df.iloc[row, col]) for col in range(min(3, df.shape[1])))
        if "資料來源" in first_cells:
            break
        label = _first_label(df, row)
        if not label or label in {"總數", "Total"}:
            continue
        value = clean_number(df.iloc[row, value_col])
        if pd.isna(value):
            continue
        is_subgroup = "個人遊" in label or "Individual Visit" in first_cells
        categories.append(
            {
                "month": month_key,
                "source_market": normalize_market(label),
                "visitor_count": int(round(value)),
                "is_subgroup": is_subgroup,
                "source_file": path.name,
            }
        )
    return summary, categories


def load_visitor_data(visitor_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    summaries: list[dict] = []
    categories: list[dict] = []

    files = sorted(visitor_dir.glob("C_MV_*.xlsx"))
    if not files:
        raise FileNotFoundError(f"No visitor workbooks found in {visitor_dir}")

    for path in files:
        xls = pd.ExcelFile(path)
        for sheet_name, measure_name in SHEET_TYPES.items():
            if sheet_name not in xls.sheet_names:
                raise ValueError(f"Required sheet {sheet_name} missing from {path.name}")
            summary, parsed_categories = _parse_sheet(path, sheet_name, measure_name)
            summaries.append(summary)
            categories.extend(parsed_categories)

    summary_df = pd.DataFrame(summaries)
    if summary_df.duplicated(["month", "measure"]).any():
        raise ValueError("Duplicate visitor month-measure keys found")

    monthly = (
        summary_df.pivot(index="month", columns="measure", values="published_total")
        .reset_index()
        .rename_axis(columns=None)
        .sort_values("month")
        .reset_index(drop=True)
    )
    required = {"total_visitors", "same_day_visitors", "overnight_visitors"}
    if not required.issubset(monthly.columns):
        raise ValueError(f"Missing visitor measures: {sorted(required - set(monthly.columns))}")
    if (monthly[list(required)] < 0).any().any():
        raise ValueError("Negative visitor counts found")

    monthly["type_reconciliation_difference"] = (
        monthly["total_visitors"]
        - monthly["same_day_visitors"]
        - monthly["overnight_visitors"]
    )
    if (monthly["type_reconciliation_difference"].abs() > 1).any():
        bad = monthly.loc[monthly["type_reconciliation_difference"].abs() > 1, "month"].tolist()
        raise ValueError(f"Visitor type totals do not reconcile for: {bad}")

    category_df = pd.DataFrame(categories)
    subgroup_df = category_df[category_df["is_subgroup"]].copy()
    markets = category_df[~category_df["is_subgroup"]].copy()
    markets = (
        markets.groupby(["month", "source_market"], as_index=False)
        .agg(visitor_count=("visitor_count", "sum"), source_file=("source_file", "first"))
        .sort_values(["month", "visitor_count"], ascending=[True, False])
        .reset_index(drop=True)
    )

    market_totals = markets.groupby("month", as_index=False)["visitor_count"].sum()
    validation = monthly[["month", "total_visitors"]].merge(market_totals, on="month", how="left")
    validation["market_reconciliation_difference"] = validation["total_visitors"] - validation["visitor_count"]
    if (validation["market_reconciliation_difference"].abs() > 1).any():
        bad = validation.loc[validation["market_reconciliation_difference"].abs() > 1, "month"].tolist()
        raise ValueError(f"Source-market totals do not reconcile for: {bad}")

    return monthly, markets, subgroup_df.reset_index(drop=True)

