from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)
    print(f"PASS  {message}")


hotel_files = sorted((ROOT / "data/raw/hotel").glob("*.xlsx"))
visitor_files = sorted((ROOT / "data/raw/visitor").glob("*.xlsx"))
spending_files = sorted((ROOT / "data/raw/spending").glob("*.xlsx"))
require(len(hotel_files) == 93, "93 hotel workbooks")
require(len(visitor_files) == 93, "93 visitor workbooks")
require(len(spending_files) == 29, "29 quarterly spending workbooks")

monthly = pd.read_csv(ROOT / "outputs/monthly_integrated.csv", encoding="utf-8-sig")
require(len(monthly) == 93, "93 integrated monthly rows")
require(monthly["month"].is_unique, "month key is unique")
require(monthly["month"].iloc[0] == "2019-01" and monthly["month"].iloc[-1] == "2026-09", "coverage is 2019-01 to 2026-09")
core = ["total_visitors", "overnight_visitors", "same_day_visitors", "occupancy_rate", "period"]
require(not monthly[core].isna().any().any(), "core integrated fields contain no missing values")
require((monthly["type_reconciliation_difference"].abs() <= 1).all(), "visitor type totals reconcile")
jan_2025 = monthly.loc[monthly["month"].eq("2025-01"), "occupancy_rate"]
require(len(jan_2025) == 1 and abs(float(jan_2025.iloc[0]) - 0.898) < 1e-9, "January 2025 hotel occupancy is 89.8%")

expected_tables = [
    "T1_coverage_and_quality.csv",
    "T2_period_descriptive_statistics.csv",
    "T3_source_market_composition.csv",
    "T4_correlation_by_period.csv",
]
for name in expected_tables:
    require((ROOT / "outputs/tables" / name).is_file(), f"table present: {name}")

expected_figures = [
    "F1_trends_and_occupancy.png",
    "F2_calendar_month_profiles.png",
    "F3_source_market_composition.png",
    "F4_visitor_type_composition.png",
    "F5_overnight_vs_occupancy.png",
    "F6_recovery_index_2019.png",
]
for name in expected_figures:
    path = ROOT / "outputs/figures" / name
    require(path.is_file(), f"figure present: {name}")
    with Image.open(path) as image:
        require(image.width >= 2000 and image.height >= 1000, f"figure resolution acceptable: {name}")

require((ROOT / "outputs/report.html").stat().st_size > 1_000_000, "interactive HTML report is present and self-contained")
require((ROOT / "report/cisc7204-Class_G-Team_04-FinalReport.pdf").is_file(), "supplied final report PDF is present")
require((ROOT / "report/cisc7204-Class_G-Team_04-FinalReport.docx").is_file(), "supplied final report DOCX is present")
require((ROOT / "src/pipeline.py").is_file(), "pipeline source is present")

notebook = json.loads((ROOT / "Team_04_Project_Final.ipynb").read_text(encoding="utf-8"))
code_cells = [cell for cell in notebook["cells"] if cell.get("cell_type") == "code"]
errors = [output for cell in code_cells for output in cell.get("outputs", []) if output.get("output_type") == "error"]
require(len(code_cells) == 31, "notebook contains 31 original code cells")
require(not errors, "notebook contains no saved error outputs")
markdown = "\n".join("".join(cell.get("source", [])) for cell in notebook["cells"] if cell.get("cell_type") == "markdown")
for figure in ("F1", "F2", "F3", "F4", "F5", "F6"):
    require(figure in markdown, f"notebook explains {figure}")

print("\nAll package checks passed.")
