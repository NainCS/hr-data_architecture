import pandas as pd
from sqlalchemy import create_engine, URL, text
import os
from dotenv import load_dotenv
import duckdb
from pathlib import Path

DWH_PATH = "data/hr.duckdb"
"""
Postgres connection to extract data
"""
def get_engine():

    load_dotenv()
    url = URL.create(
        "postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ["POSTGRES_HOST"],
        port=int(os.environ["POSTGRES_PORT"]),
        database=os.environ["POSTGRES_DB"]
    )

    return create_engine(url)


"""
DuckDB connection to load data into the bronze layer - ingestion layer
"""
def connect_duckdb(path=DWH_PATH):
    Path(path).parent.mkdir(parents=True, exist_ok=True)

    connector = duckdb.connect(path)
    connector.execute("CREATE SCHEMA IF NOT EXISTS bronze")
    return connector

"""Extract table names per se"""
def get_table_names(engine):
    query = """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """
    return pd.read_sql(query, engine)["table_name"].tolist()


def bronze_exists(table, connection):
    result = connection.execute(
        f"SELECT table_name FROM information_schema.tables WHERE table_schema = 'bronze' AND table_name = '{table}'"
    ).fetchone()
    return result is not None
"""
Extract information from tables from postgres to load them into the duckdb
"""

def extract_table(table, engine, connection):

    #First run, tables dont exists copying everything into the ingestion layer
    if not bronze_exists(table, connection):
        df = pd.read_sql(f"SELECT * FROM {table}", engine)
        connection.execute(f"CREATE TABLE bronze.{table} AS SELECT * FROM df")
        print(f"{table}: {len(df)} rows copied")
        return

    incremental = connection.execute(f"SELECT MAX(updated_at) FROM bronze.{table}").fetchone()[0]

    
    df = pd.read_sql(
        text(f"SELECT * FROM {table} WHERE updated_at > :incremental"),
        engine,
        params={"incremental": incremental}
    )

    if df.empty:
        print(f"{table}: 0 new/changed rows")
        return


    connection.execute(f"INSERT INTO bronze.{table} SELECT * FROM df")
    print(f"{table}: {len(df)} new/changed rows")



def main():
    engine = get_engine()
    connection = connect_duckdb()

    tables = get_table_names(engine)
    for table in tables:
        extract_table(table, engine, connection)
    connection.close()
    print("Done, DuckDB connection closed")


if __name__ == "__main__":
    main()