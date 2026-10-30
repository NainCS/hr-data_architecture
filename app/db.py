import os
import psycopg
from dotenv import load_dotenv


load_dotenv()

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
