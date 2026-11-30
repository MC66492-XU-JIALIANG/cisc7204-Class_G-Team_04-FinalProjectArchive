# Figure index — F1 to F6

Six static figures carry the visual argument. They are built from the four reviewed result tables and the integrated 93-month panel, at print resolution (≥ 2400 px wide), and each one is explained in the notebook under Alberto Cairo's five questions (see `Team_04_Project_Final.ipynb` §9.1–§10.3).

| File | Research question | Chart type | What the figure shows | Notebook | Report |
|---|---|---|---|---|---|
| `F1.png` | RQ1 | Two aligned line panels | Monthly arrivals (with a 3-month moving average) and hotel occupancy over 93 months: collapse, plateau, rebuild, volatile high level. | §9.2 | §7.3 |
| `F2.png` | RQ1 | Two bar panels | Period means with `n`: arrivals 3.28M / 0.54M / 3.01M; occupancy 90.8% / 38.7% / 86.6%; 2026 marked year-to-date. | §9.3 | §7.4 |
| `F3.png` | RQ2 | 100% stacked bar + ranking bar | Source-market composition by period; recovery-period ranking led by Mainland 71.2%, Hong Kong 20.0%, Taiwan 2.4%. | §9.4 | §7.5 |
| `F4.png` | RQ2 | Stacked area + share line | Same-day and overnight volumes, and the overnight share falling from about 59%–60% to about 40%. | §9.5 | §7.6 |
| `F5.png` | RQ3 | Scatter plot | Overnight visitors vs occupancy, coloured by period: overall Pearson r = 0.960, Spearman rho = 0.942, n = 93; association, not causation. | §10.1 | §7.7 |
| `F6.png` | RQ1 / RQ3 | Heatmap | Same-month recovery index, 2019 = 100: 2023 below 100 throughout, 2025–2026 at or above 100, August 2026 the maximum at 124. | §10.2 | §7.8 |

## Design rules shared by all six

- No dual axis: two units always get two panels.
- Zero baseline for bars, areas and the arrivals axis.
- No 3D, no pie charts, no gradient fills.
- Title, unit, period and DSEC source line on every figure; `n` where a mean or a correlation is shown.
- Unobserved months are blank, never zero.
- One restrained palette; colour identifies a series or a period, never decoration.

## How the figures are checked

`verification/verify_outputs.py` checks that all six files exist and are at least 2400 px wide. Their numbers are checked through `outputs/tables/T1…T4` and the fifteen headline values in `verification/key_results.csv` — a pixel comparison would break on any matplotlib minor-version change without catching a wrong number.
