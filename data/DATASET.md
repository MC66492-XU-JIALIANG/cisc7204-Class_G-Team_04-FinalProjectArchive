# Dataset Description

## Coverage

The project combines official Macao Statistics and Census Service monthly visitor-arrival and hotel-occupancy workbooks from 2019-01 to 2026-09.

| Folder or file | Records/files | Description |
|---|---:|---|
| `data/raw/hotel/` | 93 workbooks | Monthly hotel occupancy, including the supplemented January 2025 workbook |
| `data/raw/visitor/` | 93 workbooks | Monthly visitor arrivals, visitor type, and source market |
| `data/raw/spending/` | 29 workbooks | Quarterly visitor spending; retained but outside the three core research questions |
| `data/processed/monthly_integrated.csv` | 93 rows | Complete visitor-hotel analytical panel |
| `data/data_dictionary.csv` | 16 rows | Exact fields in the integrated panel |

## Sources

- Visitor arrivals: Macao DSEC statistic 402, <https://www.dsec.gov.mo/en-US/Statistic?id=402>
- Hotel occupancy: Macao DSEC statistic 403, <https://www.dsec.gov.mo/en-US/Statistic?id=403>
- Data retrieval date recorded by the pipeline: 4 November 2026.

## Unit and missing-value rules

- Visitor measures are integer arrivals.
- `occupancy_rate` and `overnight_share` are decimal proportions between 0 and 1.
- Percent changes use percentage units; percentage-point changes use percentage points.
- A true published zero remains zero. Suppressed/unavailable values remain missing.
- Unobserved months after September 2026 are not imputed.

## Integration and validation

- Visitor and hotel totals are unique by `month`.
- Total visitors reconcile to overnight plus same-day visitors within one person.
- Mutually exclusive source-market counts reconcile to the published total; Individual Visit Scheme is stored separately as a Mainland subgroup.
- Visitor and hotel totals are merged one-to-one on month.
- The packaged January 2025 hotel workbook produces an occupancy rate of 89.8% and closes the previous gap.

## Processed panel

`data/processed/monthly_integrated.csv` is a copy of the generated `outputs/monthly_integrated.csv`. It is included so the complete analytical dataset can be inspected without running the parser. Re-running the notebook regenerates the output copy from the raw workbooks.
