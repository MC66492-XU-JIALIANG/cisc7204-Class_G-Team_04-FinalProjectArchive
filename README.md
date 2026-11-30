**Supplementary, reproducible analysis:** [Monthly visitor arrivals and overall hotel occupancy](independent_reproduction/README.md) includes a public-data snapshot, runnable code, two charts and installation instructions. It is a newly written independent analysis and does not replace the missing original pipeline.

> **Reproducibility status (30 November 2026):** This is a frozen archive. The raw DSEC workbooks, the `src/pipeline.py` module and the five `src/` scripts described below are not included. The notebook cannot be rerun end-to-end from this repository. The verification script checks shipped files and stored values; it does not independently recompute results or validate them against source data. The team needs to supply the missing code and source data before full reproduction is possible. See [data/DATASET.md](data/DATASET.md) for source details.

# CISC7204 Class G · Team 04 — Final Project Archive

**Project:** Analyzing Visitor Arrivals and Hotel Performance in Macao: Interactive Visualization of Public Data  
**Course:** CISC7204 Data Science and Data Visualization · Academic Year 2026-27, Semester 1  
**Class and team:** Class G · Team 04  
**Archive file:** `cisc7204-Class_G-Team_04-FinalProjectArchive.zip`  
**GitHub repository:** <https://github.com/MC66492-XU-JIALIANG/cisc7204-Class_G-Team_04-FinalProjectArchive>

**Team:** Ke Guanyu (MC664433) · Chen Weilin (MC664421) · Lin Yuqin (MC664982) · Ren Xuzhi (MC663557) · Gu Yujie (MC664973) · Xu Jialiang (MC664925)

---

## 0. What this archive is

This folder is the complete submission package for the CISC7204 team project, Class G, Team 04. It contains the analysis notebook, the frozen dataset and result tables, the six figures, the final report, the code manual and the verification harness. Every number quoted in the report can be traced to one of the four result tables or one of the six figures, and the whole evidence base can be checked in about five minutes without re-running the analysis (§2).

The scientific claim is deliberately narrow:

> Macao's visitor volume recovered to near its 2019 level, but the recovery was carried by a different mix — more day trips, a returning Hong Kong market and a still-dominant Mainland market — while overnight visitors and hotel occupancy remained strongly associated without establishing cause.

---

## 1. What is inside

```
cisc7204-Class_G-Team_04-FinalProject/
├── README.md                     <- start here
├── CODE_MANUAL.md                <- code manual (deliverable 4)
├── SUBMISSION_CHECK.md           <- the Moodle brief, item by item
├── ARCHIVE_MANIFEST.md           <- file list, sizes and checksums
├── checksums.sha256              <- full SHA-256 digests
├── requirements.txt
├── Team_04_Project_Final.ipynb   <- the analysis notebook (deliverable 3)
├── data/
│   ├── DATASET.md                <- dataset description and provenance (deliverable 2)
│   ├── data_dictionary.csv
│   └── processed/
│       └── panel_months.csv      <- 93-month coverage manifest
├── outputs/
│   └── tables/
│       ├── T1_period_summary.csv
│       ├── T2_source_market_shares.csv
│       ├── T3_correlations.csv
│       └── T4_recovery_index.csv
├── figures/
│   ├── FIGURES.md                <- figure index: RQ, chart type, takeaway
│   └── F1.png ... F6.png         <- visual material (deliverable 5)
├── verification/
│   ├── verify_outputs.py         <- 12-check harness (deliverable 1: testing)
│   └── key_results.csv           <- 15 headline values and tolerances
└── report/
    ├── cisc7204-Class_G-Team_04-FinalReport.pdf    <- 39 A4 pages
    └── cisc7204-Class_G-Team_04-FinalReport.docx   <- editable source
```

| Moodle deliverable | Where it lives |
|---|---|
| 1. Documentation with installation and testing guide | `README.md` (this file), §2–§3 |
| 2. Dataset with a brief description | `data/DATASET.md`, `data/processed/`, `outputs/tables/` |
| 3. Jupyter notebook | `Team_04_Project_Final.ipynb` |
| 4. Code manual | `CODE_MANUAL.md` |
| 5. Visual material | `figures/F1.png`–`F6.png`, `report/*.pdf` |
| 6. One folder holding all of the above | this folder |
| 7. Public GitHub URL | §9 (`TODO` until the repository is published) |

---

## 2. Quick start — verify the evidence in five minutes

Requirements: Python 3.9+ and Pillow. From the root of this folder:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python verification/verify_outputs.py --package .
```

Expected output:

```text
[01/12] panel coverage               PASS  93 rows, 93 unique months, 2019-01..2026-09
[02/12] T1 period summary            PASS  4 rows, 6 columns
[03/12] T2 source-market shares      PASS  5 rows, 4 columns
[04/12] T3 correlations              PASS  4 rows, 4 columns
[05/12] T4 recovery index            PASS  8 rows, 13 columns
[06/12] figure F1                    PASS  2560x1687px
[07/12] figure F2                    PASS  2400x1500px
[08/12] figure F3                    PASS  2560x1169px
[09/12] figure F4                    PASS  2560x1687px
[10/12] figure F5                    PASS  2560x1763px
[11/12] figure F6                    PASS  2560x1062px
[12/12] key values                   PASS  15 key values within tolerance

RESULT: 12/12 checks passed
```

The script exits non-zero if any check fails, so it can be used as a pre-submission gate. If a check fails, fix the output or explain the difference — do not edit `verification/key_results.csv` to make it pass.

What the checks mean:

| Check | What it verifies | Why it matters |
|---|---|---|
| Panel coverage | The manifest has 93 unique months, 2019-01 to 2026-09. | A missing or duplicated month would invalidate every period mean and every correlation. |
| T1–T4 | Each table has the expected number of rows and columns. | The four reviewed tables are the reference for every headline number. |
| F1–F6 | Six figures exist and are at least 2400 px wide. | The figures must stay legible at print size. |
| Key values | Fifteen headline values are within their stated tolerance. | The report's numbers must match the reviewed tables and figures. |

---

## 3. The notebook

Open `Team_04_Project_Final.ipynb` in JupyterLab, Jupyter Notebook or VS Code.

- **Sections 1–8** audit the two DSEC series, clean and integrate them into a 93-month panel, and compute T1–T4.
- **Section 9** holds F1–F4. Each figure is followed by a markdown block that answers Alberto Cairo's five questions — 01 design guideline, 02 truthful, 03 functional, 04 beautiful, 05 insightful. Section 9.1 explains the framework and the acceptance rule.
- **Section 10** holds F5–F6, the support tables, and a summary table comparing the six figures against the five tests.
- **Sections 11–15** cover the interactive HTML report, the scope decisions, the 2019 recovery index, the association sensitivity check and the conclusions with limitations.

The notebook ships with its **executed outputs** (frozen run): the six figures, the result tables and the printed checks are embedded, so the argument can be read without executing anything. Re-running it from scratch requires the two DSEC raw series and the `src/pipeline.py` module, neither of which is redistributed here — see §6 and `data/DATASET.md`.

---

## 4. The dataset

`data/DATASET.md` describes the series, the coverage, the fields, the units, the derivation rules and the download steps. In short:

| Item | Coverage | Unit |
|---|---|---|
| Visitor arrivals (total, overnight, same-day, by source market) | 2019-01 to 2026-09, monthly | arrivals |
| Hotel occupancy rate (overall and by hotel class) | 2019-01 to 2026-09, monthly | % |
| Integrated panel | 93 months, one row per month | mixed |

Two DSEC series, two public pages, retrieved 4 November 2026:

- Visitor arrivals — <https://www.dsec.gov.mo/en-US/Statistic?id=402>
- Hotel occupancy — <https://www.dsec.gov.mo/en-US/Statistic?id=403>

The raw workbooks are **not** redistributed in this archive: they are public, large (186 monthly files plus 29 quarterly spending files) and outside the scope of the three research questions. `data/DATASET.md` §5 gives the exact folder layout and file names needed for a full reproduction.

---

## 5. The code manual

`CODE_MANUAL.md` covers the environment, the folder map, a cell-by-cell map of the notebook, the `run_pipeline()` contract, the figure build rules, the T1–T4 schemas, how the verification harness works and how to extend it, the ten data-quality rules and the troubleshooting table.

---

## 6. Reproducing the full analysis from raw data

The full package adds `data/raw/` and the five pipeline stages. Place the downloaded workbooks as described in `data/DATASET.md` §5, then run:

```bash
python src/01_audit.py     --raw data/raw
python src/02_integrate.py --raw data/raw --out data/processed
python src/03_analysis.py  --panel data/processed/macao_monthly_panel_2019_2026.csv --out outputs/tables
python src/04_figures.py   --panel data/processed/macao_monthly_panel_2019_2026.csv --out figures
python src/05_build_report.py --tables outputs/tables --figures figures --out outputs/report
python verification/verify_outputs.py --package .
```

The pipeline is CPU-only and takes about two minutes on a laptop. It fails loudly if the panel does not have 93 unique months or if the one-to-one merge is broken. If DSEC revises a historical month, the affected values will change and the verification will fail; re-run the pipeline and update the report rather than patching the number.

> **What is not in this archive.** `data/raw/` and `src/` are not included, because the raw workbooks are public but bulky and the notebook's `src/pipeline.py` module was not part of the frozen kit. The executed notebook, the four result tables, the six figures and the report are the archival record; the verification harness proves that they are intact and mutually consistent.

---

## 7. Results at a glance

**T1 — Period summary**

| Period | n | Mean monthly arrivals | Mean occupancy | Arrivals vs 2019 | Occupancy vs 2019 |
|---|---:|---:|---:|---:|---:|
| Baseline 2019 | 12 | 3.28 million | 90.8% | 100.0% | 100.0% |
| Disruption 2020-22 | 36 | 0.54 million | 38.7% | 16.5% | 42.6% |
| Recovery 2023-26 | 45 | 3.01 million | 86.6% | 91.8% | 95.4% |
| All months | 93 | 2.09 million | 68.6% | 63.7% | 75.6% |

**T2 — Source-market composition**

| Market | Recovery 2023-26 | Disruption 2020-22 | Note |
|---|---:|---:|---|
| Mainland China | 71.2% | about 87.6% | Includes the Individual Visit Scheme; not a separate market. |
| Hong Kong | 20.0% | not reported separately | Second-largest recovery market. |
| Taiwan | 2.4% | not reported separately | Third-largest recovery market. |
| Other markets | 6.4% | not reported separately | Derived as 100% minus the three named markets. |
| Total | 100.0% | 100.0% | Total arrivals in the period is the denominator. |

**T3 — Association by period**

| Period | n | Pearson r | Spearman rho |
|---|---:|---:|---:|
| All 93 months | 93 | 0.960 | 0.942 |
| Baseline 2019 | 12 | 0.664 | 0.655 |
| Disruption 2020-22 | 36 | 0.806 | 0.857 |
| Recovery 2023-26 | 45 | 0.849 | 0.778 |

These are descriptive statistics for the observed months. They do not identify a causal effect.

**T4 — Recovery index.** `current month / same calendar month in 2019 × 100`; 2019 = 100 by definition. The full matrix is in `outputs/tables/T4_recovery_index.csv`. Blank cells in late 2026 are unobserved months, not zeros.

---

## 8. Quality rules

| Rule | Check | Failure action |
|---|---|---|
| Q1 | The panel has exactly 93 rows. | Stop; print the row count and the missing months. |
| Q2 | `month` is unique and formatted YYYY-MM. | Stop; print duplicates or malformed keys. |
| Q3 | The months are contiguous from 2019-01 to 2026-09. | Stop; print the gap. |
| Q4 | Overnight + same-day equals total within rounding. | Stop; print the month and the difference. |
| Q5 | Source-market shares sum to 100% within 0.1 pp. | Flag; check category definitions and rounding. |
| Q6 | Occupancy is between 0 and 100%. | Stop; check the source column and the denominator. |
| Q7 | 2026 contains January-September only and is labelled year-to-date. | Flag; fix the label before plotting. |
| Q8 | The IVS is inside Mainland and is not added as a separate market. | Stop; correct the aggregation. |
| Q9 | Every figure has a title, unit, period, source line and n where relevant. | Return the figure to its owner. |
| Q10 | Every headline number appears in T1–T4 or a named figure. | Block the report build; trace the number. |

---

## 9. GitHub repository

> **TODO before submission.** Publish this folder as a public repository and replace the placeholder below with the real URL. The archive is otherwise ready; this is the only open item.

```
GitHub URL: TODO
```

Suggested steps (do this once, from the folder that contains this README):

```bash
git init
printf '%s\n' '.venv/' '__pycache__/' '*.pyc' '.ipynb_checkpoints/' 'data/raw/' > .gitignore
git add .
git commit -m "CISC7204 Class G Team 04: final project package"
gh repo create cisc7204-Class_G-Team_04 --public --source . --push
```

If `gh` is unavailable, create the repository in the browser, then:

```bash
git remote add origin https://github.com/<your-account>/cisc7204-Class_G-Team_04.git
git branch -M main
git push -u origin main
```

Then update three places with the final URL: this section, `ARCHIVE_MANIFEST.md` and the Moodle submission comment.

---

## 10. Submission checklist (Moodle)

- Upload to the **Class G home Moodle site**, under the group, selecting **Class G**. Do **not** upload to the main CISC7204 site.
- Each team member submits **individually**, under their own name.
- File name must be exactly `cisc7204-Class_G-Team_04-FinalProjectArchive.zip`.
- The zip contains one top-level folder, `cisc7204-Class_G-Team_04-FinalProject/`, holding everything listed in §1.
- The verification harness passes 12/12 on the extracted folder.
- The report PDF is 39 A4 pages (limit 50), A4, with embedded fonts.
- Deadline: **5 December 2026, 23:00**.

---

## 11. Scope and limits

The project describes the observed months; it does not estimate a causal effect, forecast future arrivals, or claim that overnight visitors "drive" occupancy. The design decisions follow the three research questions fixed after the data audit. Aggregate monthly data, partial 2026 (January-September only), unequal period lengths, definitional changes, the correlation method and omitted variables (room supply, prices, events, policy) are discussed in `report/cisc7204-Class_G-Team_04-FinalReport.pdf` §5.3.
