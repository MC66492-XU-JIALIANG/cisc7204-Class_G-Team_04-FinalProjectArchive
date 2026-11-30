# Independent reproduction: monthly visitor arrivals and hotel occupancy

This supplementary analysis was prepared for the Team 04 portfolio using public official tourism data. It is newly written code and is separate from the original team's missing `src.pipeline`. It examines total visitor arrivals and overall hotel occupancy for January 2019 through September 2026. It does not reproduce the overnight-visitor correlation, source-market shares or the original notebook's entire pipeline.

## Research question
How did monthly visitor arrivals and the hotel occupancy rate change before, during and after the 2020–2022 disruption?

## Data and attribution
`monthly_snapshot.csv` contains 93 monthly observations retrieved on 1 December 2026 from the Macao Government Tourism Office's Macao Tourism Data+ platform, which presents DSEC statistics:

- [Total visitor arrivals, January 2019–September 2026](https://dataplus.macaotourism.gov.mo/Indicator/VisitorsSummary/SummaryBar?periodtype=M&start=241&end=333&lang=E)
- [Overall hotel occupancy, January 2019–September 2026](https://dataplus.macaotourism.gov.mo/Indicator/HotelOccupancyRate/HotelOccupancyBar?periodtype=M&start=241&end=333&hotelclass=80&lang=E)

The snapshot selects and combines the two monthly series from these sources. DSEC states that [reproduction of statistical data is allowed if the source is quoted](https://www.dsec.gov.mo/File/GuideToMacaoStatisticalPublication.aspx?lang=en-US). Historical data may be revised by the source.

## Method and results
The script groups months into 2019, 2020–2022 and January 2023–September 2026. It calculates the unweighted arithmetic mean of the monthly values, creates `period_summary.csv`, and draws two monthly line charts. The 2026 period is partial, not a full year. On this snapshot, mean monthly arrivals were approximately 3.28 million, 0.54 million and 3.01 million in the three periods, respectively; mean occupancy was 90.8%, 38.7% and 86.7%. These are descriptive statistics and do not establish causation. The original visitor category and hotel definitions are determined by the source.

## Run
Requires Python 3.10+ and Pillow. From the repository root:

```bash
python -m pip install -r requirements.txt
python independent_reproduction/reproduce.py
```

The default uses the included snapshot and runs without a network connection. To retrieve the latest available historical values from the source first, run:

```bash
python independent_reproduction/reproduce.py --refresh
```

Refreshing overwrites the supplementary snapshot and derived outputs; values can change if the source revises its data. Internet access is required and the website's page format could change. Both the refresh and the snapshot-only command have been tested on Windows with Python 3.12 and Pillow.

## Limitations
The snapshot does not establish which exact workbook versions or intermediate transformations the original team used. This is not a full reconstruction of the original notebook. It includes neither monthly overnight visitor counts nor the data required to independently recalculate the original correlations and source-market analysis.
