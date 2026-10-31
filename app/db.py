import os
import psycopg
from pathlib import Path
import duckdb


def get_connection():
    """Connect to the PostgreSQL database."""
    return psycopg.connect(
        host=os.environ["POSTGRES_HOST"],
        port=os.environ["POSTGRES_PORT"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=3,
    )


def fetch_all(query, params=()):
    """Read records from PostgreSQL."""
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


def insert_record(query, params):
    """Insert one record into PostgreSQL."""
    with get_connection() as conn:
        conn.execute(query, params)


def update_record(query, params):
    """Update records in PostgreSQL and return the number of updated rows."""
    with get_connection() as conn:
        cursor = conn.execute(query, params)
        return cursor.rowcount

DWH_PATH = Path(__file__).resolve().parents[1] / "data" / "hr.duckdb"


def query_warehouse(sql, params=None):
    """Open a read-only connection, execute a query once, and then close the connection."""
    with duckdb.connect(str(DWH_PATH), read_only=True) as con:
        return con.execute(sql, params or []).df()