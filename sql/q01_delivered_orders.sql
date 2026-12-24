-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
SELECT COUNT(*) AS cleaned_delivered_orders FROM cleaned_delivered_all;
