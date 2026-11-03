#This is a tester to see if the DB is up and running
import os

import psycopg
import streamlit as st

st.title("HR Data Architecture")


left, right = st.columns(2)

with left: 
    st.subheader("Manager Insert")
    st.write("Add or update information.")
    st.page_link(
        "pages/1_Manager_Insert.py", 
        label="Open Manager Insert", 
        icon="✏️",
        use_container_width=True,
    )

with right: 
    st.subheader("Dashboard")
    st.write("View summaries and charts.")
    st.page_link(
        "pages/2_Dashboard.py", 
        label="Open Dashboard",
        icon="📈", 
        use_container_width=True,
    )