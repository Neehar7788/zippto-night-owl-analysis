-- Count raw created_at values ending in the UTC marker Z.
SELECT SUM(CASE WHEN substr(created_at,-1)='Z' THEN 1 ELSE 0 END) AS utc_stamped_raw_rows FROM orders_raw;
