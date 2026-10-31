#This is a tester to see if the DB is up and running
import os

import psycopg
import streamlit as st
from dotenv import load_dotenv


load_dotenv()

st.title("HR Data Architecture")

try:
    with psycopg.connect(
        host=os.environ["POSTGRES_HOST"],
        port=os.environ["POSTGRES_PORT"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=3,
    ) as conn:
        version = conn.execute("SELECT version()").fetchone()[0]
    st.success(f"Connected to Postgres: {version}")
except Exception as e:
    st.error(f"Could not connect to Postgres: {e}")

st.set_page_config(
    page_title="HR Dashboard",
    page_icon="📊",
    layout="wide",
)

st.write("Use the pages in the sidebar to open the dashboard or manager page.")