# Dataset description — Macao visitor arrivals and hotel occupancy, 2019-01 to 2026-09

This note describes the data behind the project: where it comes from, what it covers, how each field is derived, what is shipped in this archive, and how to obtain the raw workbooks for a full reproduction. It is written so that a reviewer can judge the data without opening the notebook, and so that a future team can rebuild the panel from the two public sources.

---

## 1. What ships in this archive

The archive carries the **frozen evidence base** rather than the raw sources:

| Path | What it is | Rows |
|---|---|---|
| `data/processed/panel_months.csv` | Coverage manifest: the 93 canonical month keys of the integrated panel, 2019-01 to 2026-09. | 93 |
| `data/data_dictionary.csv` | Machine-readable field dictionary for the integrated panel (this document §4 in CSV form). | 11 |
| `outputs/tables/T1_period_summary.csv` | Period means and the comparison with 2019. | 4 |
| `outputs/tables/T2_source_market_shares.csv` | Source-market shares by period. | 5 |
| `outputs/tables/T3_correlations.csv` | Pearson and Spearman estimates by period. | 4 |
| `outputs/tables/T4_recovery_index.csv` | Same-month recovery index, 2019 = 100, by year and month. | 8 |
| `verification/key_results.csv` | Fifteen headline values with tolerances, used by the checker. | 15 |

The raw DSEC workbooks (186 monthly files plus 29 quarterly spending files) are **not** redistributed. §5 explains why and how to get them.

---

## 2. Source series and provenance

| Series | Publisher | Page | Coverage used | Retrieval date |
|---|---|---|---|---|
| Visitor arrivals | Statistics and Census Service of Macao SAR (DSEC) | <https://www.dsec.gov.mo/en-US/Statistic?id=402> | 2019-01 to 2026-09, monthly | 4 November 2026 |
| Hotel occupancy | Statistics and Census Service of Macao SAR (DSEC) | <https://www.dsec.gov.mo/en-US/Statistic?id=403> | 2019-01 to 2026-09, monthly | 4 November 2026 |

Both series are official monthly releases. The visitor series supplies total arrivals, the overnight / same-day split and the source-market table; the hotel series supplies the overall occupancy rate and the class breakdown. The two are published separately, keyed by calendar month, and joined one-to-one on `month`.

A third series — quarterly visitor spending — was retrieved (29 workbooks) and deliberately kept out of the analysis: the three research questions are monthly, and spending is a different reporting frequency.

---

## 3. Coverage and period definitions

The integrated panel has **93 consecutive months**, 2019-01 to 2026-09, with no gaps and no duplicate month keys.

| Period | Months | Definition | Why it is a separate period |
|---|---:|---|---|
| Baseline 2019 | 12 | Calendar 2019 | The last full pre-disruption year; the reference for every "vs 2019" number. |
| Disruption 2020-22 | 36 | 2020-01 to 2022-12 | Border and travel restrictions; arrivals collapse and stay low. |
| Recovery 2023-26 | 45 | 2023-01 to 2026-09 | Reopening onward; 2026 is year-to-date through September. |

Three consequences are stated wherever the periods are used:

1. **The periods are not equal length** (12 / 36 / 45 months), so every period mean carries its own `n`.
2. **2026 is year-to-date**, not a full year. A 2026 mean is not comparable to a 2019 mean without saying so.
3. **2019 is both a period and a baseline.** The recovery index uses the same calendar month of 2019 as its denominator, which removes seasonality from the comparison.

---

## 4. Field dictionary (integrated panel)

The full schema of the integrated monthly panel, as used by the analysis and the figures.

| Field | Type | Unit | Description | Source / derivation |
|---|---|---|---|---|
| `month` | string | `YYYY-MM` | Calendar month key; one row per month. | DSEC tables; canonical key |
| `year`, `month_num` | integer | year; 1–12 | Convenience fields for grouping and plotting. | Derived from `month` |
| `period` | category | — | Baseline 2019, Disruption 2020-22 or Recovery 2023-26. | Derived from `month` |
| `visitors_total` | integer | arrivals | Published total visitor arrivals for the month. | DSEC visitor arrivals |
| `visitors_overnight` | integer | arrivals | Overnight visitors in the month. | DSEC visitor arrivals |
| `visitors_same_day` | integer | arrivals | Same-day visitors in the month. | DSEC visitor arrivals |
| `overnight_share` | float | % | `visitors_overnight / visitors_total × 100`. | Derived |
| `mainland`, `hong_kong`, `taiwan`, `other_markets` | integer | arrivals | Source-market counts; the Individual Visit Scheme is **inside** Mainland, not a separate market. | DSEC visitor arrivals |
| `occupancy_rate` | float | % | Published total hotel occupancy rate for the month. | DSEC hotel occupancy |
| `recovery_index` | float | index (2019 = 100) | Month value / same calendar month in 2019 × 100. | Derived |
| `source_flag`, `definition_note` | string | — | Source page, retrieval date and any definition note for the month. | Audit log |

`data/data_dictionary.csv` carries the same fields with a `used_in` column naming the figures and tables that consume each one.

---

## 5. Obtaining the raw workbooks (full reproduction)

The two series are public and free. Download them from the DSEC pages in §2 and lay them out as follows, relative to the project root:

```text
data/
└── raw/
    ├── hotel/      C_EOH_FR_YYYY_MXX.xlsx      93 files, 2019-01 .. 2026-09
    ├── visitor/    C_MV_*.xlsx                 93 files, 2019-01 .. 2026-09
    └── spending/   C_IDV_FR_YYYY_QX.xlsx       29 files (quarterly; excluded from the RQs)
```

The hotel series uses `C_EOH_FR_<year>_M<month>.xlsx`, for example `C_EOH_FR_2025_M01.xlsx`. The visitor series uses the `C_MV_*` prefix with the month encoded in the file name; the parser in notebook cell 5 accepts `M6`, `M06`, `2021-09`, `202109` and Chinese year-month forms, so the exact separator does not matter.

After downloading, check the count before running anything:

```bash
ls data/raw/hotel/*.xlsx    | wc -l    # expect 93
ls data/raw/visitor/*.xlsx  | wc -l    # expect 93
```

Then run the five pipeline stages listed in `README.md` §6. If a month is missing, the pipeline must fail — do not interpolate, and do not proceed with 92 months.

**Why the raw files are not in the archive.** They are public but large, they are not the team's work product, and redistributing 215 workbooks inside a submission archive is both unnecessary and unhelpful to a marker. The archive ships the derived evidence and the instructions to rebuild it.

---

## 6. Derived quantities — formulas

| Quantity | Formula | Unit | Appears in |
|---|---|---|---|
| Period mean | (1/n) × Σ monthly values in the period | arrivals or % | T1, F2 |
| Relative to 2019 | (period mean / 2019 mean) × 100 | % | T1 |
| Recovery index | (current month / same calendar month of 2019) × 100 | index, 2019 = 100 | T4, F6 |
| Source-market share | (market arrivals / total arrivals in the period) × 100 | % | T2, F3 |
| Overnight share | (overnight visitors / total visitors in the month) × 100 | % | F4 |
| Pearson r | Linear correlation of monthly overnight visitors and occupancy | unitless | T3, F5 |
| Spearman rho | Rank correlation of the same two series | unitless | T3, F5 |

Two conventions matter for reading the numbers:

- **Shares use the published period total as the denominator**, not the sum of the named markets. That is why the "Other markets" row exists and why the four rows sum to 100%.
- **The recovery index is a ratio, not a level.** A value of 124 means the month was 24% above the same month of 2019; it says nothing about the absolute number of arrivals.

---

## 7. Definitional issues and the decisions taken

| Issue | Risk if ignored | Decision |
|---|---|---|
| The Individual Visit Scheme (IVS) is a **subgroup of Mainland** arrivals. | Adding it to the market totals double-counts and inflates the shares. | IVS is kept as a Mainland sub-category and never added to the market sum (Q8). |
| 2026 has only January–September. | A 2026 mean compared with a full 2019 year understates or overstates recovery. | 2026 is labelled year-to-date everywhere it appears; the recovery index uses same-month comparison instead of annual totals. |
| The hotel series is missing 2025-01 in the originally retrieved set. | One missing month breaks the 93-month panel and the one-to-one merge. | The January 2025 workbook was retrieved and added; notebook cell 7 prints the row so the fix is visible. |
| DSEC occasionally revises historical months. | A revised value silently changes T1–T4 and the figures. | The retrieval date is recorded; a revision requires re-running the pipeline and re-issuing the tables rather than patching a number. |
| Late-2026 cells in T4 are blank. | A blank cell read as 0 would look like a collapse. | Blanks mean "not yet published"; F6 leaves those cells unfilled and the caption says so. |
| Rounding. | 194.10M / 93 = 2.087M, printed as 2.09M; period means are rounded independently. | Rounding is stated; the checker uses tolerances instead of string equality. |

---

## 8. Integrity and reproducibility

- **Coverage:** `data/processed/panel_months.csv` lists the 93 month keys; the checker validates count, uniqueness and the first/last month.
- **Internal consistency:** T1–T4 are cross-checked against fifteen headline values in `verification/key_results.csv`.
- **Visual consistency:** F1–F6 are checked for presence and minimum width; their numbers are checked through the tables, not by pixel comparison.
- **Checksums:** `ARCHIVE_MANIFEST.md` lists every file with its size and SHA-256 at build time.

Run the whole check with:

```bash
python verification/verify_outputs.py --package .
```

---

## 9. Licence and attribution

Both series are published by the Statistics and Census Service of Macao SAR and are used here for academic coursework. The derived tables and figures in this archive are the team's own work. If you reuse the data, cite DSEC as the source and keep the retrieval date, because the series is revised over time.

Suggested citation:

> Statistics and Census Service (DSEC), Macao SAR. *Visitor Arrivals* (Statistic id 402) and *Hotel Occupancy* (Statistic id 403), monthly, January 2019 – September 2026. Retrieved 4 November 2026.
