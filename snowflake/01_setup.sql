-- Set up the same practice data in Snowflake.
-- Run this in a Snowsight worksheet (a free trial account is enough).

-- A warehouse is the computer that runs the queries. It does not store data.
-- AUTO_SUSPEND = 60 turns it off after 60 seconds without work, so it stops costing money.
CREATE WAREHOUSE IF NOT EXISTS practice_wh
    WAREHOUSE_SIZE = 'XSMALL'
    AUTO_SUSPEND = 60
    AUTO_RESUME = TRUE
    INITIALLY_SUSPENDED = TRUE;

CREATE DATABASE IF NOT EXISTS practice_db;
CREATE SCHEMA IF NOT EXISTS practice_db.factory;

USE WAREHOUSE practice_wh;
USE SCHEMA practice_db.factory;

-- Next:
-- 1. Run the CREATE TABLE code from ../schema.sql here.
-- 2. In Snowsight, open each table and use "Load Data" to upload its CSV file
--    from the ../data folder. The first line of each file is the header.
