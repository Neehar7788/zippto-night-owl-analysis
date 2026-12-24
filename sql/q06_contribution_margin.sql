-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
SELECT band, SUM(cm_global)/COUNT(*) AS contribution_margin_per_order FROM cleaned_since_launch GROUP BY band; -- cm_global includes all launch-period night store costs, including zero-order store-nights
