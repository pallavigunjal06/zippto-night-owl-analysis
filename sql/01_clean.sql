-- Raw load
CREATE TABLE raw AS SELECT * FROM read_csv('data/orders.csv', header=true,
  types={'created_at':'VARCHAR','promo_code':'VARCHAR'});

-- 1. Timestamps: rows ending in Z (legacy_pos) are UTC, the rest are already IST
-- 2. City spellings mapped to 4 canonical names
CREATE TABLE std AS
SELECT * EXCLUDE (city, created_at),
  CASE WHEN created_at LIKE '%Z' THEN strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + INTERVAL 330 MINUTE
       ELSE strptime(created_at,'%Y-%m-%d %H:%M:%S') END AS ist,
  CASE WHEN lower(trim(city)) IN ('mumbai','bombay') THEN 'Mumbai'
       WHEN lower(trim(city)) IN ('bengaluru','bangalore','blr') THEN 'Bengaluru'
       WHEN lower(trim(city)) IN ('gurugram','gurgaon') THEN 'Gurugram'
       WHEN lower(trim(city)) IN ('hyderabad','hyd') THEN 'Hyderabad'
       ELSE city END AS city
FROM raw;

-- 3. Duplicates: one row per order_id (copies agree on time and GMV after step 1)
CREATE TABLE dedup AS SELECT * FROM std
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY source_system, delivered_minutes NULLS LAST) = 1;

-- 4. Test orders removed
CREATE TABLE clean AS SELECT * FROM dedup WHERE NOT is_test;

-- 5. Refund rows (negative) attached to their original order, so they inherit ITS time
CREATE TABLE refunds AS
SELECT replace(order_id,'-R','') AS order_id, -sum(gmv) AS refund FROM clean WHERE status='REFUNDED' GROUP BY 1;

CREATE TABLE orders AS
SELECT c.order_id, c.customer_id, c.store_id, s.night_enabled, s.city, c.ist,
  c.gmv, c.discount, c.delivery_fee, coalesce(r.refund,0) AS refund,
  (c.delivered_minutes <= c.promised_minutes) AS on_time,
  hour(c.ist) AS hr, hour(c.ist) < 4 AS is_night,
  c.ist >= TIMESTAMP '2026-09-28' AS since_launch,
  CAST(date_diff('day', DATE '2026-08-03', CAST(c.ist AS DATE)) // 7 + 1 AS INT) AS week,
  e.experiment_group AS grp,
  h.rider_cost_per_order::DOUBLE AS rider_cost, 7.0::DOUBLE AS packaging,
  (0.22*(c.gmv - c.discount) + c.delivery_fee)::DOUBLE AS net_revenue
FROM clean c
LEFT JOIN refunds r USING(order_id)
JOIN read_csv('data/stores.csv') s ON s.store_id=c.store_id
JOIN read_csv('data/cost_rider_by_hour.csv') h ON h.hour=hour(c.ist)
LEFT JOIN read_csv('data/experiment_assignment.csv') e ON e.customer_id=c.customer_id
WHERE c.status='DELIVERED';

-- Night store cost: Rs 2,300 for every night-enabled store, every night since launch
CREATE TABLE store_nights AS
SELECT s.store_id, s.city, CAST(d.d AS DATE) AS night, 2300.0::DOUBLE AS cost
FROM read_csv('data/stores.csv') s,
     generate_series(TIMESTAMP '2026-09-28', TIMESTAMP '2026-11-22', INTERVAL 1 DAY) d(d)
WHERE s.night_enabled;
