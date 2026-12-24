-- Zippto query; run after ingestion/cleaning materializes the named analysis tables.
SELECT experiment_group, COUNT(*) assigned_users, SUM(night_orders) night_orders, AVG(night_orders) night_orders_per_assigned_user FROM assigned_user_outcomes GROUP BY experiment_group; -- lift = (free_delivery/control - 1)*100
