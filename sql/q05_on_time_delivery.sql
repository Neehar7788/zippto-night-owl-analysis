-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
SELECT band, 100.0*AVG(CASE WHEN delivered_minutes<=promised_minutes THEN 1.0 ELSE 0.0 END) AS on_time_pct FROM cleaned_since_launch GROUP BY band;
