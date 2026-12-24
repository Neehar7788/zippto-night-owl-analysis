# Zippto Night Owl — Final Submission Audit

## Status

**Local analytics submission is reproducibly generated.** Public GitHub publication and live dashboard hosting remain user/account-side and are not claimed. Streamlit browser runtime was not available in the current environment, so dashboard source compile was verified but interactive UI smoke testing is outstanding.

## Actual data and cleaning results

- Raw transaction rows: **340,249**
- Unique transaction IDs after deduplication: **336,547**
- Duplicate extra rows removed: **3,702** (exact duplicate subset: **1,133**)
- Delivered, non-test orders across dataset: **316,981**
- Delivered orders since 2026-09-28 IST: **173,726**
- Night orders since launch: **29,343** (**16.89%**)
- UTC-suffixed raw timestamp rows: **102,224**
- Raw test rows excluded: **917**
- Refund transactions after order-ID dedup: **10,005**
- Unmatched refund rows: **0**
- Night-enabled stores: **16**; eligible store-nights: **896**; zero-order store-nights: **0**

## Financial model and reconciliation

Source cost sheet model used: goods gross profit = 22% × (GMV − discount − linked refunded GMV), plus delivery fee revenue, minus hour-specific rider cost and ₹7 packaging/order. Night store cost is ₹2,300 per enabled store per eligible night. Refund effect is applied once to net merchandise sales before applying the documented goods margin; refunds are not separate orders.

- Total store-night fixed cost: **₹2,060,800**
- Cost allocated to store-nights with orders: **₹2,060,800**
- Unallocated zero-order store-night cost: **₹0**
- Store-cost reconciliation difference: **₹0**
- Day CM/order: **₹94.88**
- Night CM/order: **−₹24.36**
- Overall contribution total reconciles between order-level store-night allocation and pooled Q6 allocation.

## Experiment

Assignment counts: **21,098 free-delivery** and **20,902 control**. Intention-to-treat denominators include all assigned users, including zero-order users.

- Night orders/user: **0.7467 treatment vs 0.6501 control**, **+14.85% lift**; difference 0.0966, 95% CI [0.0670, 0.1262], p=1.66e−10.
- Total orders/user: +3.17%, p=0.000115.
- Conversion: 89.50% vs 89.46%, p=0.891 (no detectable effect).
- Contribution/user: ₹301.97 vs ₹316.41, difference −₹14.45, 95% CI [−₹20.58, −₹8.31], p=3.90e−06.
- City, signup age, pre-treatment order frequency and spend balance checks generated.
- Weekly eight-week assigned-user outcomes generated; trend is descriptive and not proof of durable habit.

## Validation and tests

- All **12/12 SQL query files executed successfully** against materialized SQLite analysis tables.
- **14/14** data and financial validation checks passed.
- **11/11** pytest tests passed.
- Python `compileall` passed for project modules.
- Forecast run and output generated; dashboard source compiles.
- Full `python run.py` pipeline completed successfully and printed its completion banner.

## Generated deliverables

- `reports/answer_table.csv`
- `reports/sql_execution_results.csv`
- `reports/data_quality_report.csv`
- `reports/experiment_results.csv`
- `reports/weekly_experiment.csv`
- `reports/randomisation_checks.csv`
- `reports/city_band_economics.csv`, `hourly_economics.csv`, `weekly_economics.csv`
- `reports/night_demand_forecast_4w.csv`, `forecast_model_comparison.csv`
- `reports/day_cross_sell.csv`
- `reports/zippto_business_analysis.pdf` and Markdown equivalent
- `reports/cfo_memo.pdf` and Markdown equivalent
- `walkthrough.md`, `README.md`, `project_audit.md`

## Remaining items / limitations

1. Create the public GitHub repository and push the project (not done from this workspace).
2. Deploy Streamlit Community Cloud and verify public URL (not done).
3. Install Streamlit and run an interactive browser smoke test (not available here).
4. Dashboard is a seven-tab app, not split into separate Streamlit multipage modules; the tabs implement the requested seven sections.
5. Ask-the-data chat is not implemented; it is a bonus feature and was deferred.
6. Forecasting is exploratory with only eight launch weeks; its four-week prediction should not be treated as operational certainty.
7. Cost sheet lacks other overheads such as payment fees, support, spoilage, marketing, tax or platform expenses.
8. Data shows no zero-order store-nights in the current defined calendar, but the calendar and allocation logic explicitly include them if present.

## Run commands

```bash
pip install -r requirements.txt
python run.py
python -m pytest -v
streamlit run dashboard/app.py
```

## Completion estimate

**Approximately 86% of requested end-to-end submission scope is complete**, based on checked implementation items. Mandatory analytics, SQL answers, financial reconciliations, experiment inference, report, memo and tests are complete locally. Public repository/deployment and interactive dashboard verification remain unverified; ask-the-data bonus is deferred.
