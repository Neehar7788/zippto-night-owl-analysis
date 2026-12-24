# Zippto Night Owl Analytics

Decision analytics for the Zippto midnight–4 AM grocery delivery launch and randomized free-delivery offer. Built from Zippto Night Owl v1.1; reports use cleaned, delivered, non-test order rows, IST event times, linked refund ledger and the source cost sheet.

## Run locally

1. Place the original dataset files under `data/raw/` (the expected files are orders, customers, stores, riders, experiment_assignment, cost_rider_by_hour, cost_sheet.json and questions.md).
2. Create a Python 3.11+ environment and install dependencies: `pip install -r requirements.txt`
3. Run full analysis: `python run.py`
4. Start the BI dashboard: `streamlit run dashboard/app.py`
5. Tests: `python -m pytest -v`

`run.py` runs cleaning, experiment analysis, economics exports, validation, PDF/Markdown report generation and execution of all 12 SQL files against SQLite-materialized analysis tables. Raw files are read only; processed files are written to `data/processed/` and results to `reports/`.

## Architecture

- `cleaning.py`: ingestion, mixed UTC/IST normalization, city normalization, order-ID deduplication, refund parent linkage, delivered/test filters, cost model and complete enabled-store × night-date calendar.
- `experiment_analysis.py`: user-level intention-to-treat, 95% Welch confidence intervals and p-values, conversion/order/night-order/GMV/CM effects, balance checks and weekly treatment rates.
- `metrics.py`: city-band, hourly and weekly economics exports.
- `validation.py`: 14 structural and financial reconciliation assertions.
- `sql/`: 12 individual question queries, executed by `build_sql_answers.py`.
- `dashboard/app.py`: seven tabbed dashboard views with city, band, week and experiment filters plus order drilldown.
- `build_reports.py`: business analysis PDF, CFO memo PDF and Markdown report.

## Financial methodology

The source `cost_sheet.json` defines goods gross profit as 22% of `(GMV - discount)` and delivery fee as revenue. The repair reduces net merchandise sales by the linked refunded GMV once, applies the documented 22% goods margin, adds delivery fee, then deducts rider cost by order hour and ₹7 packaging/order. ₹2,300 fixed operating cost is applied per night-enabled store per eligible night. The full store × date calendar includes zero-order store-nights and fixed costs reconcile. Night CM/order is reported after all eligible night fixed cost is allocated across night orders; city-level night margin applies each city's enabled-store cost pool to its city night volume.

## Key generated outputs

- `reports/answer_table.csv` — Q1–Q12 results and SQL filenames
- `reports/sql_execution_results.csv` — actual execution status and result for all query files
- `reports/data_quality_report.csv` — raw issues, fix, removals and retained rows
- `reports/experiment_results.csv`, `weekly_experiment.csv`, `randomisation_checks.csv`
- `reports/unit_economics_band.csv`, `city_band_economics.csv`, `hourly_economics.csv`, `weekly_economics.csv`
- `reports/zippto_business_analysis.pdf`, `cfo_memo.pdf`
- `reports/night_demand_forecast_4w.csv` and model comparison

## Dashboard

Seven sections: Executive Overview, Night vs Day, City Performance, Unit Economics, Experiment, Customer Behaviour and Data Quality. Sidebar filters update the analysis subset; fixed store-night cost is recalculated for selected cities and weeks. Experiment group filtering shares operational costs proportionally and is flagged in the interface.

## Limitations

The supplied sheet does not include all potential overheads (payment fees, support, spoilage, taxes, marketing or other platform costs). Store-night cost allocation is a fixed per-store-night assumption. Eight launch weeks are not sufficient to claim lasting habit formation. Experiment inference is intention-to-treat and may be affected by interference or noncompliance. Forecasts are short-history exploratory estimates, not operational commitments. Public GitHub and hosted dashboard deployment are not performed by this local pipeline.

## Submission artifacts

- Business report: [`reports/zippto_business_analysis.pdf`](reports/zippto_business_analysis.pdf)
- One-page CFO memo: [`reports/cfo_memo.pdf`](reports/cfo_memo.pdf)
- Twelve-answer table: [`reports/answer_table.csv`](reports/answer_table.csv)
- Data quality audit: [`reports/data_quality_report.csv`](reports/data_quality_report.csv)
- Experiment results and weekly novelty table: [`reports/experiment_results.csv`](reports/experiment_results.csv), [`reports/weekly_experiment.csv`](reports/weekly_experiment.csv)
- Validation log: [`reports/validation_results.csv`](reports/validation_results.csv)

Dashboard source compiles, but an interactive browser smoke test was not performed in this environment because Streamlit is not installed. Install requirements and launch locally before publishing to Streamlit Community Cloud.
