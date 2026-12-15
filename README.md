# Ola ride analytics

Ride-booking analysis from raw files to dashboard: when demand peaks, which vehicles earn, why rides fail. Built with SQL, Excel and a Power BI data model.

> **The data is synthetic.** Ola does not publish booking data, so [`src/generate_data.py`](src/generate_data.py) creates 50,000 bookings for Indore in 2025, with the usual export mess added on purpose. The findings show the method. They say nothing about Ola's real business.

![Demand by hour](reports/figures/demand_by_hour.png)

## Findings

| Question | Answer |
|---|---|
| When is demand highest? | 5 to 8 pm, with 24% of all bookings in three hours |
| When does a ride earn most? | Around 3 am: ₹174 on average, against ₹150 overall, because of long airport trips |
| Which vehicles carry revenue? | Prime SUV brings 16.5% of revenue from 9.1% of bookings. Bike is the reverse: 12.2% from 21.9% |
| Where are rides lost? | Weekday rush hours complete 60.7% of bookings, against 71.6% at other times |
| What does that cost? | About ₹24.8 lakh in unfulfilled bookings, ₹9.5 lakh of it at rush hour (estimate, see [query 7](sql/analysis/07_lost_revenue.sql)) |
| Do low-rated drivers cancel more? | No. All four rating groups cancel 11 to 12% of rides |

![Vehicle mix](reports/figures/vehicle_mix.png)

![Heatmap](reports/figures/demand_heatmap.png)

## The part that matters: proving the numbers

The raw payments file has 250 double-posted rows and 40 test transactions. Join it straight to bookings and revenue comes out ₹37,499 too high, with no error message. So the build compares row counts and totals before and after every join ([`04_checks.sql`](sql/04_checks.sql)) and stops if anything moved.

| Check | Expected | Actual |
|---|---|---|
| One row per distinct booking | 50,000 | 50,000 |
| Joins did not add or drop rows | 50,000 | 50,000 |
| Revenue equals the payments table | 51,31,531 | 51,31,531 |
| Accepted + rejected payments | 34,295 | 34,295 |

## What is where

| Folder | What it holds |
|---|---|
| [`sql/`](sql) | Schema with constraints, cleaning, the reporting view, the checks |
| [`sql/analysis/`](sql/analysis) | One file per question: window functions, CTEs, NTILE, LAG |
| [`excel/ola_dashboard.xlsx`](excel/ola_dashboard.xlsx) | Dashboard with vehicle and month filters, all live formulas |
| [`powerbi/`](powerbi) | Star schema, DAX measures, theme and build steps |
| [`reports/tables/`](reports/tables) | The result of every query as CSV |

## Run it

```bash
pip install -r requirements.txt
python src/run.py              # build the SQLite database, run the checks, run the analysis
python src/build_excel.py      # rebuild the Excel dashboard
python src/export_powerbi.py   # rebuild the Power BI tables
python src/figures.py          # redraw the charts
pytest                         # 5 tests
```

The SQL is written for SQLite, so there is nothing to install beyond Python. Code is MIT licensed.
