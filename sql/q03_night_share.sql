-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
SELECT 100.0*SUM(CASE WHEN band='Night' THEN 1 ELSE 0 END)/COUNT(*) AS night_share_pct FROM cleaned_since_launch;
