import streamlit as st
import requests
import pandas as pd
import time

st.header("🔴 Live Match Page")
st.info("Real-time match updates from Cricbuzz API")

# Mock live data (replace with real API)
if st.button("Refresh Live Data"):
    st.success("✅ Fetched 3 live matches")
    
st.dataframe(pd.DataFrame({
    'Match': ['IND vs AUS 1st ODI', 'ENG vs PAK T20', 'SL vs BAN Test'],
    'Status': ['India 245/4 (45 ov)', 'England 167/7 (18 ov)', 'Day 1 Stumps'],
    'Venue': ['MCG, Melbourne', 'Headingley', 'Galle']
}), use_container_width=True)
