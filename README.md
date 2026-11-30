# CISC7204 Class G Team 04 Final Project

## Macao Visitor Arrivals and Hotel Performance, 2019-01 to 2026-09

This archive is the complete reproducible project package. It contains the executed Jupyter notebook, all raw and processed data, the Python pipeline, generated tables and figures, the interactive HTML report, the team's existing report files, documentation, tests, and package checks.

## Quick start

1. Extract the ZIP and open a terminal in this project folder.
2. Create an environment with Python 3.11 or later.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Run the fast package check:

   ```bash
   python verification/verify_package.py
   ```

5. Run the transformation tests:

   ```bash
   python -m pytest -q
   ```

6. For a complete reproduction, open `Team_04_Project_Final.ipynb` and run all cells from top to bottom. The notebook calls `src.pipeline.run_pipeline()` and regenerates the complete `outputs/` folder.

## Main deliverables

| Path | Purpose |
|---|---|
| `Team_04_Project_Final.ipynb` | Final executed analysis notebook and the F1-F6 Alberto Cairo five-question review |
| `data/raw/` | Complete source workbooks: 93 hotel months, 93 visitor months, and 29 quarterly spending files |
| `data/processed/monthly_integrated.csv` | Complete 93-month analytical panel |
| `src/` | Cleaning, integration, analysis, chart, and HTML-generation code |
| `outputs/report.html` | Complete interactive visualization webpage |
| `outputs/tables/` | T1-T4 generated evidence tables |
| `outputs/figures/` | F1-F6 high-resolution figures |
| `report/` | Team report files preserved from the supplied archive; they are outside this data/code correction |
| `CODE_MANUAL.md` | Code architecture and reproduction guide |
| `data/DATASET.md` | Dataset coverage, provenance, and field notes |
| `SUBMISSION_CHECK.md` | Final completeness and consistency checklist |

## Preserved presentation exports

The package also retains the previously delivered presentation exports:

- `Team_04_Complete_Project_Report_2019-2026.html`: the standalone team-facing visualization page.
- `figures/`: the previously reviewed F1-F6 presentation images and figure index.
- `verification/verify_outputs.py` and its frozen reference values: the earlier output-level verification record.

The reproducible pipeline's canonical generated files are under `outputs/`; the preserved exports above are included for comparison and submission continuity, not as substitutes for the runnable pipeline.

## Public repository URL

Public GitHub repository: https://github.com/MC66492-XU-JIALIANG/cisc7204-Class_G-Team_04-FinalProjectArchive

## Research questions

1. How did monthly visitor arrivals and hotel occupancy change from the 2019 baseline through disruption and recovery?
2. How did source-market and overnight/same-day composition change across the three analytical periods?
3. How strongly are monthly overnight visitor arrivals associated with hotel occupancy overall and within each period?

## Key findings

The period summary (`outputs/tables/T2_period_descriptive_statistics.csv`) reports mean monthly arrivals of approximately 3.28 million in 2019 (12 months), 0.54 million in 2020–2022 (36 months), and 3.01 million in January 2023–September 2026 (45 months). Mean hotel occupancy was 90.8%, 38.7%, and 86.6% in these periods, respectively. The correlation table (`outputs/tables/T4_correlation_by_period.csv`) reports an overall Pearson correlation of approximately 0.960 between overnight visitor arrivals and hotel occupancy across 93 months. This is an association, not evidence of causation. The periods differ in length, and the final period includes only January–September 2026.

## Data source and use

The monthly visitor and hotel data are published by the Macao Statistics and Census Service (DSEC): [visitor statistics](https://www.dsec.gov.mo/en-US/Statistic?id=402) and [hotel statistics](https://www.dsec.gov.mo/en-US/Statistic?id=403). See [data/DATASET.md](data/DATASET.md) for coverage, fields, retrieval date, and processing notes. DSEC states in its [statistical publication guide](https://www.dsec.gov.mo/File/GuideToMacaoStatisticalPublication.aspx?lang=en-US) that statistical data may be reproduced when the source is quoted. Readers should preserve source attribution and check any terms specific to the material they reuse.

## Data and scope

- Common analytical coverage: 2019-01 to 2026-09, 93 continuous months.
- January 2025 hotel data are included from the separately supplied official workbook.
- 2026 is year-to-date through September; unobserved later months are left blank rather than imputed.
- Quarterly spending files are retained in `data/raw/spending/` for completeness but are outside the three core research questions.
- Correlations are descriptive associations and are not interpreted as causal effects.

## Generated outputs

Running the notebook or `python -m src.pipeline` regenerates:

- `outputs/visitor_monthly_clean.csv`
- `outputs/source_markets_clean.csv`
- `outputs/individual_visit_subgroup.csv`
- `outputs/hotel_occupancy_clean.csv`
- `outputs/hotel_occupancy_by_class_clean.csv`
- `outputs/monthly_integrated.csv`
- `outputs/calendar_month_profiles.csv`
- `outputs/seasonality_recovery.csv`
- `outputs/tables/T1_coverage_and_quality.csv`
- `outputs/tables/T2_period_descriptive_statistics.csv`
- `outputs/tables/T3_source_market_composition.csv`
- `outputs/tables/T4_correlation_by_period.csv`
- `outputs/figures/F1_trends_and_occupancy.png` through `F6_recovery_index_2019.png`
- `outputs/report.html`

## Expected validation result

The fast verifier should report 93 unique integrated months, no missing core fields, zero visitor-type reconciliation differences, January 2025 hotel occupancy of 89.8%, six figures, and all required deliverables present.
