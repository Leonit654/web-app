"""Improved database manager with better resource management and error handling."""
import os
import psycopg2
import logging
from psycopg2.extras import RealDictCursor
from psycopg2.pool import SimpleConnectionPool
from typing import List, Dict, Any, Optional
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections and operations with improved efficiency."""
    
    _instance = None
    _pool = None
    
    def __new__(cls):
        """Implement singleton pattern for shared database pool."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize database manager (only once due to singleton pattern)."""
        if self._initialized:
            return
            
        self.database_url = os.getenv(
            'DATABASE_URL', 
            'postgresql://valhalla_user:valhalla_pass@localhost:5432/valhalla_db'
        )
        self._initialize_pool()
        self._initialized = True
    
    def _initialize_pool(self):
        """Initialize connection pool with better error handling."""
        try:
            if self._pool is None:
                self._pool = SimpleConnectionPool(
                    minconn=1,
                    maxconn=20,
                    dsn=self.database_url
                )
                logger.info("Database connection pool initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database pool: {str(e)}")
            raise
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections with automatic cleanup."""
        conn = None
        try:
            if self._pool:
                conn = self._pool.getconn()
                if conn:
                    conn.autocommit = False
                    yield conn
                else:
                    raise Exception("Failed to get connection from pool")
            else:
                raise Exception("Database pool not initialized")
        except Exception as e:
            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass  
            raise e
        finally:
            if conn and self._pool:
                try:
                    self._pool.putconn(conn)
                except Exception as e:
                    logger.warning(f"Error returning connection to pool: {str(e)}")
    
    def save_characters(self, characters: List[Dict[str, Any]], source: str) -> bool:
        """Save TV series characters to database with improved error handling."""
        if not characters:
            logger.warning("No characters provided to save")
            return False
            
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    saved_count = 0
                    updated_count = 0
                    
                    for character in characters:
                        try:
                            result = self._save_single_character(cursor, character, source)
                            if result == 'inserted':
                                saved_count += 1
                            elif result == 'updated':
                                updated_count += 1
                        except Exception as e:
                            logger.warning(f"Failed to save character {character.get('name')}: {str(e)}")
                            continue
                    
                    conn.commit()
                    
                    logger.info(f"Characters saved: {saved_count} new, {updated_count} updated from {source}")
                    return saved_count + updated_count > 0
                    
        except Exception as e:
            logger.error(f"Error saving characters: {str(e)}")
            return False
    
    def _save_single_character(self, cursor, character: Dict[str, Any], source: str) -> str:
        """Save a single character, returning 'inserted', 'updated', or 'skipped'."""
        name = character.get('name')
        if not name:
            return 'skipped'
            
        cursor.execute(
            "SELECT id FROM characters WHERE name = %s AND source = %s",
            (name, source)
        )
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute("""
                UPDATE characters 
                SET actor = %s, description = %s, photo_url = %s, updated_at = CURRENT_TIMESTAMP
                WHERE name = %s AND source = %s
                RETURNING id
            """, (
                character.get('actor'),
                character.get('description'),
                character.get('photo_url'),
                name,
                source
            ))
            
            if cursor.fetchone():
                logger.debug(f"Updated character: {name}")
                return 'updated'
        else:
            cursor.execute("""
                INSERT INTO characters (name, actor, description, photo_url, source)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            """, (
                name,
                character.get('actor'),
                character.get('description'),
                character.get('photo_url'),
                source
            ))
            
            if cursor.fetchone():
                logger.debug(f"Inserted new character: {name}")
                return 'inserted'
                
        return 'skipped'
    
    def save_players(self, players: List[Dict[str, Any]]) -> bool:
        """Save NFL players to database with improved error handling."""
        if not players:
            logger.warning("No players provided to save")
            return False
            
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    saved_count = 0
                    updated_count = 0
                    
                    for player in players:
                        try:
                            result = self._save_single_player(cursor, player)
                            if result == 'inserted':
                                saved_count += 1
                            elif result == 'updated':
                                updated_count += 1
                        except Exception as e:
                            logger.warning(f"Failed to save player {player.get('name')}: {str(e)}")
                            continue
                    
                    conn.commit()
                    
                    logger.info(f"Players saved: {saved_count} new, {updated_count} updated")
                    return saved_count + updated_count > 0
                    
        except Exception as e:
            logger.error(f"Error saving players: {str(e)}")
            return False
    
    def _save_single_player(self, cursor, player: Dict[str, Any]) -> str:
        """Save a single player, returning 'inserted', 'updated', or 'skipped'."""
        name = player.get('name')
        if not name:
            return 'skipped'
            
        cursor.execute("SELECT id FROM players WHERE name = %s", (name,))
        existing = cursor.fetchone()
        
        player_fields = [
            'position', 'jersey_number', 'height', 'weight', 'age', 'college', 
            'experience', 'photo_url', 'games_played', 'games_started', 'rushing_yards',
            'rushing_attempts', 'rushing_touchdowns', 'receiving_yards', 'receptions',
            'receiving_touchdowns', 'passing_yards', 'pass_attempts', 'pass_completions',
            'passing_touchdowns', 'interceptions', 'tackles', 'sacks', 
            'interceptions_defense', 'forced_fumbles'
        ]
        
        player_values = [player.get(field) for field in player_fields]
        
        if existing:
            update_fields = [f"{field} = %s" for field in player_fields]
            update_query = f"""
                UPDATE players 
                SET {', '.join(update_fields)}, updated_at = CURRENT_TIMESTAMP
                WHERE name = %s
                RETURNING id
            """
            
            cursor.execute(update_query, player_values + [name])
            
            if cursor.fetchone():
                logger.debug(f"Updated player: {name}")
                return 'updated'
        else:
            # Insert new player
            insert_fields = ', '.join(['name'] + player_fields)
            placeholders = ', '.join(['%s'] * (len(player_fields) + 1))
            insert_query = f"""
                INSERT INTO players ({insert_fields})
                VALUES ({placeholders})
                RETURNING id
            """
            
            cursor.execute(insert_query, [name] + player_values)
            
            if cursor.fetchone():
                logger.debug(f"Inserted new player: {name}")
                return 'inserted'
                
        return 'skipped'
    
    def get_characters_by_source(self, source: str) -> List[Dict[str, Any]]:
        """Retrieve characters by source."""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute(
                        "SELECT * FROM characters WHERE source = %s ORDER BY name",
                        (source,)
                    )
                    return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error retrieving characters for source {source}: {str(e)}")
            return []
    
    def get_all_players(self) -> List[Dict[str, Any]]:
        """Retrieve all players."""
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute("SELECT * FROM players ORDER BY name")
                    return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error retrieving players: {str(e)}")
            return []
    
    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    result = cursor.fetchone()
                    return result is not None
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False
    
    def get_stats(self) -> Dict[str, int]:
        """Get database statistics."""
        stats = {'characters': 0, 'players': 0}
        
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT COUNT(*) FROM characters")
                    stats['characters'] = cursor.fetchone()[0]
                    
                    cursor.execute("SELECT COUNT(*) FROM players") 
                    stats['players'] = cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Error getting database stats: {str(e)}")
            
        return stats
    
    def close(self):
        """Close connection pool."""
        if self._pool:
            try:
                self._pool.closeall()
                self._pool = None
                logger.info("Database connection pool closed")
            except Exception as e:
                logger.error(f"Error closing database pool: {str(e)}")
    
    @classmethod
    def reset_instance(cls):
        """Reset singleton instance (mainly for testing)."""
        if cls._instance:
            if hasattr(cls._instance, '_pool') and cls._instance._pool:
                cls._instance.close()
        cls._instance = None
        cls._pool = None