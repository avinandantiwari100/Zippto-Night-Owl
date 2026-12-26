# Data dictionary and table relationships

## `orders.csv`
- `order_id`: transaction identifier; refund rows append `-R`.
- `customer_id`: customer key; joins customers and experiment assignment.
- `store_id`: store key; joins stores.
- `rider_id`: rider key; joins riders.
- `city`: raw city label; normalize to four canonical names.
- `created_at`: mixed timestamp source; `Z` suffix means UTC, otherwise app local IST.
- `source_system`: `legacy_pos` or `app`.
- `status`: `DELIVERED`, `REFUNDED`, `CANCELLED`.
- `gmv`: merchandise gross value; refund rows are negative.
- `discount`: order discount.
- `delivery_fee`: delivery fee actually charged.
- `promised_minutes`, `delivered_minutes`: service timing fields.
- `is_test`: test-order flag.

## Dimensions
- `customers.csv`: `customer_id`, customer city, signup date.
- `stores.csv`: `store_id`, canonical city, `night_enabled`.
- `riders.csv`: `rider_id`, canonical city.
- `experiment_assignment.csv`: one row per assigned customer, treatment/control group and assignment date.

## Cost inputs
- `cost_sheet.json`: 22% goods gross margin, ₹7 packaging/order, ₹2,300 per night-enabled store-night.
- `cost_rider_by_hour.csv`: rider cost per order by local hour.

## Relationships
- `orders.customer_id` → `customers.customer_id`
- `orders.store_id` → `stores.store_id`
- `orders.rider_id` → `riders.rider_id`
- `experiment_assignment.customer_id` → `customers.customer_id`
- Refund order `Oxxxx-R` → delivered base order `Oxxxx`
