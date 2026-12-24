# Existing Project Audit — Zippto Night Owl

Reviewed initial bundle: `README.md`, `analysis.sql`, `cleaning.py`, `dashboard.py`, `report.md`. Original v1.1 data files and cost sheet were inspected directly.

## Existing functionality worth preserving

- Mixed timestamp recognition based on the `Z` suffix and UTC-to-IST conversion concept.
- Canonical city alias mapping (Mumbai/Bombay, Bengaluru/Bangalore/BLR, Gurugram/Gurgaon, Hyderabad/Hyd).
- `order_id` deduplication as transaction-level key; refund suffix handling and parent-order linkage.
- Delivered/non-test business KPI filtering and launch cutoff.
- Source cost sheet's 22% goods margin, delivery fee, ₹7 packaging and ₹2,300/night-enabled store cost definitions.
- Basic question query structure and existing report's executive narrative/CFO recommendation format.

## Defects repaired

### `cleaning.py`
- Original script required `./data` relative to current working directory and failed when run from the bundle's root without that folder.
- Timestamp parse used row-wise apply; replaced with split-format vectorized conversion and Asia/Kolkata normalization.
- Dedup originally retained first input row without deterministic timestamp sorting; now sorts by transaction and normalized timestamp.
- Original margin excluded refund effect and did not document refund effect through net merchandise sales.
- Original store cost used hardcoded 56 nights and applied a simple pooled allocation without a complete store × date calendar.
- Original audit was console-only and lacked missing customer foreign keys, status/timestamp/duration checks, test anomaly overlap, refund exceptions and reconciliation outputs.
- No city/hour/week financial exports or repeatable validation output.

### `analysis.sql`
- SQL was DuckDB-flavored but not run against a database; queries were templates only.
- Timestamp conversion expression was fragile for timezone semantics and did not explicitly validate mixed formats.
- Q6 used a fixed 56-night assumption and didn't include refunds in margin calculation.
- Q7 city fixed-cost logic was not robustly materialized.
- No 12-file query separation or execution log.

### `dashboard.py`
- Only a handful of metrics and charts; no seven-section navigation, experiment outcomes, data quality view, cost composition or drill-down by group.
- Filters were limited and fixed store costs could become misleading under city/week/group slices.
- Refund chart summed refund value without computing refund rate.
- It depended on a missing/ambiguous output path and did not calculate financial allocations under filters.

### `report.md`
- Prior metrics were based on the earlier margin treatment (night −₹21.52 and day +₹97.17), which changes when refunds are included in net merchandise sales.
- It did not contain a rigorous store-night reconciliation, executable query evidence, confidence intervals for all experiment outcomes, complete randomization diagnostics or an actual generated PDF.

## Missing components added

Modular validation, experiment inference, city/hour/week economics, four-week exploratory forecast, SQL execution harness, seven-view Streamlit dashboard, 12 individual SQL files, automated tests, data dictionary, walkthrough, PDF report, one-page CFO memo, public-repository-ready README and ignore rules.

## Known limitations

- Streamlit is not installed in this execution environment, so dashboard runtime/browser smoke testing was not possible; source compiles and dependencies are declared.
- Full `run.py` was not run as a single uninterrupted invocation due long runtime in this sandbox. Each stage was executed independently, including cleaning, experiment, economics, validation, forecast, report generation, SQL execution and tests.
- Public GitHub creation and public Streamlit deployment are not account-side actions performed here.
- Cost sheet does not document other overhead categories; model avoids inventing them.
