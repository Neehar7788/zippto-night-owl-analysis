-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
SELECT city_clean, SUM(gmv)-SUM(refund_gmv) AS net_gmv FROM cleaned_since_launch GROUP BY city_clean ORDER BY net_gmv DESC;
