from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class CharacterBase(BaseModel):
    name: str
    actor: Optional[str] = None
    description: Optional[str] = None
    photo_url: Optional[str] = None
    source: str

class CharacterCreate(CharacterBase):
    pass

class CharacterUpdate(BaseModel):
    name: Optional[str] = None
    actor: Optional[str] = None
    description: Optional[str] = None
    photo_url: Optional[str] = None

class Character(CharacterBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class PlayerBase(BaseModel):
    name: str
    position: Optional[str] = None
    jersey_number: Optional[int] = None
    height: Optional[str] = None
    weight: Optional[str] = None
    age: Optional[int] = None
    college: Optional[str] = None
    experience: Optional[str] = None
    photo_url: Optional[str] = None
    
    games_played: Optional[int] = None
    games_started: Optional[int] = None
    rushing_yards: Optional[int] = None
    rushing_attempts: Optional[int] = None
    rushing_touchdowns: Optional[int] = None
    receiving_yards: Optional[int] = None
    receptions: Optional[int] = None
    receiving_touchdowns: Optional[int] = None
    passing_yards: Optional[int] = None
    pass_attempts: Optional[int] = None
    pass_completions: Optional[int] = None
    passing_touchdowns: Optional[int] = None
    interceptions: Optional[int] = None
    tackles: Optional[int] = None
    sacks: Optional[float] = None
    interceptions_defense: Optional[int] = None
    forced_fumbles: Optional[int] = None

class PlayerCreate(PlayerBase):
    pass

class PlayerUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[str] = None
    jersey_number: Optional[int] = None
    height: Optional[str] = None
    weight: Optional[str] = None
    age: Optional[int] = None
    college: Optional[str] = None
    experience: Optional[str] = None
    photo_url: Optional[str] = None
    
    games_played: Optional[int] = None
    games_started: Optional[int] = None
    rushing_yards: Optional[int] = None
    rushing_attempts: Optional[int] = None
    rushing_touchdowns: Optional[int] = None
    receiving_yards: Optional[int] = None
    receptions: Optional[int] = None
    receiving_touchdowns: Optional[int] = None
    passing_yards: Optional[int] = None
    pass_attempts: Optional[int] = None
    pass_completions: Optional[int] = None
    passing_touchdowns: Optional[int] = None
    interceptions: Optional[int] = None
    tackles: Optional[int] = None
    sacks: Optional[float] = None
    interceptions_defense: Optional[int] = None
    forced_fumbles: Optional[int] = None

class Player(PlayerBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)