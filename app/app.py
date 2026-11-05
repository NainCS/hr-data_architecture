# Home page of the HR Data Platform
import os
from datetime import datetime
from pathlib import Path

import psycopg
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="HR Data Platform", page_icon="📊", layout="wide")

st.title("HR Data Platform")
st.write(
    "Who is working on what, for which client, and how well? "
    "Managers keep the records up to date; the dashboard answers the questions: "
    "hours per department and month, billable %, top clients by hours, "
    "average client rating, and bonus and promotion eligibility."
)

col1, col2 = st.columns(2)
col1.page_link("pages/1_Manager_Insert.py", label="Manager pages (login required)", icon="📝")
col2.page_link("pages/2_Dashboard.py", label="Dashboard", icon="📊")

st.divider()

try:
    with psycopg.connect(
        host=os.environ["POSTGRES_HOST"],
        port=os.environ["POSTGRES_PORT"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=3,
    ):
        pass
    st.caption("✅ Operational database (PostgreSQL) is online")
except Exception:
    st.caption("❌ Operational database (PostgreSQL) is offline")

warehouse = Path(__file__).resolve().parents[1] / "data" / "hr.duckdb"
if warehouse.exists():
    updated = datetime.fromtimestamp(warehouse.stat().st_mtime)
    st.caption(
        f"🗄️ Warehouse last updated: {updated:%d %b %Y, %H:%M} "
        "(refreshed by the nightly pipeline)"
    )
else:
    st.caption("🗄️ Warehouse not built yet: run the pipeline first")