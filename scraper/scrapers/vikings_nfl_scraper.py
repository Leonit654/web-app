"""Refactored Vikings NFL team scraper using the new architecture."""
import logging
import time
from typing import List, Dict, Any
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from core.base_scraper import BaseScraper
from utils.parsing_utils import TextPatternMatcher, ElementExtractor, CharacterDataBuilder
from config.scraping_config import ScrapingConfig

logger = logging.getLogger(__name__)


class VikingsNFLScraper(BaseScraper):
    """Scraper for Vikings NFL team roster and stats from ESPN."""
    
    def __init__(self, config: ScrapingConfig = None):
        super().__init__(config or ScrapingConfig())
        
    def get_source_name(self) -> str:
        """Return the source name for database storage."""
        return "vikings_nfl"
        
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape Vikings NFL team roster and stats."""
        players = []
        
        with self.webdriver_manager.get_driver() as driver:
            # Scrape roster data
            roster_players = self._scrape_roster(driver)
            
            # Scrape stats data
            stats_data = self._scrape_stats(driver)
            
            # Merge roster and stats
            players = self._merge_roster_and_stats(roster_players, stats_data)
            
        # Process and clean results
        players = self._process_players(players)
        
        # Save results (players, not characters)
        if players:
            self.save_results(players, "players")
            
        return players
        
    def _scrape_roster(self, driver) -> List[Dict[str, Any]]:
        """Scrape Vikings roster from ESPN."""
        players = []
        
        try:
            logger.info("Scraping Vikings roster from ESPN")
            
            # Load roster page
            if not self.webdriver_manager.safe_get(driver, self.config.urls.VIKINGS_NFL_ROSTER):
                logger.error("Failed to load Vikings roster page")
                return players
                
            # Wait for roster table
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "Table"))
            )
            
            # Find and process roster tables
            tables = driver.find_elements(By.CLASS_NAME, "Table")
            
            for table in tables:
                table_players = self._extract_players_from_roster_table(table)
                players.extend(table_players)
                
            logger.info(f"Found {len(players)} players in roster")
            
        except Exception as e:
            logger.error(f"Error scraping Vikings roster: {str(e)}")
            
        return players
        
    def _extract_players_from_roster_table(self, table) -> List[Dict[str, Any]]:
        """Extract player data from a roster table."""
        players = []
        
        try:
            table_data = ElementExtractor.extract_table_data(table, has_header=True)
            
            for row in table_data:
                player = self._create_player_from_roster_row(row, table)
                if player:
                    players.append(player)
                    logger.debug(f"Added player: {player.get('name')}")
                    
        except Exception as e:
            logger.debug(f"Error processing roster table: {str(e)}")
            
        return players
        
    def _create_player_from_roster_row(self, row_data: Dict[str, str], table) -> Dict[str, Any]:
        """Create a player dictionary from roster row data."""
        try:
            # Initialize player with all possible fields
            player = {
                'name': None,
                'position': None,
                'jersey_number': None,
                'height': None,
                'weight': None,
                'age': None,
                'college': None,
                'experience': None,
                'photo_url': None
            }
            
            # Map common ESPN roster fields
            field_mapping = {
                'name': ['name', 'player'],
                'position': ['pos', 'position'],
                'jersey_number': ['num', '#', 'number'],
                'height': ['height', 'ht'],
                'weight': ['weight', 'wt'],
                'age': ['age'],
                'college': ['college', 'school'],
                'experience': ['exp', 'experience', 'yrs']
            }
            
            # Extract data based on field mapping
            for player_field, possible_keys in field_mapping.items():
                for key in possible_keys:
                    if key in row_data and row_data[key]:
                        value = row_data[key].strip()
                        
                        if player_field in ['jersey_number', 'age']:
                            # Convert to integer for numeric fields
                            numeric_value = TextPatternMatcher.extract_numeric_value(value, player_field)
                            player[player_field] = numeric_value
                        else:
                            player[player_field] = value
                        break
                        
            # Try to extract photo URL from table row
            try:
                # Find the original table row for this data
                tbody = ElementExtractor.find_element_safe(table, By.TAG_NAME, "tbody")
                if tbody:
                    rows = ElementExtractor.find_elements_safe(tbody, By.TAG_NAME, "tr")
                    for table_row in rows:
                        cells = ElementExtractor.find_elements_safe(table_row, By.TAG_NAME, "td")
                        if cells and ElementExtractor.safe_get_text(cells[0]) == player.get('name'):
                            photo_url = ElementExtractor.extract_image_url(table_row)
                            if photo_url:
                                player['photo_url'] = photo_url
                            break
            except Exception:
                pass  # Photo extraction is optional
                
            # Validate player has minimum required data
            if player['name'] and len(player['name']) > 1:
                return player
                
        except Exception as e:
            logger.debug(f"Error creating player from row: {str(e)}")
            
        return None
        
    def _scrape_stats(self, driver) -> Dict[str, Dict[str, Any]]:
        """Scrape team stats to get player statistics."""
        stats_data = {}
        
        try:
            logger.info("Scraping Vikings team stats")
            
            # Different stat category URLs
            stat_categories = [
                ("general", f"{self.config.urls.VIKINGS_NFL_STATS_BASE}/season/2021/seasontype/2"),
                ("passing", f"{self.config.urls.VIKINGS_NFL_STATS_BASE}/season/2021/seasontype/2/category/passing"),
                ("rushing", f"{self.config.urls.VIKINGS_NFL_STATS_BASE}/season/2021/seasontype/2/category/rushing"),
                ("receiving", f"{self.config.urls.VIKINGS_NFL_STATS_BASE}/season/2021/seasontype/2/category/receiving"),
                ("defense", f"{self.config.urls.VIKINGS_NFL_STATS_BASE}/season/2021/seasontype/2/category/defense")
            ]
            
            for category, url in stat_categories:
                category_stats = self._scrape_stat_category(driver, url, category)
                
                # Merge stats into main stats data
                for player_name, stats in category_stats.items():
                    if player_name not in stats_data:
                        stats_data[player_name] = {}
                    stats_data[player_name].update(stats)
                    
            logger.info(f"Collected stats for {len(stats_data)} players")
            
        except Exception as e:
            logger.error(f"Error scraping team stats: {str(e)}")
            
        return stats_data
        
    def _scrape_stat_category(self, driver, url: str, category: str) -> Dict[str, Dict[str, Any]]:
        """Scrape a specific stat category."""
        stats = {}
        
        try:
            if not self.webdriver_manager.safe_get(driver, url):
                logger.warning(f"Failed to load stats URL: {url}")
                return stats
                
            time.sleep(2)  # Allow page to load
            
            # Find stats tables
            tables = driver.find_elements(By.CLASS_NAME, "Table")
            
            for table in tables:
                table_stats = self._extract_stats_from_table(table, category)
                stats.update(table_stats)
                
        except Exception as e:
            logger.debug(f"Error scraping {category} stats: {str(e)}")
            
        return stats
        
    def _extract_stats_from_table(self, table, category: str) -> Dict[str, Dict[str, Any]]:
        """Extract statistics from a stats table."""
        stats = {}
        
        try:
            table_data = ElementExtractor.extract_table_data(table, has_header=True)
            
            for row in table_data:
                if not row:
                    continue
                    
                # First column should be player name
                player_name = None
                player_stats = {}
                
                for key, value in row.items():
                    if not player_name:  # First non-empty value is usually player name
                        player_name = value.strip()
                        continue
                        
                    # Map stat header to our field names
                    stat_field = self._map_stat_header(key)
                    converted_value = self._convert_stat_value(value)
                    
                    if converted_value is not None:
                        player_stats[stat_field] = converted_value
                        
                if player_name and player_stats:
                    if player_name not in stats:
                        stats[player_name] = {}
                    stats[player_name].update(player_stats)
                    
        except Exception as e:
            logger.debug(f"Error extracting stats from table: {str(e)}")
            
        return stats
        
    def _map_stat_header(self, header: str) -> str:
        """Map ESPN stat headers to our database fields."""
        header = header.lower().strip()
        
        mapping = {
            'gp': 'games_played',
            'games': 'games_played',
            'gs': 'games_started',
            'rush yds': 'rushing_yards',
            'rush att': 'rushing_attempts', 
            'rush td': 'rushing_touchdowns',
            'rec yds': 'receiving_yards',
            'rec': 'receptions',
            'rec td': 'receiving_touchdowns',
            'pass yds': 'passing_yards',
            'att': 'pass_attempts',
            'cmp': 'pass_completions',
            'pass td': 'passing_touchdowns',
            'int': 'interceptions',
            'tackles': 'tackles',
            'sacks': 'sacks',
            'def int': 'interceptions_defense',
            'ff': 'forced_fumbles',
            'yds': 'yards',
            'td': 'touchdowns',
            'avg': 'average'
        }
        
        return mapping.get(header, header.replace(' ', '_'))
        
    def _convert_stat_value(self, value: str) -> Any:
        """Convert stat value to appropriate type."""
        if not value or value == '-':
            return None
            
        value = value.strip()
        
        try:
            # Try integer first
            if value.isdigit():
                return int(value)
                
            # Try float
            if '.' in value and value.replace('.', '').isdigit():
                return float(value)
                
            # Return as string for non-numeric values
            return value
            
        except ValueError:
            return value
            
    def _merge_roster_and_stats(self, roster_players: List[Dict[str, Any]], 
                               stats_data: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Merge roster and stats data."""
        merged_players = []
        
        for player in roster_players:
            player_name = player.get('name', '')
            
            # Try to find matching stats
            player_stats = stats_data.get(player_name, {})
            
            # Create merged player data using CharacterDataBuilder pattern
            merged_player = CharacterDataBuilder.create_player(
                name=player_name,
                position=player.get('position'),
                jersey_number=player.get('jersey_number'),
                height=player.get('height'),
                weight=player.get('weight'),
                age=player.get('age'),
                college=player.get('college'),
                experience=player.get('experience'),
                photo_url=player.get('photo_url'),
                **player_stats  # Add all stats
            )
            
            if merged_player:
                merged_players.append(merged_player)
                
        return merged_players
        
    def _process_players(self, players: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process and clean the extracted players."""
        # Remove duplicates
        unique_players = self.remove_duplicates(players, "name")
        
        # Validate players
        valid_players = []
        for player in unique_players:
            if self.validate_item(player, ["name"]):
                valid_players.append(player)
                
        logger.info(f"Processed {len(players)} -> {len(valid_players)} players")
        return valid_players