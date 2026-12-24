-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicate_rows_removed FROM orders_raw;
