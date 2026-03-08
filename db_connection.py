from sqlalchemy import create_engine, text
import streamlit as st
import pandas as pd

@st.cache_resource
def get_engine():
    return create_engine("sqlite:///cricket.db")

def execute_query(query):
    engine = get_engine()
    try:
        with engine.connect() as conn:
            df = pd.read_sql_query(text(query), conn)
        return df
    except Exception as e:
        st.error(f"Query Error: {e}")
        return pd.DataFrame()

def execute_write(query):
    engine = get_engine()
    with engine.connect() as conn:
        conn.execute(text(query))
        conn.commit()
