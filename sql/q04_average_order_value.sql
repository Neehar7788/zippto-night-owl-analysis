-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
SELECT band, AVG(gmv) AS avg_order_value FROM cleaned_since_launch GROUP BY band;
