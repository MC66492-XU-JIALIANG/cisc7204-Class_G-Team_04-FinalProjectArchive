# Submission check — CISC7204 Class G, Team 04

**Moodle item:** CISC7204 G 类 · 项目分配提交链接（项目数据和 Jupyter 笔记本）  
**Archive required:** `cisc7204-Class_G-Team_04-FinalProjectArchive.zip`  
**Deadline:** 5 December 2026, 23:00  
**Upload target:** the **Class G home Moodle site** — not the main CISC7204 site  
**Who submits:** every team member individually, selecting Class G under their own name

---

## 1. The brief, item by item

| # | What the brief asks for | Where it is in this archive | Status |
|---|---|---|---|
| 1 | Documentation with installation and testing instructions | `README.md` §1–§3; `CODE_MANUAL.md` §1, §7 | Ready |
| 2 | Complete dataset with a brief description | `data/DATASET.md`, `data/data_dictionary.csv`, `data/processed/`, `outputs/tables/` | Ready (see §3) |
| 3 | Jupyter notebook (IPYNB) | `Team_04_Project_Final.ipynb` (56 cells, executed) | Ready |
| 4 | Code manual that explains the work | `CODE_MANUAL.md` (10 sections: contract, cell map, figures, tables, harness, gaps) | Ready |
| 5 | Visual material that explains the findings | `figures/F1.png`–`F6.png`; `report/cisc7204-Class_G-Team_04-FinalReport.pdf` | Ready |
| 6 | Everything unzipped inside one folder | the archive's single top-level folder `cisc7204-Class_G-Team_04-FinalProject/` | Ready |
| 7 | Public GitHub URL covering the project | `README.md` §9; `ARCHIVE_MANIFEST.md` | **TODO — paste URL** |

## 2. The visual-critique requirement

The brief also requires that each visual used to tell a finding be explained in **markdown cells** in the notebook, covering:

| Brief item | Notebook location | Status |
|---|---|---|
| 01 How the visual follows Alberto Cairo's effective visual design principles | §9.1 framework + `01` block under each of F1–F6 | Done |
| 02 Is it true? How do you tell visually? | `02` block under each of F1–F6 | Done |
| 03 Does it work? How do you tell visually? | `03` block under each of F1–F6 | Done |
| 04 Is it beautiful? How do you tell visually? | `04` block under each of F1–F6 | Done |
| 05 Does it have insight? How do you tell visually? | `05` block under each of F1–F6 | Done |

Coverage: all six figures (F1–F6) are covered, plus a summary table in §10.3 that compares the six against the five tests. The blocks are written in Chinese, matching the notebook's language; the five headings are numbered 01–05 exactly as the brief numbers them, and each names the English term (truthful / functional / beautiful / insightful) so the mapping is unambiguous.

Cell map: §9.1 at cell 22; F1 cell 24; F2 cell 26; F3 cell 28; F4 cell 30; F5 cell 33; F6 cell 35; summary cell 36.

## 3. Dataset status

The archive ships the **frozen evidence base**, not the raw DSEC workbooks:

- 93-month coverage manifest, four reviewed result tables, fifteen headline values, six figures, the 39-page report.
- Raw sources: 186 monthly DSEC workbooks plus 29 quarterly spending workbooks, public but not redistributed.
- `data/DATASET.md` §5 gives the folder layout, the file naming convention and the pre-run counts so the panel can be rebuilt exactly.

If the marker expects the raw workbooks inside the zip, add `data/raw/hotel/` and `data/raw/visitor/` before zipping — the notebook, the code manual and the dataset note already describe that layout.

## 4. Verification record

Run from the extracted package root:

```text
python verification/verify_outputs.py --package .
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

## 5. Report status

| Check | Requirement | Status |
|---|---|---|
| File name | `cisc7204-Class_G-Team_04-FinalReport.pdf` | Ready |
| Format | A4 PDF, fonts embedded, figures legible at 100% | Ready |
| Length | Not more than 50 A4 pages including cover | 39 pages |
| Sections | Ten required report sections plus cover, contents, summary | Ready |
| Evidence | Figures, tables and README in the supporting folder | Ready (this archive) |

## 6. Before you upload

1. Replace the GitHub placeholder in `README.md` §9 and `ARCHIVE_MANIFEST.md` with the public repository URL.
2. Re-zip from the folder's parent so the archive contains exactly one top-level folder:

   ```powershell
   Compress-Archive -Path cisc7204-Class_G-Team_04-FinalProject -DestinationPath cisc7204-Class_G-Team_04-FinalProjectArchive.zip -Force
   ```

3. Extract the zip to a temporary folder and run the verification harness once more (§4).
4. Upload to the Class G home Moodle site, choose the group **and your own name as the submitter**, and submit individually.
5. Deadline: 5 December 2026, 23:00.
