-- Zippto Night Owl | Raw input setup for MySQL 8.0
-- Run this file first on a fresh installation.
CREATE DATABASE IF NOT EXISTS zippto_night_owl;
USE zippto_night_owl;

-- Keep the CSV values as text so the analysis views can parse them.
CREATE TABLE IF NOT EXISTS orders_bulk_raw (
    order_id VARCHAR(50),
    customer_id VARCHAR(50),
    store_id VARCHAR(50),
    rider_id VARCHAR(50),
    city VARCHAR(100),
    created_at VARCHAR(40),
    source_system VARCHAR(50),
    status VARCHAR(30),
    gmv VARCHAR(30),
    discount VARCHAR(30),
    delivery_fee VARCHAR(30),
    promo_code VARCHAR(100),
    promised_minutes VARCHAR(30),
    delivered_minutes VARCHAR(30),
    is_test VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS zippto_analysis_assignments (
    customer_id VARCHAR(50) PRIMARY KEY,
    experiment_group VARCHAR(30) NOT NULL,
    assigned_at VARCHAR(40)
);

-- Import steps in MySQL Workbench:
-- 1. Extract orders.csv and experiment_assignment.csv from the source ZIP.
-- 2. Right-click orders_bulk_raw > Table Data Import Wizard. Select orders.csv.
--    Import into the existing table, with the first row as column headers.
-- 3. Import experiment_assignment.csv into zippto_analysis_assignments the same way.
-- 4. Run the analysis setup and answer queries in zippto_analysis.sql.
-- If tables already contain data, check counts before importing again.

SELECT COUNT(*) AS raw_order_rows FROM orders_bulk_raw;
SELECT COUNT(*) AS assigned_users FROM zippto_analysis_assignments;
