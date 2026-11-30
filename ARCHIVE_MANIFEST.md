# Archive Manifest

This archive contains one top-level folder named `cisc7204-Class_G-Team_04-FinalProjectArchive`.

## Core files

| Path | Description |
|---|---|
| `README.md` | Installation, testing, scope, and output guide |
| `CODE_MANUAL.md` | Actual pipeline architecture and reproduction procedure |
| `SUBMISSION_CHECK.md` | Requirement-to-file checklist |
| `FIX_LOG.md` | Problems identified in the previous archive and their repairs |
| `Team_04_Project_Final.ipynb` | Final executed notebook with Cairo F1-F6 review |
| `requirements.txt` | Complete Python dependencies |
| `checksums.sha256` | SHA-256 hashes for every packaged file except itself |

## Data

- `data/raw/hotel/`: 93 monthly workbooks.
- `data/raw/visitor/`: 93 monthly workbooks.
- `data/raw/spending/`: 29 quarterly workbooks.
- `data/processed/monthly_integrated.csv`: 93-row complete analytical panel.
- `data/data_dictionary.csv`: exact integrated-panel schema.
- `data/DATASET.md`: provenance, units, integration, and limitations.

## Code and verification

- `src/`: seven source modules used by the notebook.
- `tests/test_transformations.py`: six transformation tests.
- `verification/verify_package.py`: fast completeness and consistency checker.
- `verification/execute_notebook.py`: sequential execution checker for all notebook code cells.

## Results

- `outputs/`: cleaned CSV files and the complete monthly panel.
- `outputs/tables/`: T1-T4 in the exact filenames used by the notebook.
- `outputs/figures/`: F1-F6 high-resolution PNG files.
- `outputs/report.html`: self-contained interactive visualization report.
- `report/`: supplied team report PDF and DOCX, preserved unchanged because report editing is outside this correction.

## Preserved presentation exports

- `Team_04_Complete_Project_Report_2019-2026.html`: previously delivered standalone visualization page.
- `figures/`: previously reviewed presentation figures and their index.
- The canonical reproducible pipeline outputs remain under `outputs/`.
