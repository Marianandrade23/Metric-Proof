"""Load the CSV files into DuckDB and run SQL safely."""

import threading
from pathlib import Path

import duckdb

HERE = Path(__file__).parent
TABLES = ["customers", "products", "orders", "order_items", "production_runs"]


def connect():
    """Build a fresh in-memory database, then lock it down.

    An AI writes the SQL that runs here, so after loading I turn off access to
    my files and the internet, and lock the settings so SQL can't turn it on.
    """
    con = duckdb.connect()
    con.execute((HERE / "schema.sql").read_text(encoding="utf-8"))
    for table in TABLES:
        path = (HERE / "data" / f"{table}.csv").as_posix().replace("'", "''")
        con.execute(f"COPY {table} FROM '{path}' (HEADER)")
    con.execute("SET enable_external_access = false")
    con.execute("SET lock_configuration = true")
    return con


def run_select(con, sql, seconds=10):
    """Run one SELECT and return its rows. Anything else is refused."""
    statements = con.extract_statements(sql)
    if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
        raise ValueError("expected exactly one SELECT statement")
    timer = threading.Timer(seconds, con.interrupt)
    timer.start()
    try:
        return con.execute(sql).fetchmany(1000)
    finally:
        timer.cancel()


def describe_tables(con):
    """What the AI gets to see: the CREATE TABLE code and 3 rows of each table."""
    parts = [(HERE / "schema.sql").read_text(encoding="utf-8")]
    for table in TABLES:
        result = con.execute(f"SELECT * FROM {table} ORDER BY ALL LIMIT 3")
        parts.append(f"First rows of {table}: " + ", ".join(c[0] for c in result.description))
        parts += [" | ".join(str(v) for v in row) for row in result.fetchall()]
    return "\n".join(parts)
