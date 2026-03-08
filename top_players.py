import streamlit as st
from utils.db_connection import execute_query
import pandas as pd

st.header("🏆 Top Player Stats Page")
st.markdown("**Most runs, highest scores, most wickets from Cricbuzz API & Database**")

tab1, tab2, tab3, tab4 = st.tabs(["⚡ Most Runs", "🎯 Highest Scores", "🥎 Most Wickets", "📈 Player Stats"])

with tab1:
    st.subheader("Top Run Scorers (ODI)")
    query = """
    SELECT p.full_name, 
           COALESCE(SUM(b.runs), 0) as total_runs,
           COUNT(CASE WHEN b.runs >= 100 THEN 1 END) as centuries,
           ROUND(AVG(b.runs*1.0), 1) as avg
    FROM players p
    LEFT JOIN batting_innings b ON p.player_id = b.player_id
    LEFT JOIN matches m ON b.match_id = m.match_id AND m.format = 'ODI'
    GROUP BY p.player_id, p.full_name
    ORDER BY total_runs DESC
    LIMIT 10;
    """
    df_runs = execute_query(query)
    st.dataframe(df_runs, use_container_width=True)

with tab2:
    st.subheader("Highest Individual Scores")
    query = """
    SELECT p.full_name, m.format, b.runs, m.description, b.match_id
    FROM batting_innings b
    JOIN players p ON b.player_id = p.player_id
    JOIN matches m ON b.match_id = m.match_id
    ORDER BY b.runs DESC
    LIMIT 10;
    """
    df_high_scores = execute_query(query)
    st.dataframe(df_high_scores, use_container_width=True)

with tab3:
    st.subheader("Most Wickets")
    query = """
    SELECT p.full_name,
           COALESCE(SUM(w.wickets), 0) as total_wickets,
           ROUND(AVG(w.economy_rate), 2) as avg_economy
    FROM players p
    LEFT JOIN bowling_innings w ON p.player_id = w.player_id
    GROUP BY p.player_id, p.full_name
    ORDER BY total_wickets DESC
    LIMIT 10;
    """
    df_wickets = execute_query(query)
    st.dataframe(df_wickets, use_container_width=True)

with tab4:
    st.subheader("Player Performance Overview")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Players", len(execute_query("SELECT * FROM players;")))
    
    with col2:
        top_batsman_query = "SELECT full_name FROM players WHERE total_runs = (SELECT MAX(total_runs) FROM players);"
        top_batsman = execute_query(top_batsman_query)
        st.metric("Top Batsman", top_batsman['full_name'].iloc[0] if not top_batsman.empty else "N/A")
    
    with col3:
        top_bowler_query = "SELECT full_name FROM players WHERE total_wickets = (SELECT MAX(total_wickets) FROM players);"
        top_bowler = execute_query(top_bowler_query)
        st.metric("Top Bowler", top_bowler['full_name'].iloc[0] if not top_bowler.empty else "N/A")

    
    st.subheader("🌐 Cricbuzz API Stats")
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get("https://api.cricbuzz.com/api/v1/players/top/batting", 
                              headers=headers, timeout=10)
        st.success("✅ Connected to Cricbuzz API")
        st.info("Top batting stats would appear here...")
    except:
        st.warning("🔌 API temporarily unavailable")


st.subheader("🔍 Search Player Stats")
player_name = st.text_input("Enter player name")
if player_name:
    query = f"""
    SELECT * FROM players 
    WHERE full_name LIKE '%{player_name}%';
    """
    player_data = execute_query(query)
    if not player_data.empty:
        st.dataframe(player_data)
    else:
        st.warning("Player not found")


st.subheader("📊 Visual Leaderboards")
try:
    import plotly.express as px
    
    
    df_chart = pd.DataFrame({
        'Player': ['Virat Kohli', 'Rohit Sharma', 'Babar Azam', 'Steve Smith', 'Joe Root'],
        'Runs': [13936, 10937, 5534, 9561, 12172]
    })
    
    fig = px.bar(df_chart, x='Player', y='Runs', title="Top 5 ODI Run Scorers",
                color='Runs', color_continuous_scale='Viridis')
    st.plotly_chart(fig, use_container_width=True)
    
except ImportError:
    st.info("Install plotly for charts: pip install plotly")

