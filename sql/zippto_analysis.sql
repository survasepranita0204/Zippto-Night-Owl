-- Zippto Night Owl | MySQL 8.0
-- Analysis period: 2026-09-28 00:00 IST through 2026-11-22 23:59 IST.
-- Inputs: orders_bulk_raw (raw CSV, with text columns), and
-- zippto_analysis_assignments (import experiment_assignment.csv).
-- Import the original ZIP's orders.csv into orders_bulk_raw before running.
-- Run the setup sections first, then select individual answer queries in Workbench.
-- Existing raw tables and earlier analysis views are left unchanged.
-- Source: Zippto Night Owl v1.1, cost_sheet.json, cost_rider_by_hour.csv, stores.csv.

USE zippto_night_owl;

-- 1. Experiment input. Import the CSV into this table once using Workbench.
-- The CSV columns are customer_id, experiment_group, assigned_at.
CREATE TABLE IF NOT EXISTS zippto_analysis_assignments (
    customer_id VARCHAR(50) PRIMARY KEY,
    experiment_group VARCHAR(30) NOT NULL,
    assigned_at VARCHAR(40)
);

-- 2. Parse UTC and local timestamps. Slash dates in the local copy are M/D/YYYY.
CREATE OR REPLACE VIEW zippto_analysis_parsed AS
SELECT r.*,
    CASE
        WHEN TRIM(created_at) LIKE '%Z' THEN DATE_ADD(
            STR_TO_DATE(REPLACE(REPLACE(TRIM(created_at), 'T', ' '), 'Z', ''),
                        '%Y-%m-%d %H:%i:%s'), INTERVAL 330 MINUTE)
        WHEN TRIM(created_at) LIKE '%/%' THEN
            STR_TO_DATE(TRIM(created_at), '%c/%e/%Y %k:%i')
        ELSE STR_TO_DATE(TRIM(created_at), '%Y-%m-%d %H:%i:%s')
    END AS parsed_time_ist,
    CASE
        WHEN LOWER(TRIM(city)) IN ('mumbai', 'bombay') THEN 'Mumbai'
        WHEN LOWER(TRIM(city)) IN ('bengaluru', 'bangalore', 'blr') THEN 'Bengaluru'
        WHEN LOWER(TRIM(city)) IN ('gurugram', 'gurgaon') THEN 'Gurugram'
        WHEN LOWER(TRIM(city)) IN ('hyderabad', 'hyd') THEN 'Hyderabad'
        ELSE TRIM(city)
    END AS city_clean,
    UPPER(TRIM(status)) AS status_clean,
    LOWER(TRIM(is_test)) AS test_clean
FROM orders_bulk_raw r;

-- 3. One row per order ID. Duplicate source copies agree in the original data.
CREATE OR REPLACE VIEW zippto_analysis_ranked AS
SELECT p.*, ROW_NUMBER() OVER (
    PARTITION BY order_id ORDER BY source_system, created_at
) AS row_rank
FROM zippto_analysis_parsed p;

CREATE OR REPLACE VIEW zippto_analysis_refunds AS
SELECT LEFT(order_id, CHAR_LENGTH(order_id) - 2) AS original_order_id,
    SUM(-CAST(gmv AS DECIMAL(14,2))) AS refund_amount
FROM zippto_analysis_ranked
WHERE row_rank = 1 AND status_clean = 'REFUNDED' AND RIGHT(order_id, 2) = '-R'
GROUP BY LEFT(order_id, CHAR_LENGTH(order_id) - 2);

CREATE OR REPLACE VIEW zippto_analysis_delivered AS
SELECT order_id, customer_id, store_id, rider_id, city_clean AS city,
    parsed_time_ist AS time_ist,
    CAST(gmv AS DECIMAL(14,2)) AS gmv,
    CAST(discount AS DECIMAL(14,2)) AS discount,
    CAST(delivery_fee AS DECIMAL(14,2)) AS delivery_fee,
    CAST(NULLIF(TRIM(promised_minutes), '') AS DECIMAL(10,2)) AS promised_minutes,
    CAST(NULLIF(TRIM(delivered_minutes), '') AS DECIMAL(10,2)) AS delivered_minutes
FROM zippto_analysis_ranked
WHERE row_rank = 1 AND status_clean = 'DELIVERED' AND test_clean = 'false';

-- 4. Hourly rider costs and revenue rules from the supplied cost files.
-- Goods margin = 22% of (GMV - discount), plus delivery fee.
-- Refunds are tracked separately for net GMV and refund rate.
CREATE OR REPLACE VIEW zippto_analysis_economics AS
SELECT o.*,
    COALESCE(r.refund_amount, 0) AS refund_amount,
    o.gmv - COALESCE(r.refund_amount, 0) AS net_gmv,
    CASE WHEN HOUR(o.time_ist) < 4 THEN 'Night' ELSE 'Day' END AS hour_band,
    0.22 * (o.gmv - o.discount) + o.delivery_fee AS net_revenue,
    CASE WHEN HOUR(o.time_ist) BETWEEN 0 AND 3 THEN 58
         WHEN HOUR(o.time_ist) IN (4, 5, 22, 23) THEN 42
         ELSE 34 END AS rider_cost,
    7 AS packaging_cost
FROM zippto_analysis_delivered o
LEFT JOIN zippto_analysis_refunds r ON o.order_id = r.original_order_id;

-- Enabled stores from stores.csv. Each incurs cost every launch night,
-- including nights with zero orders. The supplied dataset covers 56 nights.
CREATE OR REPLACE VIEW zippto_analysis_enabled_stores AS
SELECT 'SBEN00' AS store_id, 'Bengaluru' AS city UNION ALL
SELECT 'SBEN01', 'Bengaluru' UNION ALL SELECT 'SBEN02', 'Bengaluru' UNION ALL
SELECT 'SBEN03', 'Bengaluru' UNION ALL
SELECT 'SMUM00', 'Mumbai' UNION ALL SELECT 'SMUM01', 'Mumbai' UNION ALL
SELECT 'SMUM02', 'Mumbai' UNION ALL SELECT 'SMUM03', 'Mumbai' UNION ALL
SELECT 'SGUR00', 'Gurugram' UNION ALL SELECT 'SGUR01', 'Gurugram' UNION ALL
SELECT 'SGUR02', 'Gurugram' UNION ALL SELECT 'SGUR03', 'Gurugram' UNION ALL
SELECT 'SHYD00', 'Hyderabad' UNION ALL SELECT 'SHYD01', 'Hyderabad' UNION ALL
SELECT 'SHYD02', 'Hyderabad' UNION ALL SELECT 'SHYD03', 'Hyderabad';

-- 5. Data quality checks. Expected raw rows 340249, duplicates 3702,
-- UTC rows 102224, missing timestamps 0, distinct test IDs 900.
SELECT COUNT(*) AS raw_rows,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows,
    SUM(TRIM(created_at) LIKE '%Z') AS utc_rows,
    SUM(parsed_time_ist IS NULL) AS missing_timestamps,
    SUM(test_clean = 'true') AS raw_test_rows
FROM zippto_analysis_parsed;

SELECT city_clean, COUNT(*) AS raw_rows
FROM zippto_analysis_parsed GROUP BY city_clean ORDER BY raw_rows DESC;

SELECT COUNT(*) AS delivered_orders,
    COUNT(DISTINCT order_id) AS unique_orders
FROM zippto_analysis_delivered;

-- 6. Answers to the 12 business questions.
-- Q1 | Delivered orders across all 16 weeks.
SELECT COUNT(*) AS delivered_orders FROM zippto_analysis_delivered;

-- Q2 | Net GMV by city since launch.
SELECT city, ROUND(SUM(net_gmv), 2) AS net_gmv
FROM zippto_analysis_economics WHERE time_ist >= '2026-09-28'
GROUP BY city ORDER BY net_gmv DESC;

-- Q3 | Night share since launch.
SELECT ROUND(100.0 * SUM(hour_band = 'Night') / NULLIF(COUNT(*), 0), 2)
    AS night_share_pct
FROM zippto_analysis_economics WHERE time_ist >= '2026-09-28';

-- Q4 | AOV by hour band.
SELECT hour_band, ROUND(AVG(gmv), 2) AS aov
FROM zippto_analysis_economics WHERE time_ist >= '2026-09-28'
GROUP BY hour_band;

-- Q5 | On-time percentage among orders with both timing fields.
SELECT hour_band, COUNT(CASE WHEN promised_minutes IS NOT NULL
    AND delivered_minutes IS NOT NULL THEN 1 END) AS eligible_orders,
    ROUND(100.0 * AVG(CASE WHEN promised_minutes IS NOT NULL
        AND delivered_minutes IS NOT NULL THEN delivered_minutes <= promised_minutes
        ELSE NULL END), 2) AS on_time_pct
FROM zippto_analysis_economics WHERE time_ist >= '2026-09-28'
GROUP BY hour_band;

-- Q6 | Contribution margin by hour band, including all fixed store-nights.
WITH band AS (
    SELECT hour_band, COUNT(*) AS orders, SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost, SUM(packaging_cost) AS packaging_cost
    FROM zippto_analysis_economics WHERE time_ist >= '2026-09-28'
    GROUP BY hour_band
), costs AS (
    SELECT COUNT(*) * 56 * 2300 AS night_store_cost FROM zippto_analysis_enabled_stores
)
SELECT hour_band, orders, ROUND(net_revenue, 2) AS net_revenue,
    rider_cost, packaging_cost,
    CASE WHEN hour_band = 'Night' THEN night_store_cost ELSE 0 END AS store_cost,
    ROUND((net_revenue - rider_cost - packaging_cost
        - CASE WHEN hour_band = 'Night' THEN night_store_cost ELSE 0 END)
        / NULLIF(orders, 0), 2) AS margin_per_order
FROM band CROSS JOIN costs;

-- Q7 | City night contribution after each city's full fixed store cost.
WITH city_margin AS (
    SELECT city, COUNT(*) AS night_orders,
        SUM(net_revenue - rider_cost - packaging_cost) AS contribution
    FROM zippto_analysis_economics
    WHERE time_ist >= '2026-09-28' AND hour_band = 'Night' GROUP BY city
), costs AS (
    SELECT city, COUNT(*) * 56 * 2300 AS fixed_cost
    FROM zippto_analysis_enabled_stores GROUP BY city
)
SELECT c.city, COALESCE(m.night_orders, 0) AS night_orders, c.fixed_cost,
    ROUND(COALESCE(m.contribution, 0) - c.fixed_cost, 2) AS total_margin,
    ROUND((m.contribution - c.fixed_cost) / NULLIF(m.night_orders, 0), 2)
        AS margin_per_night_order
FROM costs c LEFT JOIN city_margin m ON c.city = m.city
ORDER BY margin_per_night_order ASC;

-- Q8 | Share of night customers with at least two night orders.
WITH customers AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM zippto_analysis_delivered
    WHERE time_ist >= '2026-09-28' AND HOUR(time_ist) < 4
    GROUP BY customer_id
)
SELECT COUNT(*) AS night_customers, SUM(night_orders >= 2) AS repeat_customers,
    ROUND(100.0 * SUM(night_orders >= 2) / NULLIF(COUNT(*), 0), 2) AS repeat_rate_pct
FROM customers;

-- Q9 | Refunded GMV / gross GMV by hour band.
SELECT hour_band, ROUND(100.0 * SUM(refund_amount) / NULLIF(SUM(gmv), 0), 2)
    AS refund_rate_pct
FROM zippto_analysis_economics WHERE time_ist >= '2026-09-28'
GROUP BY hour_band;

-- Q10 | Duplicate raw rows removed.
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows FROM orders_bulk_raw;

-- Q11 | Raw UTC timestamps.
SELECT SUM(TRIM(created_at) LIKE '%Z') AS utc_rows FROM orders_bulk_raw;



USE zippto_night_owl;

CREATE TABLE IF NOT EXISTS zippto_analysis_assignments (
    customer_id VARCHAR(50) PRIMARY KEY,
    experiment_group VARCHAR(30) NOT NULL,
    assigned_at VARCHAR(40)
);



-- Q12 | Night orders per assigned user, including users with zero orders.
-- First import experiment_assignment.csv into zippto_analysis_assignments.
-- Check for 20,902 control and 21,098 free_delivery users before reading lift.
SELECT experiment_group, COUNT(*) AS assigned_users
FROM zippto_analysis_assignments GROUP BY experiment_group;

WITH night_counts AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM zippto_analysis_delivered
    WHERE time_ist >= '2026-09-28' AND HOUR(time_ist) < 4
    GROUP BY customer_id
), group_summary AS (
    SELECT a.experiment_group, COUNT(*) AS assigned_users,
        SUM(COALESCE(n.night_orders, 0)) AS night_orders,
        SUM(COALESCE(n.night_orders, 0)) * 1.0000000000 / COUNT(*) AS orders_per_user
    FROM zippto_analysis_assignments a
    LEFT JOIN night_counts n ON a.customer_id = n.customer_id
    GROUP BY a.experiment_group
)
SELECT MAX(CASE WHEN experiment_group = 'control' THEN assigned_users END) AS control_users,
    MAX(CASE WHEN experiment_group = 'free_delivery' THEN assigned_users END) AS free_users,
    ROUND(MAX(CASE WHEN experiment_group = 'control' THEN orders_per_user END), 4) AS control_rate,
    ROUND(MAX(CASE WHEN experiment_group = 'free_delivery' THEN orders_per_user END), 4) AS free_rate,
    ROUND(100 * (MAX(CASE WHEN experiment_group = 'free_delivery' THEN orders_per_user END)
        / NULLIF(MAX(CASE WHEN experiment_group = 'control' THEN orders_per_user END), 0) - 1), 2)
        AS lift_pct
FROM group_summary;



WITH city_band AS (
    SELECT
        city,
        hour_band,
        COUNT(*) AS orders,
        SUM(net_revenue - rider_cost - packaging_cost) AS contribution
    FROM zippto_analysis_economics
    WHERE time_ist >= '2026-09-28'
    GROUP BY city, hour_band
),
store_cost AS (
    SELECT city, COUNT(*) * 56 * 2300 AS fixed_cost
    FROM zippto_analysis_enabled_stores
    GROUP BY city
)
SELECT
    b.city,
    b.hour_band,
    b.orders,
    CASE WHEN b.hour_band = 'Night'
         THEN COALESCE(s.fixed_cost, 0)
         ELSE 0 END AS store_cost,
    ROUND(
        (b.contribution -
            CASE WHEN b.hour_band = 'Night'
                 THEN COALESCE(s.fixed_cost, 0)
                 ELSE 0 END
        ) / NULLIF(b.orders, 0), 2
    ) AS margin_per_order
FROM city_band b
LEFT JOIN store_cost s ON b.city = s.city
ORDER BY b.city, b.hour_band;
