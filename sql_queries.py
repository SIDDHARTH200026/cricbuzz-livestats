import streamlit as st
from utils.db_connection import execute_query

st.header("🗄️ SQL Queries Analytics Page")
st.info("**25 Complete SQL Queries** - Beginner(1-8), Intermediate(9-16), Advanced(17-25)")


QUERIES = {
    
    "1": """-- Q1: Find all players who represent India
SELECT full_name, playing_role, batting_style, bowling_style 
FROM players 
WHERE team_country = 'India';""",
    
    "2": """-- Q2: Matches in last few days
SELECT description, team1_name, team2_name, 
       venue_name || ', ' || city AS venue, match_date
FROM matches m
JOIN venues v ON m.venue_id = v.venue_id
WHERE match_date >= date('now', '-7 days')
ORDER BY match_date DESC;""",
    
    "3": """-- Q3: Top 10 ODI run scorers
SELECT p.full_name, 
       COALESCE(SUM(b.runs), 0) as total_runs,
       ROUND(AVG(b.runs*1.0), 1) as batting_avg,
       COUNT(CASE WHEN b.runs >= 100 THEN 1 END) as centuries
FROM players p
LEFT JOIN batting_innings b ON p.player_id = b.player_id
LEFT JOIN matches m ON b.match_id = m.match_id AND m.format = 'ODI'
GROUP BY p.player_id, p.full_name
ORDER BY total_runs DESC
LIMIT 10;""",
    
    "4": """-- Q4: Venues >25k capacity
SELECT venue_name, city, country, capacity
FROM venues
WHERE capacity > 25000
ORDER BY capacity DESC
LIMIT 10;""",
    
    "5": """-- Q5: Team wins count
SELECT winner_team, COUNT(*) as total_wins
FROM matches
WHERE winner_team IS NOT NULL
GROUP BY winner_team
ORDER BY total_wins DESC;""",
    
    "6": """-- Q6: Players by role
SELECT playing_role, COUNT(*) as player_count
FROM players
GROUP BY playing_role
ORDER BY player_count DESC;""",
    
    "7": """-- Q7: Highest score by format
SELECT m.format, MAX(b.runs) as highest_score
FROM batting_innings b
JOIN matches m ON b.match_id = m.match_id
WHERE m.format IN ('Test', 'ODI', 'T20I')
GROUP BY m.format;""",
    
    "8": """-- Q8: 2024 Series
SELECT series_name, host_country, match_type, start_date, total_matches
FROM series
WHERE strftime('%Y', start_date) = '2024';""",
    
  
    "9": """-- Q9: All-rounders >1000 runs & 50 wickets
SELECT p.full_name, 
       COALESCE(SUM(b.runs), 0) as total_runs,
       COALESCE(SUM(w.wickets), 0) as total_wickets,
       m.format
FROM players p
LEFT JOIN batting_innings b ON p.player_id = b.player_id
LEFT JOIN matches m ON b.match_id = m.match_id
LEFT JOIN bowling_innings w ON p.player_id = w.player_id AND w.match_id = m.match_id
WHERE p.playing_role = 'All-rounder'
GROUP BY p.player_id, p.full_name, m.format
HAVING total_runs > 1000 AND total_wickets > 50;""",
    
    "10": """-- Q10: Last 20 completed matches
SELECT description, team1_name, team2_name, winner_team, 
       victory_margin, victory_type, v.venue_name
FROM matches m
JOIN venues v ON m.venue_id = v.venue_id
WHERE status = 'completed'
ORDER BY match_date DESC
LIMIT 20;""",
    
    "11": """-- Q11: Player performance across formats
WITH player_formats AS (
    SELECT player_id,
           SUM(CASE WHEN format='Test' THEN runs ELSE 0 END) as test_runs,
           SUM(CASE WHEN format='ODI' THEN runs ELSE 0 END) as odi_runs,
           SUM(CASE WHEN format='T20I' THEN runs ELSE 0 END) as t20i_runs,
           COUNT(DISTINCT format) as format_count
    FROM batting_innings b
    JOIN matches m ON b.match_id = m.match_id
    GROUP BY player_id
)
SELECT p.full_name, pf.test_runs, pf.odi_runs, pf.t20i_runs,
       ROUND(AVG(b.runs*1.0), 1) as overall_avg
FROM players p
JOIN player_formats pf ON p.player_id = pf.player_id
LEFT JOIN batting_innings b ON p.player_id = b.player_id
WHERE pf.format_count >= 2
GROUP BY p.player_id, p.full_name, pf.test_runs, pf.odi_runs, pf.t20i_runs;""",
    
    "12": """-- Q12: Home vs Away performance
SELECT m.winner_team,
       SUM(CASE WHEN v.country = t.team_country THEN 1 ELSE 0 END) as home_wins,
       SUM(CASE WHEN v.country != t.team_country THEN 1 ELSE 0 END) as away_wins
FROM matches m
JOIN venues v ON m.venue_id = v.venue_id
JOIN players t ON m.winner_team = t.team_country
WHERE m.winner_team IS NOT NULL
GROUP BY m.winner_team
ORDER BY (home_wins + away_wins) DESC;""",
    
    "13": """-- Q13: Batting partnerships >100 runs
WITH partnerships AS (
    SELECT match_id, innings_number, 
           LAG(batting_position) OVER (PARTITION BY match_id, innings_number ORDER BY batting_position) as prev_position,
           LAG(full_name) OVER (PARTITION BY match_id, innings_number ORDER BY batting_position) as prev_player,
           full_name, runs, batting_position
    FROM batting_innings b
    JOIN players p ON b.player_id = p.player_id
)
SELECT prev_player || ' & ' || full_name as partnership,
       SUM(runs + prev_runs) as partnership_runs,
       COUNT(*) as occurrences
FROM (
    SELECT p1.full_name as prev_player, p2.full_name as full_name,
           bi1.runs as prev_runs, bi2.runs as runs,
           bi2.innings_number
    FROM batting_innings bi1
    JOIN batting_innings bi2 ON bi1.match_id = bi2.match_id 
        AND bi1.innings_number = bi2.innings_number 
        AND bi1.batting_position + 1 = bi2.batting_position
    JOIN players p1 ON bi1.player_id = p1.player_id
    JOIN players p2 ON bi2.player_id = p2.player_id
) p
GROUP BY prev_player, full_name, innings_number
HAVING SUM(runs + prev_runs) >= 100;""",
    
    "14": """-- Q14: Bowling performance by venue
SELECT p.full_name, v.venue_name,
       COUNT(*) as matches_played,
       ROUND(AVG(w.economy_rate), 2) as avg_economy,
       SUM(w.wickets) as total_wickets
FROM bowling_innings w
JOIN players p ON w.player_id = p.player_id
JOIN matches m ON w.match_id = m.match_id
JOIN venues v ON m.venue_id = v.venue_id
GROUP BY p.player_id, p.full_name, v.venue_id, v.venue_name
HAVING COUNT(*) >= 3 AND AVG(w.overs) >= 4
ORDER BY v.venue_name, avg_economy;""",
    
    "15": """-- Q15: Performance in close matches
WITH close_matches AS (
    SELECT match_id
    FROM matches
    WHERE (victory_type = 'runs' AND victory_margin < 50)
       OR (victory_type = 'wickets' AND victory_margin < 5)
)
SELECT p.full_name,
       COUNT(*) as close_matches_played,
       ROUND(AVG(b.runs*1.0), 1) as avg_in_close_matches,
       SUM(CASE WHEN m.winner_team = p.team_country THEN 1 ELSE 0 END) as team_wins
FROM batting_innings b
JOIN players p ON b.player_id = p.player_id
JOIN matches m ON b.match_id = m.match_id
JOIN close_matches cm ON b.match_id = cm.match_id
GROUP BY p.player_id, p.full_name
ORDER BY avg_in_close_matches DESC;""",
    
    "16": """-- Q16: Yearly batting performance since 2020
SELECT p.full_name, 
       strftime('%Y', m.match_date) as year,
       COUNT(*) as matches,
       ROUND(AVG(b.runs*1.0), 1) as avg_runs_per_match,
       ROUND(AVG(b.strike_rate), 1) as avg_strike_rate
FROM batting_innings b
JOIN players p ON b.player_id = p.player_id
JOIN matches m ON b.match_id = m.match_id
WHERE m.match_date >= '2020-01-01'
GROUP BY p.player_id, p.full_name, year
HAVING COUNT(*) >= 5
ORDER BY p.full_name, year;""",
    
    
    "17": """-- Q17: Toss win advantage
SELECT toss_decision,
       COUNT(*) as total_toss_wins,
       ROUND(AVG(CASE WHEN toss_winner = winner_team THEN 1.0 ELSE 0 END)*100, 2) as win_percentage
FROM matches
WHERE toss_winner IS NOT NULL
GROUP BY toss_decision
ORDER BY win_percentage DESC;""",
    
    "18": """-- Q18: Most economical bowlers (ODI+T20)
SELECT p.full_name,
       COUNT(DISTINCT w.match_id) as matches,
       ROUND(AVG(w.economy_rate), 2) as economy_rate,
       SUM(w.wickets) as total_wickets
FROM bowling_innings w
JOIN players p ON w.player_id = p.player_id
JOIN matches m ON w.match_id = m.match_id
WHERE m.format IN ('ODI', 'T20I')
  AND AVG(w.overs) >= 2
GROUP BY p.player_id, p.full_name
HAVING COUNT(DISTINCT w.match_id) >= 10
ORDER BY economy_rate ASC
LIMIT 10;""",
    
    "19": """-- Q19: Most consistent batsmen
SELECT p.full_name,
       COUNT(*) as innings,
       ROUND(AVG(b.runs*1.0), 1) as avg_runs,
       ROUND(STDDEV(b.runs), 1) as std_dev_runs
FROM batting_innings b
JOIN players p ON b.player_id = p.player_id
JOIN matches m ON b.match_id = m.match_id
WHERE b.balls_faced >= 10 AND m.match_date >= '2022-01-01'
GROUP BY p.player_id, p.full_name
HAVING COUNT(*) >= 10
ORDER BY std_dev_runs ASC;""",
    
    "20": """-- Q20: Matches & avg by format
SELECT p.full_name,
       COUNT(CASE WHEN m.format = 'Test' THEN 1 END) as test_matches,
       COUNT(CASE WHEN m.format = 'ODI' THEN 1 END) as odi_matches,
       COUNT(CASE WHEN m.format = 'T20I' THEN 1 END) as t20i_matches,
       ROUND(AVG(CASE WHEN m.format = 'Test' THEN b.runs*1.0 END), 1) as test_avg,
       ROUND(AVG(CASE WHEN m.format = 'ODI' THEN b.runs*1.0 END), 1) as odi_avg,
       ROUND(AVG(CASE WHEN m.format = 'T20I' THEN b.runs*1.0 END), 1) as t20i_avg
FROM players p
JOIN batting_innings b ON p.player_id = b.player_id
JOIN matches m ON b.match_id = m.match_id
GROUP BY p.player_id, p.full_name
HAVING COUNT(*) >= 20
ORDER BY (test_matches + odi_matches + t20i_matches) DESC;""",
    
    "21": """-- Q21: Comprehensive performance ranking
SELECT p.full_name, m.format,
       ROUND(
         (COALESCE(SUM(b.runs),0)*0.01 + 
          COALESCE(AVG(b.runs),0)*0.5 + 
          COALESCE(AVG(b.strike_rate),0)*0.3) +
         (COALESCE(SUM(w.wickets),0)*2 + 
          (50.0 / NULLIF(AVG(w.bowling_average),0))*0.5 + 
          (6 - COALESCE(AVG(w.economy_rate),6))*2) +
         COALESCE(SUM(p.catches),0) + COALESCE(SUM(p.stumpings),0),
       2) as total_score
FROM players p
LEFT JOIN batting_innings b ON p.player_id = b.player_id
LEFT JOIN bowling_innings w ON p.player_id = w.player_id
LEFT JOIN matches m ON b.match_id = m.match_id
GROUP BY p.player_id, p.full_name, m.format
ORDER BY total_score DESC
LIMIT 10;""",
    
    "22": """-- Q22: Head-to-head team analysis (last 3 years)
WITH head_to_head AS (
    SELECT team1_name, team2_name, winner_team,
           COUNT(*) as matches_played,
           SUM(CASE WHEN team1_name = winner_team THEN 1 ELSE 0 END) as team1_wins,
           SUM(CASE WHEN team2_name = winner_team THEN 1 ELSE 0 END) as team2_wins
    FROM matches
    WHERE match_date >= date('now', '-3 years')
    GROUP BY team1_name, team2_name
    HAVING COUNT(*) >= 5
)
SELECT team1_name, team2_name, matches_played,
       team1_wins, team2_wins,
       ROUND((team1_wins*1.0/(team1_wins+team2_wins))*100, 1) as team1_win_pct
FROM head_to_head
ORDER BY matches_played DESC;""",
    
    "23": """-- Q23: Recent player form (last 10 matches)
WITH recent_form AS (
    SELECT player_id, full_name,
           AVG(runs) OVER (ORDER BY match_date ROWS 10 PRECEDING) as last_10_avg,
           AVG(runs) OVER (ORDER BY match_date ROWS 5 PRECEDING) as last_5_avg,
           COUNT(CASE WHEN runs >= 50 THEN 1 END) OVER (ORDER BY match_date ROWS 10 PRECEDING) as fifties_50s,
           STDDEV(runs) OVER (ORDER BY match_date ROWS 10 PRECEDING) as consistency_score
    FROM batting_innings b
    JOIN players p ON b.player_id = p.player_id
    JOIN matches m ON b.match_id = m.match_id
    ORDER BY p.player_id, m.match_date DESC
    LIMIT 10
)
SELECT full_name,
       last_5_avg,
       last_10_avg,
       fifties_50s,
       CASE 
         WHEN last_5_avg > last_10_avg * 1.2 THEN 'Excellent Form'
         WHEN last_5_avg > last_10_avg THEN 'Good Form'
         WHEN last_5_avg > last_10_avg * 0.8 THEN 'Average Form'
         ELSE 'Poor Form'
       END as form_status
FROM recent_form;""",
    
    "24": """-- Q24: Successful batting partnerships
WITH partnerships AS (
    SELECT p1.full_name as batsman1, p2.full_name as batsman2,
           AVG(bi1.runs + bi2.runs) as avg_partnership,
           COUNT(CASE WHEN (bi1.runs + bi2.runs) >= 50 THEN 1 END) as big_partnerships,
           MAX(bi1.runs + bi2.runs) as highest_partnership,
           COUNT(*) as total_partnerships
    FROM batting_innings bi1
    JOIN batting_innings bi2 ON bi1.match_id = bi2.match_id 
        AND bi1.innings_number = bi2.innings_number 
        AND bi1.batting_position + 1 = bi2.batting_position
    JOIN players p1 ON bi1.player_id = p1.player_id
    JOIN players p2 ON bi2.player_id = p2.player_id
    GROUP BY p1.player_id, p2.player_id, p1.full_name, p2.full_name
    HAVING COUNT(*) >= 5
)
SELECT batsman1 || ' & ' || batsman2 as partnership,
       ROUND(avg_partnership, 1) as avg_runs,
       big_partnerships,
       highest_partnership,
       ROUND((big_partnerships*100.0/total_partnerships), 1) as success_rate
FROM partnerships
ORDER BY avg_partnership DESC
LIMIT 10;""",
    
    "25": """-- Q25: Time-series performance evolution
WITH quarterly_stats AS (
    SELECT p.full_name,
           strftime('%Y-%m', m.match_date) as quarter,
           AVG(b.runs) as quarterly_avg_runs,
           AVG(b.strike_rate) as quarterly_sr,
           COUNT(*) as matches_in_quarter,
           LAG(AVG(b.runs)) OVER (PARTITION BY p.player_id ORDER BY strftime('%Y-%m', m.match_date)) as prev_quarter_avg
    FROM batting_innings b
    JOIN players p ON b.player_id = p.player_id
    JOIN matches m ON b.match_id = m.match_id
    GROUP BY p.player_id, p.full_name, quarter
    HAVING COUNT(*) >= 3
),
career_trajectory AS (
    SELECT full_name,
           COUNT(*) as quarters_analyzed,
           AVG(quarterly_avg_runs) as career_avg,
           CASE 
             WHEN AVG(quarterly_avg_runs) > AVG(prev_quarter_avg)*1.1 THEN 'Career Ascending'
             WHEN AVG(quarterly_avg_runs) < AVG(prev_quarter_avg)*0.9 THEN 'Career Declining'
             ELSE 'Career Stable'
           END as trajectory
    FROM quarterly_stats
    GROUP BY full_name
    HAVING COUNT(*) >= 6
)
SELECT full_name, quarters_analyzed, career_avg, trajectory
FROM career_trajectory
ORDER BY career_avg DESC;"""
}

st.subheader("Select Query Level")
col1, col2 = st.columns(2)

with col1:
    level = st.selectbox("Level", ["Beginner (1-8)", "Intermediate (9-16)", "Advanced (17-25)"])

with col2:
    if level == "Beginner (1-8)":
        query_num = st.selectbox("Query", ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8"])
    elif level == "Intermediate (9-16)":
        query_num = st.selectbox("Query", ["Q9", "Q10", "Q11", "Q12", "Q13", "Q14", "Q15", "Q16"])
    else:
        query_num = st.selectbox("Query", ["Q17", "Q18", "Q19", "Q20", "Q21", "Q22", "Q23", "Q24", "Q25"])


if st.button("🚀 Execute Query", type="primary"):
    query_key = query_num[1:]  # Extract number (Q1 -> 1)
    if query_key in QUERIES:
        st.markdown("```sql\n" + QUERIES[query_key][:200] + "...\n```")
        
        with st.spinner("Running query..."):
            df = execute_query(QUERIES[query_key])
            
        if not df.empty:
            st.success(f"✅ Query executed successfully! Found {len(df)} rows")
            st.dataframe(df, use_container_width=True)
        else:
            st.warning("No data found for this query. Add more sample data to see results.")
    else:
        st.error("Query not implemented")


st.subheader("Query Documentation")
if query_num in QUERIES:
    query_key = query_num[1:]
    st.info(QUERIES[query_key].split('--')[1].strip() if '--' in QUERIES[query_key] else "Advanced analytics query")
