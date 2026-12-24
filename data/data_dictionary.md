# Zippto dataset data dictionary (source schema)

## orders.csv (340,249 raw rows; 15 columns)
`order_id` transaction key (refund transactions have `-R` suffix); `customer_id`; `store_id`; `rider_id`; `city` (case/alias variations); `created_at` (Z-suffixed UTC or naive IST local); `source_system`; `status` (DELIVERED/REFUNDED/CANCELLED); `gmv` (refund rows negative); `discount`; `delivery_fee`; `promo_code`; `promised_minutes`; `delivered_minutes`; `is_test`.

## customers.csv
`customer_id` user key; `city`; `signup_date`.

## stores.csv
`store_id`; `city`; `night_enabled` (eligible for fixed night operating cost).

## riders.csv
`rider_id`; `city`.

## experiment_assignment.csv
`customer_id`; `experiment_group` (free_delivery/control); `assigned_at`. User assignment is the experiment denominator.

## cost_rider_by_hour.csv
`hour`; `rider_cost_per_order`.

## cost_sheet.json
`gross_margin_on_goods` (0.22); `packaging_cost_per_order` (₹7); `night_store_cost_per_store_per_night_inr` (₹2,300); note states goods gross margin × net merchandise sales plus delivery fee as net revenue and fixed night cost applies to enabled store every night since launch.

## Cleaning definitions
Canonical city map: Mumbai/Bombay; Bengaluru/Bangalore/BLR; Gurugram/Gurgaon; Hyderabad/Hyd. Unique `order_id` rows retained in sorted timestamp order. Refund GMV is absolute negative transaction value linked by removing the `-R` suffix. Orders and refund ledger are separate. Night is local IST hour 0–3; day 4–23; launch cutoff is 2026-09-28 00:00 IST.
