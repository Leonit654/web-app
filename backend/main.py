from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi_pagination import add_pagination, Params, Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
import os

from database.database import get_db
from models import models
from schemas import schemas

app = FastAPI(
    title="Valhalla Vikings API",
    description="API for Vikings and Norsemen characters and NFL Vikings players",
    version="1.0.0"
)

# Configure CORS for production
allowed_origins = [
    "http://localhost:3000",  # Local development
    "https://*.railway.app",  # Railway deployments
    # Add your custom domain here when you have one
]

# Add environment-specific origins
if os.getenv("RAILWAY_ENVIRONMENT") == "production":
    # Get frontend URL from environment
    frontend_url = os.getenv("FRONTEND_URL")
    if frontend_url:
        allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

add_pagination(app)

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Welcome to Valhalla Vikings API"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.get("/characters/sources")
async def get_character_sources(db: Session = Depends(get_db)):
    """Get available character sources"""
    sources = db.query(models.Character.source).distinct().all()
    return {"sources": [source[0] for source in sources]}

@app.get("/characters/", response_model=Page[schemas.Character])
async def get_characters(
    db: Session = Depends(get_db),
    source: Optional[str] = Query(None, description="Filter by source (vikings, norsemen)"),
    search: Optional[str] = Query(None, description="Search by name, actor, or description"),
    params: Params = Depends()
):
    """Get all characters with optional filtering and search"""
    query = db.query(models.Character)
    
    if source:
        query = query.filter(models.Character.source == source)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (models.Character.name.ilike(search_filter)) |
            (models.Character.actor.ilike(search_filter)) |
            (models.Character.description.ilike(search_filter))
        )
    
    return paginate(query, params)

@app.get("/characters/{character_id}", response_model=schemas.Character)
async def get_character(character_id: int, db: Session = Depends(get_db)):
    """Get a specific character by ID"""
    character = db.query(models.Character).filter(models.Character.id == character_id).first()
    
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    return character

@app.put("/characters/{character_id}", response_model=schemas.Character)
async def update_character(
    character_id: int,
    character_update: schemas.CharacterUpdate,
    db: Session = Depends(get_db)
):
    """Update a character"""
    character = db.query(models.Character).filter(models.Character.id == character_id).first()
    
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    if character_update.name is not None:
        character.name = character_update.name
    if character_update.actor is not None:
        character.actor = character_update.actor
    if character_update.description is not None:
        character.description = character_update.description
    if character_update.photo_url is not None:
        character.photo_url = character_update.photo_url
    
    db.commit()
    db.refresh(character)
    
    return character

@app.get("/players/positions")
async def get_player_positions(db: Session = Depends(get_db)):
    """Get available player positions"""
    positions = db.query(models.Player.position).filter(models.Player.position != None).distinct().all()
    return {"positions": sorted([pos[0] for pos in positions if pos[0]])}

@app.get("/players/", response_model=Page[schemas.Player])
async def get_players(
    db: Session = Depends(get_db),
    position: Optional[str] = Query(None, description="Filter by position"),
    search: Optional[str] = Query(None, description="Search by name, position, or college"),
    params: Params = Depends()
):
    """Get all NFL players with optional filtering and search"""
    query = db.query(models.Player)
    
    if position:
        query = query.filter(models.Player.position == position)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (models.Player.name.ilike(search_filter)) |
            (models.Player.position.ilike(search_filter)) |
            (models.Player.college.ilike(search_filter))
        )
    
    return paginate(query, params)

@app.get("/players/{player_id}", response_model=schemas.Player)
async def get_player(player_id: int, db: Session = Depends(get_db)):
    """Get a specific player by ID"""
    player = db.query(models.Player).filter(models.Player.id == player_id).first()
    
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    return player

@app.put("/players/{player_id}", response_model=schemas.Player)
async def update_player(
    player_id: int,
    player_update: schemas.PlayerUpdate,
    db: Session = Depends(get_db)
):
    """Update a player"""
    player = db.query(models.Player).filter(models.Player.id == player_id).first()
    
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    update_data = player_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(player, field, value)
    
    db.commit()
    db.refresh(player)
    
    return player

@app.get("/stats/summary")
async def get_statistics_summary(db: Session = Depends(get_db)):
    """Get summary statistics about the data"""
    characters_count = db.query(models.Character).count()
    vikings_characters_count = db.query(models.Character).filter(models.Character.source == "vikings").count()
    norsemen_characters_count = db.query(models.Character).filter(models.Character.source == "norsemen").count()
    players_count = db.query(models.Player).count()
    
    position_stats = db.query(models.Player.position, func.count(models.Player.id).label('count')).group_by(models.Player.position).all()
    
    return {
        "characters": {
            "total": characters_count,
            "vikings": vikings_characters_count,
            "norsemen": norsemen_characters_count
        },
        "players": {
            "total": players_count,
            "by_position": {pos: count for pos, count in position_stats if pos}
        }
    }



if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)