-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
SELECT band, 100.0*SUM(refund_gmv)/SUM(gmv) AS refund_rate_pct FROM cleaned_since_launch GROUP BY band;
