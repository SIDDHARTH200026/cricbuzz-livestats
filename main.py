import streamlit as st
import pandas as pd
from utils.db_connection import execute_query, execute_write

st.set_page_config(page_title="Cricbuzz LiveStats", layout="wide", page_icon="🏏")

# Sidebar with 5 pages EXACTLY as document
st.sidebar.title("🏏 Cricbuzz LiveStats")
page = st.sidebar.radio("Select Page", [
    "Home Page", 
    "Live Match Page", 
    "Top Player Stats Page", 
    "SQL Queries Analytics Page", 
    "CRUD Operations Page"
])

if page == "Home Page":
    st.title("🏏 Cricbuzz LiveStats")
    st.markdown("""
    ## Real-Time Cricket Insights & SQL-Based Analytics
    
    **Features:**
    1. **Live Match Page** - Real-time updates from Cricbuzz API
    2. **Top Player Stats** - Most runs, wickets, highest scores
    3. **SQL Analytics** - 25 advanced SQL queries (Beginner/Intermediate/Advanced)
    4. **CRUD Operations** - Full database management
    5. **Interactive Dashboard** - Built with Streamlit
    """)

elif page == "Live Match Page":
    exec(open("pages/live_matches.py").read())

elif page == "Top Player Stats Page":
    exec(open("pages/top_players.py").read())

elif page == "SQL Queries Analytics Page":
    exec(open("pages/sql_queries.py").read())

elif page == "CRUD Operations Page":
    exec(open("pages/crud_operations.py").read())
