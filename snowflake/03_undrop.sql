-- Drop a table and bring it back with Time Travel.
-- Uses the small pk_test table from 02_primary_key_surprise.sql.
USE WAREHOUSE practice_wh;
USE SCHEMA practice_db.factory;

DROP TABLE pk_test;
UNDROP TABLE pk_test;
SELECT * FROM pk_test;  -- it's back

-- This only works inside the Time Travel window (1 day by default).
SHOW PARAMETERS LIKE 'DATA_RETENTION_TIME_IN_DAYS' IN TABLE pk_test;
