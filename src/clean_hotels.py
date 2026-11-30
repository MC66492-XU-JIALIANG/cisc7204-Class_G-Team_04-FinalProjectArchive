from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .clean_visitors import clean_number, extract_year_month, find_total_row, select_current_value_column


CLASS_PATTERNS = {
    "五星級": "5-star",
    "四星級": "4-star",
    "三星級": "3-star",
    "二星級": "2-star",
    "公寓": "Economy accommodation",
    "經濟型住宿": "Economy accommodation",
}


def _find_occupancy_sheet(path: Path) -> str:
    xls = pd.ExcelFile(path)
    for sheet_name in xls.sheet_names:
        if str(sheet_name).startswith("目錄"):
            continue
        head = pd.read_excel(path, sheet_name=sheet_name, header=None, nrows=18)
        text = " ".join(str(value) for value in head.values.flat)
        # The 2019 workbooks use the shorter label "入住率" while later
        # releases use "客房平均入住率". Exclude cumulative sheets so the
        # selected table always represents the file month.
        is_occupancy = (
            "入住率" in text
            or "Average Occupancy Rate" in text
            or "TAXA DE OCUPAÇÃO" in text.upper()
        )
        is_cumulative = "累計" in text or "ACUMULADO" in text.upper()
        if is_occupancy and not is_cumulative:
            return sheet_name
    raise ValueError(f"Occupancy sheet not found in {path.name}")


def _class_name(raw: object) -> str | None:
    text = str(raw)
    for pattern, normalized in CLASS_PATTERNS.items():
        if pattern in text:
            return normalized
    return None


def load_hotel_data(hotel_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    overall_records: list[dict] = []
    class_records: list[dict] = []

    files = sorted(hotel_dir.glob("C_EOH_*.xlsx"))
    if not files:
        raise FileNotFoundError(f"No hotel workbooks found in {hotel_dir}")

    for path in files:
        year, month = extract_year_month(path.stem)
        month_key = f"{year}-{month:02d}"
        sheet_name = _find_occupancy_sheet(path)
        df = pd.read_excel(path, sheet_name=sheet_name, header=None)
        total_row = find_total_row(df)
        value_col = select_current_value_column(df, total_row, year)
        total_value = clean_number(df.iloc[total_row, value_col])
        if pd.isna(total_value) or not 0 <= total_value <= 100:
            raise ValueError(f"Invalid occupancy value in {path.name}")

        overall_records.append(
            {
                "month": month_key,
                "occupancy_rate": total_value / 100,
                "source_file": path.name,
                "source_sheet": sheet_name,
                "value_column": value_col,
            }
        )

        seen_classes: set[str] = set()
        for row in range(total_row + 1, len(df)):
            raw = df.iloc[row, 0]
            if "資料來源" in str(raw):
                break
            hotel_class = _class_name(raw)
            if hotel_class is None or hotel_class in seen_classes:
                continue
            value = clean_number(df.iloc[row, value_col])
            if pd.isna(value):
                continue
            if not 0 <= value <= 100:
                raise ValueError(f"Invalid {hotel_class} occupancy in {path.name}")
            seen_classes.add(hotel_class)
            class_records.append(
                {
                    "month": month_key,
                    "hotel_class": hotel_class,
                    "occupancy_rate": value / 100,
                    "source_file": path.name,
                }
            )

    overall = pd.DataFrame(overall_records).sort_values("month").reset_index(drop=True)
    classes = pd.DataFrame(class_records).sort_values(["month", "hotel_class"]).reset_index(drop=True)

    if overall.duplicated("month").any():
        raise ValueError("Duplicate hotel month keys found")
    if classes.duplicated(["month", "hotel_class"]).any():
        raise ValueError("Duplicate hotel month-class keys found")
    if not overall["occupancy_rate"].between(0, 1).all():
        raise ValueError("Hotel occupancy outside 0-100 percent")

    return overall, classes

