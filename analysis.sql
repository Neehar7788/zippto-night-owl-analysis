-- Zippto Night Owl consolidated SQL reference.
-- Executable queries are split into sql/q01_...sql through sql/q12_...sql.
-- build_sql_answers.py loads cleaned data and executes every query using SQLite.
-- Tables: orders_raw, cleaned_delivered_all, cleaned_since_launch, city_night_margin,
-- assigned_user_outcomes. All timestamps in cleaned_since_launch are IST.

-- Financial definition from source cost_sheet.json:
-- goods gross profit = 22% * (GMV - discount - linked refunded GMV)
-- net revenue = goods gross profit + delivery fee
-- CM = net revenue - hour rider cost - packaging - allocated store-night fixed cost
-- `cm_global` deducts total enabled store-night cost from the launch window across night orders.
-- Store-night calendar in data/processed/store_night_calendar.csv includes zero-order nights.

-- 1 Clean delivered orders, all weeks
SELECT COUNT(*) AS cleaned_delivered_orders FROM cleaned_delivered_all;
-- 2 Net GMV by city since launch
SELECT city_clean, SUM(gmv)-SUM(refund_gmv) AS net_gmv FROM cleaned_since_launch GROUP BY city_clean ORDER BY net_gmv DESC;
-- 3 Night share
SELECT 100.0*SUM(CASE WHEN band='Night' THEN 1 ELSE 0 END)/COUNT(*) AS night_share_pct FROM cleaned_since_launch;
-- 4 AOV by band
SELECT band, AVG(gmv) AS avg_order_value FROM cleaned_since_launch GROUP BY band;
-- 5 On time, inclusive of promised minute
SELECT band, 100.0*AVG(CASE WHEN delivered_minutes<=promised_minutes THEN 1.0 ELSE 0.0 END) AS on_time_pct FROM cleaned_since_launch GROUP BY band;
-- 6 CM/order; includes launch-window fixed store cost allocation
SELECT band, SUM(cm_global)/COUNT(*) AS contribution_margin_per_order FROM cleaned_since_launch GROUP BY band;
-- 7 City with lowest city-specific night CM/order
SELECT city_clean, cm_per_night_order FROM city_night_margin ORDER BY cm_per_night_order ASC LIMIT 1;
-- 8 Night repeat rate
WITH c AS (SELECT customer_id, COUNT(*) n FROM cleaned_since_launch WHERE band='Night' GROUP BY customer_id) SELECT 100.0*SUM(CASE WHEN n>=2 THEN 1 ELSE 0 END)/COUNT(*) AS night_repeat_pct FROM c;
-- 9 Refund rate
SELECT band, 100.0*SUM(refund_gmv)/SUM(gmv) AS refund_rate_pct FROM cleaned_since_launch GROUP BY band;
-- 10 Raw duplicate extras removed
SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicate_rows_removed FROM orders_raw;
-- 11 UTC stamped rows
SELECT SUM(CASE WHEN substr(created_at,-1)='Z' THEN 1 ELSE 0 END) AS utc_stamped_raw_rows FROM orders_raw;
-- 12 Assigned-user night order rate; retain assigned users with zero night orders
SELECT experiment_group, COUNT(*) assigned_users, SUM(night_orders) night_orders, AVG(night_orders) night_orders_per_assigned_user FROM assigned_user_outcomes GROUP BY experiment_group;
