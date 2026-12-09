# Project status

## Objective

Build a Streamlit KPI dashboard that lets the manager of a fictional online sports and fitness store see yesterday’s business at a glance. This is Task 1 of Worksheet Session 9 in E-Commerce Systems at TH Rosenheim, winter semester 2026/2027.

## Worksheet requirements

### Task 1 · KPI dashboard · 30 points

- Show yesterday’s total revenue, number of orders, and average order value.
- Show daily revenue over the last 30 days in a line chart and revenue by product category in a bar chart.
- Provide one region or category selectbox that updates everything.
- Use at least 500 AI-generated dummy data entries.
- Submit the AI prompt used to generate the dummy data, the Streamlit application URL, and the GitHub repository URL.

### Task 2 · AI assistant · 60 points

- Clone the KPI dashboard and integrate an AI chat interface.
- The assistant must be able to present revenue for different intervals, such as the last 30 days or the previous week, and break it down by product category or region.
- Submit the Streamlit application URL and the GitHub repository URL.
- Implement this task later in the separate `ecs-ai-dashboard` repository.

### Task 3 · API key security · 10 points

- Store the API key used in Task 2 securely and describe the implemented security measures in the worksheet submission.

## Technical decisions

- Python 3.13, using the local 3.13.7 installation. Streamlit for the English dashboard and Pandas for calculations.
- Use the Phase 2 CSV with 900 synthetic orders for a fictional sports and fitness store. Each row represents one order. Revenue is in EUR, and calendar days use Europe/Berlin.
- Use a region selectbox, prefer native Streamlit components, and keep calculations separate from rendering. Use a CSV without a database or separate backend.
- Use GitHub for version control and Streamlit Community Cloud for the eventual Task 1 deployment.

## Reporting periods

| Setting | Definition |
| --- | --- |
| Timezone | Europe/Berlin |
| Yesterday | Previous calendar day |
| Last 30 Days | Previous 30 completed calendar days |
| Category revenue chart | Previous 30 completed calendar days |
| Last 7 Days | Previous 7 completed calendar days |
| Previous Week | Previous full Monday-to-Sunday week |
| Currency | EUR |

The application maps `days_ago` to calendar dates relative to the current date in Europe/Berlin. The interface labels the dates as moving synthetic demo dates and displays the actual reporting periods. Last 7 Days and Previous Week are definitions for a later phase.

## Development phases

| Phase | Deliverable | Status |
| --- | --- | --- |
| 1 · Initialization | Project documentation, Git ignore rules, and a local virtual environment | Complete |
| 2 · Synthetic data | `DATA_GENERATION_PROMPT.md`, `generate_data.py`, and `data/sales.csv` | Complete |
| 3 · Dashboard and tests | `app.py`, `analytics.py`, `requirements.txt`, `.streamlit/config.toml`, and `tests/test_analytics.py` | Complete |
| 4 · Verification and corrections | Independent review, targeted fixes, and independent recheck | Technical review complete. Final browser acceptance pending |
| 5.2 · Session close | Final local checks and explicit commit file list | Complete. Staging awaits authorization |
| 5 · Publication and submission | Authorized commit, publication, and submission materials | Pending |

## Task 1 acceptance criteria

- The dataset contains 900 synthetic order rows, meeting the worksheet minimum of 500, and the AI prompt is saved for submission.
- The three KPIs match yesterday’s orders in Europe/Berlin for the selected region. Average order value equals total revenue divided by the number of orders when orders exist.
- Both charts cover the previous 30 completed calendar days. The line chart shows daily revenue and the bar chart shows revenue by product category. Changing the region updates all three KPIs and both charts.
- Automated tests verify the relevant calculations. The final submission includes the actual data-generation prompt and verified Streamlit and GitHub URLs.

## Implementation status and open work

The Task 1 dashboard displays yesterday’s revenue, order count, and average order value alongside a daily revenue line chart and a horizontal revenue-by-category chart. One Region selectbox updates all five elements. Days and categories without orders show zero revenue. The app shows messages for missing or invalid sales data and for selections without orders. It reads the Phase 2 CSV directly.

The independent Phase 4.2 review found no P0 or P1 issues. It reran all 16 tests and independently matched the KPI references and chart values. Phase 4.3 fixed its two P2 findings and one P3 finding. The subsequent independent recheck repeated the original cases, passed all 22 tests, and returned a technical GO for Phase 5.

| Review finding | Correction and independent recheck |
| --- | --- |
| P2 · Pandas could accept extra fields as an implicit index | **RESOLVED.** The standard-library CSV parser checks the exact header and row width before creating a DataFrame. The original six-field row and a four-field row were rejected. A correctly quoted CRLF record was accepted. |
| P2 · Git could change the CSV hash by converting line endings on Windows | **RESOLVED.** `.gitattributes` sets `data/sales.csv text eol=lf`. The independent recheck applied the Git checkout filter to the actual CSV object in memory. It retained the original hash for the configured path and changed the hash for an unconfigured control path. |
| P3 · Very large amounts could overflow a Pandas cent sum | **RESOLVED.** The loader rejects amounts above EUR 350.00 before converting to cents and checks the full positive total using Python integers. The original overflow input was rejected. A regression test covers both sides of the total-limit guard. |

The recheck identified one non-blocking P3 limitation. A UTF-8 byte order mark (BOM) is reported as a header error. The supplied CSV and its generator use UTF-8 without a BOM, the app has no external CSV upload, and the worksheet requirements are met with the supplied data. The project accepts this limitation for Task 1.

The initial desktop review was reported by the project owner. The final browser check after Phase 4.3 remains open for filter width and usability on desktop and narrow screens, chart date labels in different browser time zones, and displayed tooltips. AppTest confirmed the revised settings and chart data. Publication, the Streamlit URL, GitHub reachability, and submission remain pending. Tasks 2 and 3 remain pending.

## Checks

- Verified locally that the working directory is the Git root, the initial working tree was clean on `main`, and the configured fetch and push remote is `jmmbuchner-design/ecs-kpi-dashboard`.
- Verified the project’s `.venv` uses Python 3.13.7 and excludes system site packages. Installed Streamlit 1.68.0, Pandas 3.1.2, and the Windows time zone database tzdata 2026.6, plus their transitive dependencies. `pip check` passed.
- Verified Git ignores `.venv/`, Python and test caches, private environment files, Streamlit secrets, and temporary files. Git allows `.env.example` and `.env.*.example` files.
- All 17 dataset checks passed using the project's Python 3.13.7 interpreter. Two runs from different working directories created CSV files with the same SHA-256, `1811cb001fa633ba28b21d74050e3fcc72df9587bfe81a657597bb6cb55f7ede`.
- Reference values across all regions are EUR 91,086.22 for all 900 orders and EUR 33,142.88 for the 312 orders in the previous 30 completed days. Yesterday has 15 orders, EUR 1,562.71 in revenue, and an average order value of EUR 104.18.
- Phase 3 passed all 16 automated tests: 10 analytics tests, 3 integration tests with the original CSV, and 3 Streamlit AppTest tests. The suite matched all supplied KPI references and verified that both charts match the 30-day totals across all regions and for each region. AppTest confirmed the filter, KPI cards, programmed error and empty states, emitted chart specifications, and chart data changes when selecting a region.
- The local Streamlit server returned HTTP 200 for the app page and the health endpoint, then stopped and released its port. Browser rendering and tooltip interaction remain manual acceptance checks.
- SHA-256 matched the Phase 2 value before and after Phase 3. The dataset was not regenerated.
- Phase 4.3 passed all 22 automated tests with Python 3.13.7, including the 16 existing test cases and 6 new regression cases. All supplied KPI references still match. AppTest checks all five region selections, both chart specifications, and the formatted tooltips. An independent CSV calculation also matched every emitted daily and category value for all five selections. `pip check` passed.
- The Phase 4.3 CSV SHA-256 matched the Phase 2 reference before and after the fixes.
- Phase 5.2 reran the full suite with Python 3.13.7. All 22 tests passed and `pip check` passed. The installed Streamlit, Pandas, and Windows tzdata versions match the runtime pins. The Streamlit configuration loaded, and the Europe/Berlin time zone was available. This verifies local readiness.
- The Phase 5.2 CSV still contains 900 synthetic orders across 90 days. Its SHA-256 matches the Phase 2 reference, and `git check-attr` reports `text: set` and `eol: lf` for `data/sales.csv`.
