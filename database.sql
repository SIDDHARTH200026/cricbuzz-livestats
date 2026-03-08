-- COMPLETE SCHEMA FOR ALL 25 QUERIES
CREATE TABLE IF NOT EXISTS players (
    player_id INTEGER PRIMARY KEY,
    full_name TEXT,
    team_country TEXT,
    playing_role TEXT,
    batting_style TEXT,
    bowling_style TEXT,
    total_runs INTEGER,
    total_wickets INTEGER,
    batting_average REAL,
    strike_rate REAL,
    bowling_average REAL,
    economy_rate REAL,
    catches INTEGER DEFAULT 0,
    stumpings INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS matches (
    match_id INTEGER PRIMARY KEY,
    description TEXT,
    team1_name TEXT,
    team2_name TEXT,
    venue_id INTEGER,
    match_date DATE,
    winner_team TEXT,
    toss_winner TEXT,
    toss_decision TEXT,
    victory_margin INTEGER,
    victory_type TEXT,
    format TEXT,
    status TEXT DEFAULT 'completed'
);

CREATE TABLE IF NOT EXISTS venues (
    venue_id INTEGER PRIMARY KEY,
    venue_name TEXT,
    city TEXT,
    country TEXT,
    capacity INTEGER
);

CREATE TABLE IF NOT EXISTS series (
    series_id INTEGER PRIMARY KEY,
    series_name TEXT,
    host_country TEXT,
    match_type TEXT,
    start_date DATE,
    total_matches INTEGER
);

CREATE TABLE IF NOT EXISTS batting_innings (
    innings_id INTEGER PRIMARY KEY,
    match_id INTEGER,
    player_id INTEGER,
    runs INTEGER,
    balls_faced INTEGER,
    strike_rate REAL,
    batting_position INTEGER,
    innings_number INTEGER,
    FOREIGN KEY(match_id) REFERENCES matches(match_id),
    FOREIGN KEY(player_id) REFERENCES players(player_id)
);

-- SAMPLE DATA
INSERT OR REPLACE INTO players VALUES 
(1,'Virat Kohli','India','Batsman','Right Hand Bat','Right arm Medium',13936,4,58.2,93.5,NULL,NULL,120,0),
(2,'Rohit Sharma','India','Batsman','Right Hand Bat','Off Break',10937,8,49.1,90.4,NULL,NULL,85,0),
(3,'Jasprit Bumrah','India','Bowler','Right Hand Bat','Right Fast',NULL,150,NULL,NULL,22.5,4.8,20,0);

INSERT OR REPLACE INTO venues VALUES 
(1,'MCG','Melbourne','Australia',100000),
(2,'Eden Gardens','Kolkata','India',66000);

INSERT OR REPLACE INTO matches VALUES 
(1,'IND vs AUS 1st ODI','India','Australia',1,'2026-03-01','India','India','Bat first',5,'wickets','ODI','completed');
