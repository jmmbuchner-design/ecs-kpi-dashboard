# E-Commerce KPI Dashboard

A Streamlit dashboard for Task 1 of E-Commerce Systems, Worksheet Session 9, at TH Rosenheim (winter semester 2026/2027). It shows yesterday’s revenue, order count, and average order value for a fictional online sports and fitness store. Both charts cover the previous 30 completed calendar days.

## Run locally

Run these commands from the project root in PowerShell. Use Python 3.13.7 to create `.venv` if it is missing. On Windows, `tzdata` supplies the IANA time zone data used by `zoneinfo`.

```powershell
if (-not (Test-Path .\.venv\Scripts\python.exe)) { py -3.13 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The terminal shows the dashboard URL. Press Ctrl+C in that terminal to stop Streamlit.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The suite covers calculations with small CSV fixtures, reference results from the supplied CSV, and Streamlit AppTest checks.

## Architecture

- `app.py` displays the Region selectbox, KPI cards, chart periods, and data errors. Both charts use Streamlit’s Vega-Lite integration for EUR tooltips with two decimal places. The line chart uses a UTC display scale to keep calendar labels stable across browser time zones.
- `analytics.py` loads and validates the CSV, maps relative days to dates, filters orders, and calculates metrics and chart series. Order values are summed in whole cents.
- `.streamlit/config.toml` defines the light theme. `requirements.txt` pins the direct runtime dependencies.
- `generate_data.py` is the seeded generator from Phase 2. The dashboard reads the supplied CSV directly.

## Data and reporting periods

`data/sales.csv` contains 900 synthetic orders across 90 completed calendar days. Each row has an `order_id`, a `days_ago` value from 1 to 90, a product `category`, a `region`, and the order’s `revenue` in EUR.

The loader checks the exact five-column header and the field count of each record. Standard CSV quoting is supported. A record with extra or missing fields produces an error with its line number.

Revenue must be positive, have exactly two decimal places, and be at most EUR 350.00 per order. This ceiling is the highest order value in the synthetic store's price ranges. The loader checks the total in Python integer cents before handing the amounts to Pandas so every grouped sum fits in a signed 64-bit integer. Git is configured to preserve LF endings for `data/sales.csv` across checkouts.

- **Yesterday** is the preceding calendar day in Europe/Berlin and supplies the three KPIs.
- **Last 30 completed days** starts 30 calendar days before today and ends yesterday, inclusive. Both charts use this window. The line chart fills days without orders with zero. The bar chart includes all four categories and shows zero for any category without orders.
- **Region** defaults to All regions. Selecting a region filters the orders once, before calculating all three KPIs and both charts.

The demo dates move with the current date in Europe/Berlin. The dashboard labels the data as synthetic and shows the actual date or date range above each result.

The supplied CSV and its generator use UTF-8 without a byte order mark (BOM). The loader reports a header error for CSVs with a BOM. The app reads the bundled dataset and offers no external CSV upload.

Task 1 is implemented and verified locally. Final browser acceptance, publication, and submission are pending.

See [DATA_GENERATION_PROMPT.md](DATA_GENERATION_PROMPT.md) for the prompt, [PROJECT_STATUS.md](PROJECT_STATUS.md) for verification and next steps, and [AI_USAGE.md](AI_USAGE.md) for the AI interaction log.
