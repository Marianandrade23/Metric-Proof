-- Put the definitions in the database, so nobody has to remember them.
-- Needs the tables and data from 01_setup.sql.
USE WAREHOUSE practice_wh;
USE SCHEMA practice_db.factory;

-- One row per product in an order, already without cancelled orders.
-- It repeats the region and the category on purpose, so reports need fewer
-- joins. That is the idea behind a star schema.
CREATE OR REPLACE VIEW sales AS
SELECT
    o.order_id,
    o.order_date,
    c.customer_id,
    c.region,
    p.product_name,
    p.category,
    i.quantity * i.unit_price * (1 - i.discount) AS revenue,
    i.quantity * p.unit_cost AS cost
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
JOIN customers c ON c.customer_id = o.customer_id
JOIN products p ON p.product_id = i.product_id
WHERE o.status <> 'CANCELLED';

-- Real production only, without test runs.
CREATE OR REPLACE VIEW production AS
SELECT r.run_date, p.product_name, r.units_started, r.units_scrapped
FROM production_runs r
JOIN products p ON p.product_id = r.product_id
WHERE r.run_type = 'PRODUCTION';

SELECT SUM(revenue) AS revenue_2025
FROM sales
WHERE YEAR(order_date) = 2025;

SELECT SUM(units_scrapped) / SUM(units_started) AS scrap_rate_2025
FROM production
WHERE YEAR(run_date) = 2025;
