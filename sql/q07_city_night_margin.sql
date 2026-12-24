-- City-level CM/order after city-specific store-night fixed-cost allocation.
SELECT city_clean, cm_per_night_order FROM city_night_margin ORDER BY cm_per_night_order ASC LIMIT 1;
