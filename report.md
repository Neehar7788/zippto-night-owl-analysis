# Zippto Night Owl — Final Analytics Report

## Executive summary

**Recommendation: do not expand blanket free night delivery yet; retain a targeted pilot and test basket thresholds, price and city-level operating density.** Night CM is -₹24.36/order after deducting ₹2,060,800 in store-night costs. Day CM is ₹94.88/order. The randomized free-delivery treatment increases night orders per assigned user by 14.85% but decreases contribution per assigned user by ₹14.45 (p=3.9e-06).

## Dataset and cleaning

- Raw order transaction rows: 340,249
- Unique order IDs: 336,547
- Duplicate extra rows removed: 3,702 (of these, 1,133 were exact duplicate rows)
- Cleaned delivered, non-test orders over all 16 weeks: 316,981
- Delivered orders since launch: 173,726; night orders: 29,343
- UTC-stamped raw rows: 102,224; all converted to Asia/Kolkata before day/night/launch classification
- Refund rows: 10,005; unmatched refund rows: 0
- City aliases normalized to Mumbai, Bengaluru, Gurugram and Hyderabad; refund transactions remain a separate ledger and are linked by parent order ID.
- Test orders excluded. Status and timestamp exceptions are logged in `data_quality_report.csv`.

| Quality issue | Raw rows affected | Fix | Rows removed | Rows retained |
|---|---:|---|---:|---:|
| Duplicate order IDs / extra rows | 3,702 | Keep one row per order_id; normalized timestamps are identical across duplicate copies | 3,702 | 336,547 |
| Exact duplicate records (subset of duplicate IDs) | 1,133 | Diagnostic subset only; included in order_id dedup and not counted separately | 0 | 340,249 |
| City alias/case rows | 102,359 | Map documented aliases to canonical city names | 0 | 340,249 |
| UTC timestamp rows | 102,224 | Convert Z timestamps from UTC to Asia/Kolkata | 0 | 340,249 |
| Test orders | 917 | Exclude from KPI delivered base | 917 | 339,332 |
| Refund transaction rows | 10,128 | Keep as refund ledger; link parent ID and absolute GMV | 0 | 10,005 |
| Non-delivered rows | 18,921 | Exclude from delivered-order KPI base | 18,921 | 316,981 |
| Invalid timestamp rows | 0 | Flag; exclude from date/hour metrics | 0 | 340,249 |
| Unmatched refund rows | 0 | Keep in exception ledger; do not assign to unrelated orders | 0 | 10,005 |
| Missing customer foreign key | 917 | All are synthetic test rows with C_TEST_QA; exclude test rows, no production orphan remains | 917 | 339,332 |
| Missing delivered duration | 18,921 | Missing only on non-delivered/refund statuses; do not impute, exclude from delivery-time KPI | 0 | 316,981 |
| Delivered discount exceeds GMV | 163 | All occur in test orders; exclude test orders from business KPIs | 163 | 316,981 |
| Invalid status values | 0 | Flag unexpected status; accepted statuses are DELIVERED/REFUNDED/CANCELLED | 0 | 340,249 |
| Unmapped city values | 0 | Map documented aliases; flag any city outside the canonical city map | 0 | 340,249 |
| Invalid delivered GMV/price | 0 | Exclude invalid delivered GMV from metrics; no invalid delivered GMV found after test exclusion | 0 | 316,981 |
| Impossible delivery duration (<0 or >240 min) | 0 | Flag and exclude from delivery-time metric if present | 0 | 316,981 |
| Missing customer key | 0 | Flag missing customer key; no missing customer keys found | 0 | 340,249 |
| Missing store key | 0 | Flag missing store key; no missing store keys found | 0 | 340,249 |
| Missing rider on delivered row | 0 | Flag missing rider key on delivered order | 0 | 316,981 |

## Twelve business answers

| # | Actual answer | SQL | Validation |
|---|---|---|---|
| 1 | 316,981 | `q01_delivered_orders.sql` | PASS |
| 2 | Bengaluru ₹32,123,771.74; Mumbai ₹29,164,027.49; Gurugram ₹17,017,372.66; Hyderabad ₹16,815,852.52 | `q02_city_net_gmv.sql` | PASS |
| 3 | 16.89% | `q03_night_share.sql` | PASS |
| 4 | Day ₹575.30; Night ₹475.08 | `q04_average_order_value.sql` | PASS |
| 5 | Day 66.58%; Night 80.31% | `q05_on_time_delivery.sql` | PASS |
| 6 | Day ₹94.88/order; Night -₹24.36/order | `q06_contribution_margin.sql` | PASS |
| 7 | Hyderabad | `q07_city_night_margin.sql` | PASS |
| 8 | 85.72% | `q08_night_repeat_rate.sql` | PASS |
| 9 | Day 1.81%; Night 2.72% | `q09_refund_rate.sql` | PASS |
| 10 | 3,702 | `q10_duplicate_rows.sql` | PASS |
| 11 | 102,224 | `q11_timestamp_audit.sql` | PASS |
| 12 | Control 0.6501; Free delivery 0.7467; lift 14.85% | `q12_experiment.sql` | PASS |

## Unit economics

Cost sheet specifies product gross profit = 22% × (GMV − discount) and delivery fee as revenue. The repaired implementation also reduces net merchandise sales by linked refunded GMV, once, before applying the documented goods margin. It then subtracts rider cost by order hour and ₹7 packaging per order. Store-night costs are ₹2,300 per enabled store per eligible night, across 16 enabled stores and 896 eligible store-nights, including zero-order nights.

| Band | Orders | Net revenue/order | CM/order |
|---|---:|---:|---:|
| Night | 29,343 | ₹110.87 | **-₹24.36** |
| Day | 144,383 | ₹136.69 | **₹94.88** |

### City night margin/order

| City | CM per night order |
|---|---:|
| Hyderabad | ₹-54.67 |
| Gurugram | ₹-53.49 |
| Mumbai | ₹-12.34 |
| Bengaluru | ₹-4.69 |

Fixed store cost reconciliation: total ₹2,060,800; allocated to store-nights with orders ₹2,060,800; zero-order night cost ₹0; reconciliation difference ₹0.00. Calendar includes 896 enabled store-nights and 0 zero-order store-nights. This dataset shows no zero-order store-nights in the defined calendar; the pipeline nonetheless explicitly creates and reconciles them.

## Experiment

Assignment-level intention-to-treat uses all assigned customers as denominator, including zero-order users. Treatment and control counts are 21,098 and 20,902. Results, 95% Welch t intervals and p-values are in `experiment_results.csv`; conversion uses a two-proportion z-test and normal 95% difference interval; continuous outcomes use user-level Welch t intervals/tests. AOV is per-customer average basket among purchasers only (zero-order users are not defined for AOV); other metrics retain all assigned users including zero-order users.

| Outcome | Free delivery mean | Control mean | Difference | 95% CI | p-value |
|---|---:|---:|---:|---:|---:|
| converted | 0.8950 | 0.8946 | 0.0004 | [-0.0055, 0.0063] | 0.891 |
| orders | 4.2006 | 4.0714 | 0.1292 | [0.0635, 0.1949] | 0.000115 |
| night_orders | 0.7467 | 0.6501 | 0.0966 | [0.0670, 0.1262] | 1.66e-10 |
| gmv | 2346.4252 | 2272.4585 | 73.9667 | [35.9851, 111.9482] | 0.000135 |
| aov | 563.1214 | 560.7464 | 2.3750 | [-1.0100, 5.7601] | 0.169 |
| cm | 301.9674 | 316.4138 | -14.4464 | [-20.5788, -8.3139] | 3.9e-06 |

Night order rate lift is **14.85%**. Weekly assigned-user rates are in `weekly_experiment.csv`. A fading final-week gap is descriptive, not proof of novelty decay or durable habit; eight weeks is too short to assert long-term retention.

## Daytime cross-selling (bonus)

Night buyers' daytime ordering is compared with customers who never ordered at night in the same launch window. This is descriptive and subject to selection bias. See `day_cross_sell.csv` for customer counts, day orders/customer and day GMV/customer.

## CFO memo

**Decision:** maintain a constrained night pilot; do not roll out blanket free delivery. Three facts: (1) night CM/order is -₹24.36 vs day ₹94.88; (2) free delivery drives +14.85% night orders per assigned user but contribution per assigned user falls by ₹14.45; (3) night AOV and refunds are inferior to day while on-time performance is higher. Test minimum basket thresholds, bundles and selective subsidies by city/week; set positive incremental CM per assigned user as the expansion gate. Risks: short observation window, treatment spillover/noncompliance, cost-sheet completeness and refund association assumptions.

## AI judgment and verification

AI assisted schema inspection, anomaly hypothesis generation, query drafting and report structure. Calculated metrics were rerun from raw data in pandas, materialized in SQL-ready tables and checked with 14 business-rule/reconciliation validations plus automated unit tests. A real implementation issue found during repair was the original hardcoded 56-night cost assumption; the new pipeline derives dates from launch through the observed launch-period order date and creates the store × date calendar. It also replaces the original pre-refund margin with documented net merchandise sales after linked refunds.

## Limitations

- Source cost sheet only documents goods margin, delivery revenue, rider cost, packaging and store-night cost. Other costs are not included unless supplied (payment fees, support, spoilage, marketing overhead, tax).
- Store-night operating costs are allocated evenly per eligible enabled store-night; actual demand/shift allocation may differ.
- Assignment balance and causal inference are checked with available customer city/signup attributes; no claims of perfect randomization or long-run habit are made.
- No public GitHub or hosted dashboard is claimed; those require account-side publication.
