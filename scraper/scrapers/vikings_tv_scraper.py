"""Refactored Vikings TV series scraper using the new architecture."""
import logging
import time
from typing import List, Dict, Any
from selenium.webdriver.common.by import By

from core.base_scraper import BaseScraper
from utils.parsing_utils import TextPatternMatcher, ElementExtractor, CharacterDataBuilder
from config.scraping_config import ScrapingConfig

logger = logging.getLogger(__name__)


class VikingsTVScraper(BaseScraper):
    """Scraper for Vikings TV series characters from History.com."""
    
    def __init__(self, config: ScrapingConfig = None):
        super().__init__(config or ScrapingConfig())
        
    def get_source_name(self) -> str:
        """Return the source name for database storage."""
        return "vikings_history"
        
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape Vikings TV series characters from History.com cast page."""
        characters = []
        
        with self.webdriver_manager.get_driver() as driver:
            if not self.webdriver_manager.safe_get(driver, self.config.urls.VIKINGS_TV_CAST):
                logger.error("Failed to load Vikings cast page")
                return []
                
            time.sleep(2)
            
            characters.extend(self._extract_from_strong_elements(driver))
            
            if len(characters) < 5:  # If first method didn't work well
                characters.extend(self._extract_from_list_items(driver))
                
            if len(characters) < 5:  # Fallback method
                characters.extend(self._extract_from_page_text(driver))
                
        characters = self._process_characters(characters)
        
        if characters:
            self.save_results(characters, "characters")
            
        return characters
        
    def _extract_from_strong_elements(self, driver) -> List[Dict[str, Any]]:
        """Extract characters using strong/bold tags method."""
        characters = []
        
        try:
            strong_elements = driver.find_elements(By.XPATH, "//strong | //b")
            
            for element in strong_elements:
                character_name = ElementExtractor.safe_get_text(element)
                if not character_name or len(character_name) < 2:
                    continue
                    
                parent = ElementExtractor.find_element_safe(element, By.XPATH, "..")
                if not parent:
                    continue
                    
                full_text = ElementExtractor.safe_get_text(parent)
                
                pairs = TextPatternMatcher.extract_character_actor_pairs(full_text)
                
                for char_name, actor_name in pairs:
                    character = CharacterDataBuilder.create_character(
                        name=char_name,
                        actor=actor_name,
                        description="Character from Vikings TV series (History Channel)",
                        source="Vikings TV series"
                    )
                    if character:
                        characters.append(character)
                        logger.debug(f"Found character: {char_name} -> {actor_name}")
                        
        except Exception as e:
            logger.debug(f"Strong elements extraction failed: {str(e)}")
            
        return characters
        
    def _extract_from_list_items(self, driver) -> List[Dict[str, Any]]:
        """Extract characters from list items."""
        characters = []
        
        try:
            list_items = driver.find_elements(By.TAG_NAME, "li")
            
            for item in list_items:
                text = ElementExtractor.safe_get_text(item)
                if "Played by" not in text:
                    continue
                    
                pairs = TextPatternMatcher.extract_character_actor_pairs(text)
                
                for char_name, actor_name in pairs:
                    character = CharacterDataBuilder.create_character(
                        name=char_name,
                        actor=actor_name,
                        description="Character from Vikings TV series (History Channel)",
                        source="Vikings TV series"
                    )
                    if character:
                        characters.append(character)
                        logger.debug(f"Found character (list method): {char_name} -> {actor_name}")
                        
        except Exception as e:
            logger.debug(f"List items extraction failed: {str(e)}")
            
        return characters
        
    def _extract_from_page_text(self, driver) -> List[Dict[str, Any]]:
        """Extract characters from entire page text as fallback."""
        characters = []
        
        try:
            body = ElementExtractor.find_element_safe(driver, By.TAG_NAME, "body")
            if not body:
                return characters
                
            page_text = ElementExtractor.safe_get_text(body)
            pairs = TextPatternMatcher.extract_character_actor_pairs(page_text)
            
            for char_name, actor_name in pairs:
                character = CharacterDataBuilder.create_character(
                    name=char_name,
                    actor=actor_name,
                    description="Character from Vikings TV series (History Channel)",
                    source="Vikings TV series"
                )
                if character:
                    characters.append(character)
                    logger.debug(f"Found character (page text method): {char_name} -> {actor_name}")
                    
        except Exception as e:
            logger.debug(f"Page text extraction failed: {str(e)}")
            
        return characters
        
    def _process_characters(self, characters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process and clean the extracted characters."""
        unique_characters = self.remove_duplicates(characters, "name")
        
        valid_characters = []
        for char in unique_characters:
            if self.validate_item(char, ["name"]):
                valid_characters.append(char)
                
        logger.info(f"Processed {len(characters)} -> {len(valid_characters)} characters")
        return valid_characters