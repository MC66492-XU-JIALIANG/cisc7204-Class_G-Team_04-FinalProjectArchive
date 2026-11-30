# Data Quality Report

## Scope

The available raw files cover visitor arrivals from 2019-01 to 2026-09 and hotel occupancy from 2019-01 to 2026-09. The integrated analysis contains 93 continuous months, including the supplemented January 2025 hotel workbook.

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
- Visitor total equals overnight plus same-day visitors within one person: passed for 93 months.
- Source-market counts excluding the Individual Visit Scheme subgroup equal the published total within one person: passed for 93 months.
- Occupancy rates remain within 0 to 100 percent: passed for 93 months.
- Integrated merge is one-to-one on month: passed for 93 months.

## Hotel Class Coverage

| hotel_class           |   months |
|:----------------------|---------:|
| 2-star                |       93 |
| 3-star                |       93 |
| 4-star                |       93 |
| 5-star                |       93 |
| Economy accommodation |       93 |

## Remaining Limitations

- The January 2025 hotel workbook was supplied separately and is included in the packaged raw data and all integrated calculations.
- 2026 contains January to September only. Calendar-month comparisons label 2026 as year-to-date and avoid annual totals.
- Period labels are descriptive. They do not identify causal effects of the pandemic or policy changes.
- Quarterly spending files remain in the data package but are outside the three visitor-arrival and hotel-performance research questions in this report.
- Geographic maps and visitor forecasting were removed from the core report because they were not required to answer the three research questions and introduced unsupported interpretation.

## Removed Stale Outputs

- None
