# Code Manual

## 1. Entry points

- Primary deliverable: `Team_04_Project_Final.ipynb`
- Programmatic pipeline: `python -m src.pipeline`
- Fast verification: `python verification/verify_package.py`
- Transformation tests: `python -m pytest -q`

The notebook is the narrative analysis. Its main computational call is `src.pipeline.run_pipeline()`, so the notebook and HTML use the same cleaned data, tables, and figures.

## 2. Source modules

| Module | Responsibility |
|---|---|
| `src/config.py` | Project paths, source URLs, and output directories |
| `src/clean_visitors.py` | Parse monthly visitor workbooks, normalize labels, separate the Individual Visit Scheme subgroup, and validate totals |
| `src/clean_hotels.py` | Parse total and hotel-class occupancy, including historical sheet-layout differences |
| `src/analysis.py` | One-to-one monthly integration, period labels, descriptive statistics, composition shares, correlations, and the 2019 recovery index |
| `src/charts.py` | Generate F1-F6 as high-resolution PNG files |
| `src/pipeline.py` | Orchestrate the run, save CSV outputs, create the quality report, and build the standalone HTML |

## 3. Processing sequence

1. Discover the official workbooks under `data/raw/hotel/` and `data/raw/visitor/`.
2. Parse the year and month from each filename.
3. Select the current-month values from each workbook's own year/header layout.
4. Normalize visitor-market and hotel-class labels.
5. Validate unique month keys and visitor-type/source-market reconciliations.
6. Join visitor and hotel totals one-to-one on `month`.
7. Derive period, date, overnight share, moving average, year-on-year measures, and same-month 2019 recovery index.
8. Save the cleaned CSV files and T1-T4.
9. Generate F1-F6.
10. Build `outputs/report.html` from the same tables and figures.

## 4. Key analytical definitions

- `Baseline 2019`: January-December 2019.
- `Disruption 2020-2022`: January 2020-December 2022.
- `Recovery 2023+`: January 2023-September 2026.
- `occupancy_rate`: decimal proportion from 0 to 1; display as a percentage.
- `overnight_share`: `overnight_visitors / total_visitors`.
- `recovery_index_2019`: current value divided by the same calendar month in 2019, multiplied by 100.
- Individual Visit Scheme counts are retained as a Mainland subgroup and excluded from mutually exclusive market totals.

## 5. January 2025 correction

The original data package lacked the January 2025 hotel workbook. The official supplied workbook is now stored as `data/raw/hotel/C_EOH_FR_2025_M01.xlsx`. The parser produces an overall occupancy rate of `0.898` (89.8%), giving 93 continuous hotel months and 93 integrated months.

## 6. Notebook structure

The notebook preserves the original 47-cell project order and adds nine Markdown cells for reproducibility and the required Alberto Cairo five-question assessment of F1-F6. The 31 code cells remain based on the original project logic, with repeated parsing centralized in `src/`.

## 7. Output contract

`run_pipeline()` returns the integrated monthly data, supporting analytical tables, figure paths, and the HTML path. It also writes every output listed in `README.md`. The final notebook asserts:

- 93 integrated months;
- unique month keys;
- no missing core variables;
- six generated figures; and
- an existing HTML report.

## 8. Testing

`tests/test_transformations.py` checks filename parsing, numeric cleaning, label normalization, and core transformations. `verification/verify_package.py` checks source counts, complete month coverage, January 2025, visitor-type reconciliation, output presence, figure dimensions, and notebook error outputs.

For the strongest test, run the notebook from top to bottom in a newly extracted copy. This reads the packaged raw workbooks and regenerates all outputs without relying on the saved notebook display state.

## 9. Known limitations

- 2026 covers January-September only.
- Calendar-month comparisons are descriptive and are not formal seasonal adjustment.
- Correlation does not establish causation.
- DSEC workbook layouts vary across years; the parsers use explicit header and reconciliation checks to reduce silent column-selection errors.
