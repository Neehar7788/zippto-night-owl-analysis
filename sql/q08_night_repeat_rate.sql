-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
WITH c AS (SELECT customer_id, COUNT(*) n FROM cleaned_since_launch WHERE band='Night' GROUP BY customer_id) SELECT 100.0*SUM(CASE WHEN n>=2 THEN 1 ELSE 0 END)/COUNT(*) AS night_repeat_pct FROM c;
