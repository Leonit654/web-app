"""Base scraper class with common functionality."""
import logging
import time
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

from core.webdriver_manager import WebDriverManager
from database.db_manager import DatabaseManager
from config.scraping_config import ScrapingConfig

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Abstract base class for all scrapers with common functionality."""
    
    def __init__(self, config: ScrapingConfig):
        self.config = config
        self.webdriver_manager = WebDriverManager(config.webdriver)
        self._db_manager: Optional[DatabaseManager] = None
        
    @property
    def db_manager(self) -> DatabaseManager:
        """Lazy-loaded database manager."""
        if self._db_manager is None:
            self._db_manager = DatabaseManager()
        return self._db_manager
        
    @abstractmethod
    def scrape(self) -> List[Dict[str, Any]]:
        """Main scraping method to be implemented by subclasses."""
        pass
        
    @abstractmethod
    def get_source_name(self) -> str:
        """Return the source name for database storage."""
        pass
        
    def scrape_with_retry(self) -> List[Dict[str, Any]]:
        """Scrape with retry logic and error handling."""
        for attempt in range(self.config.retry_attempts):
            try:
                logger.info(f"Starting scrape attempt {attempt + 1} for {self.__class__.__name__}")
                results = self.scrape()
                
                if results:
                    logger.info(f"Successfully scraped {len(results)} items on attempt {attempt + 1}")
                    return results
                else:
                    logger.warning(f"No results found on attempt {attempt + 1}")
                    
            except Exception as e:
                logger.error(f"Scrape attempt {attempt + 1} failed: {str(e)}")
                
                if attempt < self.config.retry_attempts - 1:
                    logger.info(f"Retrying in {self.config.retry_delay} seconds...")
                    time.sleep(self.config.retry_delay)
                else:
                    logger.error(f"All {self.config.retry_attempts} scrape attempts failed")
                    
        return []
        
    def save_results(self, results: List[Dict[str, Any]], result_type: str = "characters") -> bool:
        """Save results to database with error handling."""
        if not results:
            logger.warning("No results to save")
            return False
            
        try:
            if result_type == "characters":
                self.db_manager.save_characters(results, self.get_source_name())
            elif result_type == "players":
                self.db_manager.save_players(results)
            else:
                logger.error(f"Unknown result type: {result_type}")
                return False
                
            logger.info(f"Successfully saved {len(results)} {result_type} to database")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save {result_type} to database: {str(e)}")
            return False
            
    def cleanup(self):
        """Clean up resources."""
        if self._db_manager:
            self._db_manager.close()
            logger.info(f"Database connections closed for {self.__class__.__name__}")
            
    def remove_duplicates(self, items: List[Dict[str, Any]], key: str = "name") -> List[Dict[str, Any]]:
        """Remove duplicates from a list of dictionaries based on a key."""
        seen = set()
        unique_items = []
        
        for item in items:
            if item.get(key) and item[key] not in seen:
                seen.add(item[key])
                unique_items.append(item)
                
        removed_count = len(items) - len(unique_items)
        if removed_count > 0:
            logger.info(f"Removed {removed_count} duplicate items based on '{key}'")
            
        return unique_items
        
    def validate_item(self, item: Dict[str, Any], required_fields: List[str]) -> bool:
        """Validate that an item has required fields."""
        for field in required_fields:
            if not item.get(field):
                return False
        return True
        
    def clean_text(self, text: str) -> str:
        """Clean and normalize text data."""
        if not text:
            return ""
            
        # Remove extra whitespace and common formatting
        cleaned = text.strip()
        cleaned = ' '.join(cleaned.split())  # Remove multiple spaces
        cleaned = cleaned.replace('*', '')  # Remove asterisks
        
        return cleaned
