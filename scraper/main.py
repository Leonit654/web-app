"""Refactored main scraper service using the new architecture."""
import os
import sys
import time
import schedule
import logging
from datetime import datetime
from typing import List

from scrapers.vikings_tv_scraper import VikingsTVScraper
from scrapers.norsemen_scraper import NorsemenScraper
from scrapers.vikings_nfl_scraper import VikingsNFLScraper
from config.scraping_config import ScrapingConfig
from core.base_scraper import BaseScraper

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class ScraperManager:
    """Manages all scrapers with improved resource management and error handling."""
    
    def __init__(self, config: ScrapingConfig = None):
        self.config = config or ScrapingConfig()
        self._scrapers: List[BaseScraper] = []
        self._initialize_scrapers()
        
    def _initialize_scrapers(self):
        """Initialize all scrapers with the same configuration."""
        try:
            # Create scrapers with shared configuration
            self._scrapers = [
                VikingsTVScraper(self.config),
                NorsemenScraper(self.config),
                VikingsNFLScraper(self.config)
            ]
            
            logger.info(f"Initialized {len(self._scrapers)} scrapers")
            
        except Exception as e:
            logger.error(f"Failed to initialize scrapers: {str(e)}")
            raise
            
    def run_all_scrapers(self):
        """Run all scrapers with improved error handling and resource management."""
        logger.info("Starting comprehensive scraping process...")
        
        successful_scrapers = 0
        total_items_scraped = 0
        
        for scraper in self._scrapers:
            try:
                scraper_name = scraper.__class__.__name__
                logger.info(f"Starting {scraper_name}...")
                
                # Use the base scraper's retry mechanism
                results = scraper.scrape_with_retry()
                
                if results:
                    total_items_scraped += len(results)
                    successful_scrapers += 1
                    logger.info(f"{scraper_name} completed successfully: {len(results)} items")
                else:
                    logger.warning(f"{scraper_name} completed with no results")
                    
            except Exception as e:
                logger.error(f"Fatal error in {scraper.__class__.__name__}: {str(e)}")
                
            finally:
                # Clean up scraper resources after each scraper
                try:
                    scraper.cleanup()
                except Exception as e:
                    logger.warning(f"Error cleaning up {scraper.__class__.__name__}: {str(e)}")
                    
        # Log summary
        logger.info(f"Scraping process completed!")
        logger.info(f"Successful scrapers: {successful_scrapers}/{len(self._scrapers)}")
        logger.info(f"Total items scraped: {total_items_scraped}")
        
        if successful_scrapers == 0:
            logger.error("No scrapers completed successfully!")
        elif successful_scrapers < len(self._scrapers):
            logger.warning(f"{len(self._scrapers) - successful_scrapers} scrapers failed")
            
    def run_specific_scraper(self, scraper_name: str):
        """Run a specific scraper by name."""
        scraper_map = {
            'vikings_tv': VikingsTVScraper,
            'norsemen': NorsemenScraper,  
            'vikings_nfl': VikingsNFLScraper
        }
        
        if scraper_name not in scraper_map:
            logger.error(f"Unknown scraper: {scraper_name}")
            logger.info(f"Available scrapers: {list(scraper_map.keys())}")
            return
            
        try:
            logger.info(f"Running specific scraper: {scraper_name}")
            scraper = scraper_map[scraper_name](self.config)
            
            results = scraper.scrape_with_retry()
            
            if results:
                logger.info(f"{scraper_name} completed: {len(results)} items")
            else:
                logger.warning(f"{scraper_name} completed with no results")
                
        except Exception as e:
            logger.error(f"Error running {scraper_name}: {str(e)}")
        finally:
            if 'scraper' in locals():
                scraper.cleanup()
                
    def get_scraper_status(self) -> dict:
        """Get status information about all scrapers."""
        status = {
            'total_scrapers': len(self._scrapers),
            'scrapers': []
        }
        
        for scraper in self._scrapers:
            scraper_info = {
                'name': scraper.__class__.__name__,
                'source': scraper.get_source_name(),
                'config_loaded': bool(scraper.config),
            }
            status['scrapers'].append(scraper_info)
            
        return status
        
    def cleanup(self):
        """Clean up all resources."""
        logger.info("Cleaning up scraper manager resources...")
        
        for scraper in self._scrapers:
            try:
                scraper.cleanup()
            except Exception as e:
                logger.warning(f"Error cleaning up {scraper.__class__.__name__}: {str(e)}")
                
        logger.info("Scraper manager cleanup completed")


def create_scraper_manager() -> ScraperManager:
    """Factory function to create scraper manager with appropriate config."""
    environment = os.getenv('SCRAPER_ENV', 'production')
    config = ScrapingConfig.create_for_environment(environment)
    
    logger.info(f"Creating scraper manager for environment: {environment}")
    return ScraperManager(config)


def main():
    """Main entry point for the scraper service."""
    logger.info("Starting Valhalla Scraper Service")
    
    # Handle command line arguments for specific scraper runs
    if len(sys.argv) > 1:
        scraper_name = sys.argv[1]
        scraper_manager = create_scraper_manager()
        
        try:
            scraper_manager.run_specific_scraper(scraper_name)
        finally:
            scraper_manager.cleanup()
        return
        
    # Normal operation - run all scrapers
    scraper_manager = create_scraper_manager()
    
    try:
        # Log initial status
        status = scraper_manager.get_scraper_status()
        logger.info(f"Scraper status: {status}")
        
        # Run scrapers immediately on startup
        scraper_manager.run_all_scrapers()
        
        # Schedule scrapers to run daily at 2 AM
        schedule.every().day.at("02:00").do(scraper_manager.run_all_scrapers)
        
        # Keep the service running
        logger.info("Scraper service is running. Scheduled to run daily at 2:00 AM")
        logger.info("Press Ctrl+C to stop the service")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
            
    except KeyboardInterrupt:
        logger.info("Scraper service stopped by user")
    except Exception as e:
        logger.error(f"Fatal error in scraper service: {str(e)}")
    finally:
        scraper_manager.cleanup()
        logger.info("Scraper service shut down")


if __name__ == "__main__":
    main()