from sqlalchemy import Column, Integer, String, Text, DateTime, Numeric
from sqlalchemy.sql import func
from database.database import Base

class Character(Base):
    __tablename__ = "characters"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    actor = Column(String(255))
    description = Column(Text)
    photo_url = Column(String(500))
    source = Column(String(50), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class Player(Base):
    __tablename__ = "players"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    position = Column(String(50), index=True)
    jersey_number = Column(Integer)
    height = Column(String(20))
    weight = Column(String(20))
    age = Column(Integer)
    college = Column(String(255))
    experience = Column(String(50))
    photo_url = Column(String(500))
    
    games_played = Column(Integer)
    games_started = Column(Integer)
    rushing_yards = Column(Integer)
    rushing_attempts = Column(Integer)
    rushing_touchdowns = Column(Integer)
    receiving_yards = Column(Integer)
    receptions = Column(Integer)
    receiving_touchdowns = Column(Integer)
    passing_yards = Column(Integer)
    pass_attempts = Column(Integer)
    pass_completions = Column(Integer)
    passing_touchdowns = Column(Integer)
    interceptions = Column(Integer)
    tackles = Column(Integer)
    sacks = Column(Numeric(4, 1))
    interceptions_defense = Column(Integer)
    forced_fumbles = Column(Integer)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())