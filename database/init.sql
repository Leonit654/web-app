-- Create database schema for Valhalla application

-- Characters table (for TV series characters)
CREATE TABLE characters (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    actor VARCHAR(255),
    description TEXT,
    photo_url VARCHAR(500),
    source VARCHAR(50) NOT NULL, -- 'vikings', 'norsemen'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Players table (for NFL Vikings players)
CREATE TABLE players (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    position VARCHAR(50),
    jersey_number INTEGER,
    height VARCHAR(20),
    weight VARCHAR(20),
    age INTEGER,
    college VARCHAR(255),
    experience VARCHAR(50),
    photo_url VARCHAR(500),
    -- 2021 season stats
    games_played INTEGER,
    games_started INTEGER,
    rushing_yards INTEGER,
    rushing_attempts INTEGER,
    rushing_touchdowns INTEGER,
    receiving_yards INTEGER,
    receptions INTEGER,
    receiving_touchdowns INTEGER,
    passing_yards INTEGER,
    pass_attempts INTEGER,
    pass_completions INTEGER,
    passing_touchdowns INTEGER,
    interceptions INTEGER,
    tackles INTEGER,
    sacks DECIMAL(4,1),
    interceptions_defense INTEGER,
    forced_fumbles INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX idx_characters_source ON characters(source);
CREATE INDEX idx_characters_name ON characters(name);
CREATE INDEX idx_players_position ON players(position);
CREATE INDEX idx_players_name ON players(name);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers to automatically update updated_at
CREATE TRIGGER update_characters_updated_at 
    BEFORE UPDATE ON characters 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_players_updated_at 
    BEFORE UPDATE ON players 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();