"""Centralized configuration for all scrapers."""
import os
from dataclasses import dataclass
from typing import List, Dict


@dataclass
class WebDriverConfig:
    """Configuration for WebDriver setup."""
    headless: bool = True
    window_size: str = "1920x1080"
    page_load_timeout: int = 15
    implicit_wait: int = 10
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    
    @property
    def chrome_options(self) -> List[str]:
        """Get Chrome options as a list."""
        options = [
            '--no-sandbox',
            '--disable-dev-shm-usage', 
            '--disable-gpu',
            f'--window-size={self.window_size}',
            f'--user-agent={self.user_agent}'
        ]
        
        if self.headless:
            options.append('--headless')
            
        return options


@dataclass
class ScrapingUrls:
    """URLs used by different scrapers."""
    VIKINGS_TV_CAST = "https://www.history.com/shows/vikings/cast"
    
    NORSEMEN_WIKIPEDIA = "https://en.wikipedia.org/wiki/Norsemen_(TV_series)"
    
    VIKINGS_NFL_ROSTER = "https://www.espn.com/nfl/team/roster/_/name/min/minnesota-vikings"
    VIKINGS_NFL_STATS_BASE = "https://www.espn.com/nfl/team/stats/_/name/min/minnesota-vikings"


@dataclass
class DatabaseConfig:
    """Database configuration."""
    url: str = os.getenv('DATABASE_URL', 'postgresql://valhalla_user:valhalla_pass@localhost:5432/valhalla_db')
    pool_min_connections: int = 1
    pool_max_connections: int = 20


class ScrapingConfig:
    """Main configuration class for the scraping system."""
    
    def __init__(self):
        self.webdriver = WebDriverConfig()
        self.urls = ScrapingUrls()
        self.database = DatabaseConfig()
        self.retry_attempts = 3
        self.retry_delay = 2  # seconds
        
    @classmethod
    def create_for_environment(cls, environment: str = "production"):
        """Create configuration for specific environment."""
        config = cls()
        
        if environment == "development":
            config.webdriver.headless = False
            config.webdriver.page_load_timeout = 30
            config.retry_attempts = 1
            
        elif environment == "testing":
            config.retry_attempts = 1
            config.retry_delay = 0.5
            
        return config
