-- Surprise: a standard Snowflake table accepts the same primary key twice.
USE WAREHOUSE practice_wh;
USE SCHEMA practice_db.factory;

CREATE TABLE pk_test (
    order_id INTEGER PRIMARY KEY,
    note VARCHAR
);

INSERT INTO pk_test VALUES (1, 'first');
INSERT INTO pk_test VALUES (1, 'same key again');  -- no error!

SELECT * FROM pk_test;  -- two rows with order_id 1

-- So checking for duplicates is my job:
SELECT order_id, COUNT(*) AS copies
FROM pk_test
GROUP BY order_id
HAVING COUNT(*) > 1;

-- One way to keep a single row per key:
SELECT *
FROM pk_test
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY note) = 1;
