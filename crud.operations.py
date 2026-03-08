import streamlit as st
from utils.db_connection import execute_query, execute_write
import pandas as pd

st.header("🛠️ CRUD Operations Page")
st.info("**Full Create, Read, Update, Delete operations** on Players table")

# Tabs for different CRUD operations
tab1, tab2, tab3, tab4 = st.tabs(["📥 Read", "➕ Create", "✏️ Update", "🗑️ Delete"])

with tab1:
    st.subheader("Read - View All Players")
    if st.button("🔄 Refresh Players List"):
        query = "SELECT * FROM players;"
        df = execute_query(query)
        st.dataframe(df, use_container_width=True)
        st.success(f"Found {len(df)} players")

with tab2:
    st.subheader("Create - Add New Player")
    with st.form("create_player"):
        col1, col2 = st.columns(2)
        with col1:
            full_name = st.text_input("Full Name")
            team_country = st.selectbox("Team Country", ["India", "Australia", "England", "Pakistan", "South Africa"])
            playing_role = st.selectbox("Playing Role", ["Batsman", "Bowler", "All-rounder", "Wicket-keeper"])
        with col2:
            batting_style = st.selectbox("Batting Style", ["Right Hand Bat", "Left Hand Bat"])
            bowling_style = st.selectbox("Bowling Style", ["Right arm Fast", "Right arm Medium", "Right arm Offbreak", "Left arm Fast", "Leg break", ""])
        
        col3, col4, col5 = st.columns(3)
        with col3:
            total_runs = st.number_input("Total Runs", min_value=0, value=0)
        with col4:
            total_wickets = st.number_input("Total Wickets", min_value=0, value=0)
        with col5:
            batting_average = st.number_input("Batting Average", min_value=0.0, value=0.0, step=0.1)
        
        submitted = st.form_submit_button("➕ Add Player")
        
        if submitted:
            player_id_query = "SELECT COALESCE(MAX(player_id), 0) + 1 as new_id FROM players;"
            new_id_df = execute_query(player_id_query)
            player_id = new_id_df.iloc[0]['new_id']
            
            insert_query = f"""
            INSERT INTO players (player_id, full_name, team_country, playing_role, 
                               batting_style, bowling_style, total_runs, total_wickets, batting_average)
            VALUES ({player_id}, '{full_name}', '{team_country}', '{playing_role}', 
                   '{batting_style}', '{bowling_style}', {total_runs}, {total_wickets}, {batting_average});
            """
            
            execute_write(insert_query)
            st.success(f"✅ Player '{full_name}' added successfully with ID: {player_id}")
            st.rerun()

with tab3:
    st.subheader("Update - Edit Player")
    df_players = execute_query("SELECT * FROM players LIMIT 20;")
    
    player_options = [f"{row['player_id']}: {row['full_name']}" for _, row in df_players.iterrows()]
    selected_player = st.selectbox("Select Player to Update", player_options)
    
    if selected_player:
        player_id = int(selected_player.split(':')[0])
        player_data = execute_query(f"SELECT * FROM players WHERE player_id = {player_id};").iloc[0]
        
        with st.form("update_player"):
            col1, col2 = st.columns(2)
            with col1:
                new_name = st.text_input("Full Name", value=player_data['full_name'])
                new_country = st.selectbox("Team Country", ["India", "Australia", "England", "Pakistan", "South Africa"], 
                                         index=["India", "Australia", "England", "Pakistan", "South Africa"].index(player_data['team_country']))
                new_role = st.selectbox("Playing Role", ["Batsman", "Bowler", "All-rounder", "Wicket-keeper"], 
                                      index=["Batsman", "Bowler", "All-rounder", "Wicket-keeper"].index(player_data['playing_role']))
            with col2:
                new_batting_style = st.selectbox("Batting Style", ["Right Hand Bat", "Left Hand Bat"], 
                                               index=["Right Hand Bat", "Left Hand Bat"].index(player_data['batting_style']))
                new_bowling_style = st.text_input("Bowling Style", value=player_data['bowling_style'])
            
            col3, col4, col5 = st.columns(3)
            with col3: new_runs = st.number_input("Total Runs", value=int(player_data['total_runs']))
            with col4: new_wickets = st.number_input("Total Wickets", value=int(player_data['total_wickets']))
            with col5: new_avg = st.number_input("Batting Average", value=float(player_data['batting_average']), step=0.1)
            
            update_submitted = st.form_submit_button("✏️ Update Player")
            
            if update_submitted:
                update_query = f"""
                UPDATE players SET 
                    full_name = '{new_name}',
                    team_country = '{new_country}',
                    playing_role = '{new_role}',
                    batting_style = '{new_batting_style}',
                    bowling_style = '{new_bowling_style}',
                    total_runs = {new_runs},
                    total_wickets = {new_wickets},
                    batting_average = {new_avg}
                WHERE player_id = {player_id};
                """
                execute_write(update_query)
                st.success(f"✅ Player '{new_name}' updated successfully!")
                st.rerun()

with tab4:
    st.subheader("Delete - Remove Player")
    df_players = execute_query("SELECT player_id, full_name, team_country FROM players;")
    
    if not df_players.empty:
        player_options = [f"{row['player_id']}: {row['full_name']} ({row['team_country']})" for _, row in df_players.iterrows()]
        selected_delete = st.selectbox("Select Player to Delete", player_options)
        
        if st.button("🗑️ Confirm Delete", type="primary"):
            player_id = int(selected_delete.split(':')[0])
            delete_query = f"DELETE FROM players WHERE player_id = {player_id};"
            execute_write(delete_query)
            st.error(f"🗑️ Player ID {player_id} deleted permanently!")
            st.rerun()
    else:
        st.warning("No players found in database")

# Statistics
st.subheader("📈 Database Statistics")
col1, col2, col3, col4 = st.columns(4)
total_players = len(execute_query("SELECT * FROM players;"))
total_matches = len(execute_query("SELECT * FROM matches;"))
total_venues = len(execute_query("SELECT * FROM venues;"))

col1.metric("Players", total_players)
col2.metric("Matches", total_matches)
col3.metric("Venues", total_venues)
col4.metric("Queries Executed", st.session_state.get('queries_run', 0))

# Bulk Operations
st.subheader("⚡ Bulk Operations")
col_bulk1, col_bulk2 = st.columns(2)

with col_bulk1:
    if st.button("💾 Export Players to CSV"):
        df = execute_query("SELECT * FROM players;")
        csv = df.to_csv(index=False)
        st.download_button("Download CSV", csv, "players_backup.csv", "text/csv")

with col_bulk2:
    uploaded_file = st.file_uploader("📤 Import Players CSV")
    if uploaded_file:
        df_import = pd.read_csv(uploaded_file)
        st.write("Preview:", df_import.head())
        if st.button("Import CSV"):
            for _, row in df_import.iterrows():
                insert_query = f"""
                INSERT OR REPLACE INTO players 
                (player_id, full_name, team_country, playing_role, batting_style, bowling_style, total_runs, total_wickets, batting_average)
                VALUES ({int(row['player_id'])}, '{row['full_name']}', '{row['team_country']}', '{row['playing_role']}', 
                       '{row['batting_style']}', '{row['bowling_style']}', {int(row['total_runs'])}, {int(row['total_wickets'])}, {float(row['batting_average'])});
                """
                execute_write(insert_query)
            st.success(f"✅ Imported {len(df_import)} players!")
