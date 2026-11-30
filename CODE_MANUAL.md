# Code manual — CISC7204 Class G, Team 04

This manual explains how the code in this archive is organised, how it runs, what each stage produces, and how the outputs are checked. It is written for a reviewer who wants to read the analysis without reverse-engineering the notebook, and for a future maintainer who wants to change one figure without breaking the others.

---

## 1. Environment and dependencies

| Item | Value |
|---|---|
| Python | 3.9+ (the reference run used 3.12; the notebook metadata records 3.14) |
| Notebook kernel | `python3` (`ipykernel`) |
| Verification only | `pillow>=10.0` |
| Full pipeline (not shipped) | `pandas>=2.2`, `numpy>=1.26`, `matplotlib>=3.8`, `plotly>=5.20`, `openpyxl>=3.1` |
| Runtime | CPU only; the full pipeline takes about two minutes on a laptop |

`requirements.txt` deliberately installs only what the verification harness needs, because that is the only executable code in this archive.

---

## 2. Repository map — what runs and what is frozen

```
Team_04_Project_Final.ipynb     executable narrative + frozen outputs
verification/verify_outputs.py  executable checker (12 checks)
data/processed/                 frozen data
outputs/tables/                 frozen results
figures/                        frozen visuals
report/                         frozen document
```

Only two things in this archive execute: `verification/verify_outputs.py` and, if the raw data are supplied, the notebook. Everything else is a frozen artefact whose integrity is checked by reading it.

---

## 3. The notebook at a glance

`Team_04_Project_Final.ipynb` has 56 cells (31 code, 25 markdown). The cell map below is the authoritative index; if you add a cell, update this table.

| Cells | Section | What happens | Why it is there |
|---|---|---|---|
| 0–1 | Title / run status | Project title, the frozen-run statement, what a full re-run needs. | Tells the reader how to read the embedded outputs. |
| 2–3 | Setup | Imports, `PROJECT_ROOT`, `RAW_DIR`, `OUTPUT_DIR`, counts of raw workbooks per sub-folder. | Establishes the one path convention used everywhere else. |
| 4–5 | 1. Utilities | `extract_year_month()` parses `M6` / `M06` / `2021-09` / `202109` / Chinese month names; `clean_number()` maps `-` to 0 and `..` to NaN; two asserts. | One parser, one cleaner, tested at the top instead of inline in every section. |
| 6–7 | 2. Hotel parsing | `result = run_pipeline()`; loads the two hotel CSVs; prints the month count, the missing months and the 2025-01 row. | The 2025-01 gap fix is visible and testable. |
| 8–9 | 3. Visitor parsing | Loads visitor, source-market and IVS CSVs; builds the long table used downstream; prints 32 source markets. | Confirms the three arrival measures and the market dimension. |
| 10–11 | 4. Geographic scope | Leaves the province-level frame empty and states the scope decision. | The proposal fixed the unit at Macao overall; province detail is out of scope. |
| 12–13 | 5. Hotel classes | Joins hotel-class rows to the monthly frame. | Supports the class breakdown without changing the total. |
| 14–15 | 6. Spending (quarterly) | Counts the quarterly spending workbooks and states they are excluded. | Keeps the three research questions on monthly data only. |
| 16–17 | 7. Integration | Loads `monthly_integrated.csv`, asserts unique keys, reconciliation and 93 rows, prints the coverage table. | This is the single quality gate the analysis depends on. |
| 18–20 | 8. Analysis | Pulls `monthly`, `profiles`, `t2_descriptive`, `t3_markets`, `t4_correlations` out of `result`; prints the summary block. | T1–T4 are computed once, here, and reused everywhere. |
| 21–30 | 9. Figures F1–F4 | Each figure is displayed, then explained under Cairo's five questions (9.1 is the framework). | The five-question blocks are the assignment's visual-critique requirement. |
| 31–39 | 10. F5, F6, support tables | F5 and F6 with their five-question blocks, then the T3 / T4 / T2 tables and the six-figure summary table. | The relationship and the calendar view of recovery, plus the tables behind them. |
| 40–41 | 11. HTML report | Prints the report path and embeds `report.html` in an `IFrame`. | One interactive artefact for a reader who wants to hover over months. |
| 42–44 | 12. Scope checks | Prints that the cross-city maps were excluded. | Documents the decision rather than silently dropping code. |
| 45–48 | 13. Recovery index | Recovery-index tail (last 18 months), calendar-month profiles. | The descriptive replacement for the four-month forecast. |
| 49–51 | 14. Sensitivity | Re-runs the association with total visitors as the alternative measure. | Shows the result is not an artefact of one variable choice. |
| 52–55 | 15. Conclusions | Findings, limitations, output inventory, link to the HTML report, final asserts (93 rows, unique months, no nulls, six figures, HTML exists). | Ends with the same invariants the analysis started from. |

**Design rule for the notebook.** A section may read `result[...]` and print it, but it may not recompute a headline number. T1–T4 come from one place; the notebook displays them.

---

## 4. The `run_pipeline()` contract

The notebook calls `from src.pipeline import run_pipeline` and then treats the return value as a dictionary. The module itself is not part of this archive (see §10), so the contract below is what the notebook expects, and it is the interface a replacement module must satisfy.

| Key | Type | Contents | Used in |
|---|---|---|---|
| `monthly` | `DataFrame`, 93 rows | `month`, `year`, `period`, `total_visitors`, `same_day_visitors`, `overnight_visitors`, `occupancy_rate`, `recovery_index_2019` | 8, 13, 14, 15 |
| `seasonality` | `DataFrame` | Month-of-year seasonality summary | 8 |
| `profiles` | `DataFrame` | `profile_period`, `month_of_year`, `mean_visitors`, `n` | 8, 13 |
| `t2_descriptive` | `DataFrame` | `period`, `measure`, `n`, `mean`, `median`, `minimum`, `maximum` | 8 |
| `t3_markets` | `DataFrame` | `period`, `source_market`, `visitor_count`, `n_months`, `period_total`, `composition_share` | 8, 10 |
| `t4_correlations` | `DataFrame` | `period`, `visitor_measure`, `n`, `pearson_r`, `spearman_rho`, `interpretation` | 8, 14 |
| `summary` | `str` | Human-readable headline block printed in cell 20 | 8 |
| `figure_paths` | `dict[str, Path]` | Keys `F1`–`F6`, absolute paths to the PNGs | 9, 10 |
| `report_path` | `Path` | Path to the generated HTML report | 11, 15 |

Side effects of a full run, all relative to the project root:

```text
outputs/hotel_occupancy_clean.csv
outputs/hotel_occupancy_by_class_clean.csv
outputs/visitor_monthly_clean.csv
outputs/source_markets_clean.csv
outputs/individual_visit_subgroup.csv
outputs/monthly_integrated.csv
outputs/tables/T1_coverage_and_quality.csv
outputs/tables/T2_period_descriptive_statistics.csv
outputs/tables/T3_source_market_composition.csv
outputs/tables/T4_correlation_by_period.csv
outputs/report.html
outputs/figures/F1…F6  (also copied to figures/)
```

A replacement module must be **idempotent**: running it twice must not append rows, and it must fail loudly rather than interpolate a missing month.

---

## 5. Figure build rules

All six figures are built from T1–T4 and the integrated panel, and they share one visual grammar. These rules are why the Cairo blocks in the notebook can make checkable claims.

| Rule | Why |
|---|---|
| No dual axis, ever. Two units get two panels. | The height of a dual-axis line depends on an arbitrary scale choice. |
| Zero baseline for bars, areas and the arrivals axis. | Bars encode magnitude by length; a truncated baseline exaggerates differences. |
| No 3D, no pie charts, no gradient fills. | Area and angle distort; the project has no decoration budget. |
| Every figure carries a title, unit, period, source line and `n` where relevant. | A reader must be able to reconstruct the claim from the figure alone. |
| Direct labels on the values that matter; a legend that does not require a hunt. | Comparison should not need a second lookup. |
| Unobserved months are blank, never zero. | A blank month is missing data; a zero month is a measurement. |
| One restrained palette (navy / teal / gold / brick), consistent meaning across figures. | Colour identifies a series or a period, not a mood. |
| Export at ≥ 2400 px wide, ≥ 200 dpi. | The figures are placed at print width in a 39-page A4 report. |

The three "period" colours (baseline / disruption / recovery) are chosen once and reused in F2 and F5; the two "trip type" colours (overnight / same-day) are reused in F4. F1 and F3 use colour for series identity instead, which is why their palettes differ by role, not by accident.

---

## 6. Result table schemas

**T1 `T1_period_summary.csv`** — 4 rows × 6 columns

`period`, `n`, `mean_arrivals_m`, `mean_occupancy_pct`, `arrivals_vs_2019_pct`, `occupancy_vs_2019_pct`

**T2 `T2_source_market_shares.csv`** — 5 rows × 4 columns

`market`, `recovery_share_pct`, `disruption_share_pct`, `note`

**T3 `T3_correlations.csv`** — 4 rows × 4 columns

`period`, `n`, `pearson`, `spearman`

**T4 `T4_recovery_index.csv`** — 8 rows × 13 columns

`year`, `jan` … `dec`; index where the same month of 2019 = 100; blank cells in October–December 2026 are unobserved.

All four are UTF-8 with a header row and no index column. The verification harness checks the row and column counts, not the values — the values are checked separately through `verification/key_results.csv`.

---

## 7. The verification harness

`verification/verify_outputs.py` is a single-file, dependency-light checker. It reads the package from `--package` (default: the current directory) and runs twelve checks:

1. Panel coverage — 93 rows, 93 unique months, 2019-01 to 2026-09.
2. T1 — 4 rows × 6 columns.
3. T2 — 5 rows × 4 columns.
4. T3 — 4 rows × 4 columns.
5. T4 — 8 rows × 13 columns.
6–11. F1–F6 — present, and at least 2400 px wide (Pillow is optional; without it the width is not checked).
12. Key values — the 15 values in `verification/key_results.csv` are within their stated tolerance of the `EXPECTED` block in the script.

Exit codes: `0` when all twelve pass, `1` when any check fails. Each line is printed as `[nn/12] label PASS/FAIL detail`, so a failure names itself.

To add a check, add an entry to `EXPECTED` (value + tolerance) **and** the corresponding row to `key_results.csv`, then add the check to `checks` in `main()`. To change a check, change the data or explain the difference — never relax the expected value to make a failing output pass.

---

## 8. Where the quality rules are enforced

| Rule | Enforced in code | Enforced by review |
|---|---|---|
| Q1 93 rows | `assert len(monthly_integrated) == 93` (cell 17) and `assert len(monthly_analysis) == 93` (cell 55) | — |
| Q2 unique month | `assert ...["month"].is_unique` (cells 17, 55) | — |
| Q3 contiguous months | Month count and missing-month print (cell 7) | Visual check of `panel_months.csv` |
| Q4 type reconciliation | `assert (type_reconciliation_difference.abs() <= 1).all()` (cell 17) | — |
| Q5 shares sum to 100% | — | T2 row `Total` |
| Q6 occupancy in 0–100% | — | F1 axis and T1 range |
| Q7 2026 is YTD | — | F2 "2023+ (Jan–Sep)" label, F6 blank cells |
| Q8 IVS inside Mainland | Comment in cells 8 and 10 | T2 note; F3 footnote |
| Q9 figure checklist | — | Cairo blocks in cells 24–36 |
| Q10 number traceability | — | `verification/key_results.csv` |

The split is deliberate: mechanical invariants are asserted so a broken run stops; interpretive rules are reviewed because a script cannot tell whether a title states the right takeaway.

---

## 9. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `ModuleNotFoundError: src` when running the notebook | `src/pipeline.py` is not in this archive. | Use the frozen outputs, or restore `src/` and `data/raw/` (§10). |
| `UnicodeDecodeError` reading a raw workbook | The workbook is not the expected `.xlsx` or was re-saved in another format. | Re-save as `.xlsx`; check the path and the sheet name. |
| Month key parse failure | A different date format or a merged header row. | Inspect the first ten rows; extend `extract_year_month()`, do not hand-edit the data. |
| Totals do not reconcile | Components come from different tables or a category is double-counted. | Use the published total as the denominator; check the IVS treatment. |
| Panel has fewer than 93 months | A month is missing from one series, or the merge dropped it. | Do not interpolate; inspect the source and record the gap. |
| Figure differs from the report | Font substitution or resizing by the exporter. | Use the supplied PNGs at their intended width; check the PDF at 100%. |
| Verification fails after a DSEC revision | A historical value changed. | Re-run the pipeline; update T1–T4, F1–F6 and the report; record the revision. |
| `verification/key_results.csv` disagrees with the report | One of them was edited after the last review. | Trace the number to T1–T4; fix the wrong one; re-run the harness. |

---

## 10. Known gaps and how to close them

1. **`src/` is not included.** The notebook imports `src.pipeline.run_pipeline`; the module lived in the project workspace and was not part of the frozen kit. The contract in §4 is complete enough to re-implement or restore it.
2. **`data/raw/` is not included.** 186 monthly DSEC workbooks plus 29 quarterly spending workbooks are public but bulky. `data/DATASET.md` §5 gives the exact layout and file names.
3. **Cell 41's stored output** prints an absolute path from the machine that produced the notebook. Re-running regenerates it; the archive does not depend on that path.
4. **No automated figure-regression test.** F1–F6 are checked for presence and width, not for pixel equality. A pixel test would fail on any matplotlib minor-version change and would not catch a wrong number anyway; the key-value check is the stronger guard.
5. **Interactive HTML not shipped.** `outputs/report.html` is produced by the pipeline and is not in this archive. The static figures and the PDF carry the same argument.
