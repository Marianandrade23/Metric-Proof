CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    customer_name VARCHAR,
    region VARCHAR
);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name VARCHAR,
    category VARCHAR,
    unit_cost DECIMAL(10, 2)
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    order_date DATE,
    promised_date DATE,
    delivered_date DATE,
    status VARCHAR
);
CREATE TABLE order_items (
    order_id INTEGER,
    line_number INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price DECIMAL(10, 2),
    discount DECIMAL(4, 2),
    PRIMARY KEY (order_id, line_number)
);
CREATE TABLE production_runs (
    run_id INTEGER PRIMARY KEY,
    product_id INTEGER,
    run_date DATE,
    run_type VARCHAR,
    units_started INTEGER,
    units_scrapped INTEGER
);
