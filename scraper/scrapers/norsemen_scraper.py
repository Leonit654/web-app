"""Refactored Norsemen TV series scraper using the new architecture."""
import logging
from typing import List, Dict, Any
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

from core.base_scraper import BaseScraper
from utils.parsing_utils import TextPatternMatcher, ElementExtractor, CharacterDataBuilder
from config.scraping_config import ScrapingConfig

logger = logging.getLogger(__name__)


class NorsemenScraper(BaseScraper):
    """Scraper for Norsemen TV series characters from Wikipedia."""
    
    def __init__(self, config: ScrapingConfig = None):
        super().__init__(config or ScrapingConfig())
        
    def get_source_name(self) -> str:
        """Return the source name for database storage."""
        return "norsemen_wikipedia"
        
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape Norsemen TV series characters from Wikipedia."""
        characters = []
        
        with self.webdriver_manager.get_driver() as driver:
            # Load Wikipedia page
            if not self.webdriver_manager.safe_get(driver, self.config.urls.NORSEMEN_WIKIPEDIA):
                logger.error("Failed to load Norsemen Wikipedia page")
                return []
                
            # Wait for content to load
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.ID, "content"))
            )
            
            # Extract from cast section
            cast_characters = self._extract_from_cast_section(driver)
            characters.extend(cast_characters)
            
            # Extract from infobox as fallback
            infobox_characters = self._extract_from_infobox(driver)
            characters.extend(infobox_characters)
            
        # Process and clean results
        characters = self._process_characters(characters)
        
        # Save results
        if characters:
            self.save_results(characters, "characters")
            
        return characters
        
    def _extract_from_cast_section(self, driver) -> List[Dict[str, Any]]:
        """Extract characters from the Cast and characters section."""
        characters = []
        
        try:
            # Find cast heading
            cast_heading = self._find_cast_heading(driver)
            if not cast_heading:
                logger.warning("Could not find Cast section heading")
                return characters
                
            logger.info(f"Found cast section")
            
            # Extract from section content
            characters.extend(self._extract_from_section_content(driver, cast_heading))
            
        except Exception as e:
            logger.error(f"Error extracting from cast section: {str(e)}")
            
        return characters
        
    def _find_cast_heading(self, driver):
        """Find the cast and characters heading."""
        try:
            headings = driver.find_elements(By.CSS_SELECTOR, "h2 .mw-headline, h3 .mw-headline")
            
            for heading in headings:
                heading_text = ElementExtractor.safe_get_text(heading).lower()
                
                # Look for cast-related headings
                if any(keyword in heading_text for keyword in ['cast', 'character']):
                    parent = ElementExtractor.find_element_safe(heading, By.XPATH, "..")
                    if parent:
                        logger.info(f"Found cast section: {heading_text}")
                        return parent
                        
        except Exception as e:
            logger.debug(f"Error finding cast heading: {str(e)}")
            
        return None
        
    def _extract_from_section_content(self, driver, heading_element) -> List[Dict[str, Any]]:
        """Extract characters from section content following the heading."""
        characters = []
        current_element = heading_element
        
        try:
            while current_element:
                current_element = driver.execute_script("return arguments[0].nextElementSibling;", current_element)
                
                if not current_element:
                    break
                    
                # Stop at next major heading
                if current_element.tag_name.lower() in ['h1', 'h2', 'h3']:
                    break
                    
                # Process different content types
                tag_name = current_element.tag_name.lower()
                
                if tag_name == 'ul':
                    characters.extend(self._extract_from_list(current_element))
                elif tag_name == 'dl':
                    characters.extend(self._extract_from_definition_list(current_element))
                elif tag_name == 'table':
                    characters.extend(self._extract_from_table(current_element))
                elif tag_name == 'p':
                    characters.extend(self._extract_from_paragraph(current_element))
                    
        except Exception as e:
            logger.error(f"Error extracting from section content: {str(e)}")
            
        return characters
        
    def _extract_from_list(self, list_element) -> List[Dict[str, Any]]:
        """Extract characters from unordered list."""
        characters = []
        
        try:
            list_items = ElementExtractor.find_elements_safe(list_element, By.TAG_NAME, "li")
            
            for li in list_items:
                character = self._extract_character_from_list_item(li)
                if character:
                    characters.append(character)
                    
        except Exception as e:
            logger.debug(f"Error extracting from list: {str(e)}")
            
        return characters
        
    def _extract_character_from_list_item(self, li_element) -> Dict[str, Any]:
        """Extract character information from a list item."""
        try:
            text = ElementExtractor.safe_get_text(li_element)
            if not text:
                return None
                
            # Look for character-actor pairs in the text
            pairs = TextPatternMatcher.extract_character_actor_pairs(text)
            
            if pairs:
                char_name, actor_name = pairs[0]  # Take first pair
                return CharacterDataBuilder.create_character(
                    name=char_name,
                    actor=actor_name,
                    description="Character from Norsemen TV series",
                    source="Norsemen TV series"
                )
                
            # If no pairs found, try to extract character name from links
            links = ElementExtractor.find_elements_safe(li_element, By.TAG_NAME, "a")
            for link in links:
                link_text = ElementExtractor.safe_get_text(link)
                href = ElementExtractor.safe_get_attribute(link, 'href')
                
                if href and '/wiki/' in href and link_text and len(link_text) < 50:
                    return CharacterDataBuilder.create_character(
                        name=link_text,
                        description="Character from Norsemen TV series",
                        source="Norsemen TV series"
                    )
                    
        except Exception as e:
            logger.debug(f"Error parsing list item: {str(e)}")
            
        return None
        
    def _extract_from_definition_list(self, dl_element) -> List[Dict[str, Any]]:
        """Extract characters from definition list."""
        characters = []
        
        try:
            dt_elements = ElementExtractor.find_elements_safe(dl_element, By.TAG_NAME, "dt")
            dd_elements = ElementExtractor.find_elements_safe(dl_element, By.TAG_NAME, "dd")
            
            for dt, dd in zip(dt_elements, dd_elements):
                character_name = ElementExtractor.safe_get_text(dt)
                description = ElementExtractor.safe_get_text(dd)
                
                if character_name and len(character_name) > 1:
                    character = CharacterDataBuilder.create_character(
                        name=character_name,
                        description=f"Character from Norsemen TV series. {description}",
                        source="Norsemen TV series"
                    )
                    if character:
                        characters.append(character)
                        
        except Exception as e:
            logger.debug(f"Error extracting from definition list: {str(e)}")
            
        return characters
        
    def _extract_from_table(self, table_element) -> List[Dict[str, Any]]:
        """Extract characters from table."""
        characters = []
        
        try:
            table_data = ElementExtractor.extract_table_data(table_element, has_header=True)
            
            for row in table_data:
                # Try to identify character and actor columns
                character_name = None
                actor_name = None
                description = ""
                
                # Look for common column patterns
                for key, value in row.items():
                    key_lower = key.lower()
                    if any(word in key_lower for word in ['character', 'role']):
                        character_name = value
                    elif any(word in key_lower for word in ['actor', 'played', 'cast']):
                        actor_name = value
                    elif any(word in key_lower for word in ['description', 'note']):
                        description = value
                        
                # Fallback: use first two columns
                if not character_name and len(row) >= 1:
                    character_name = list(row.values())[0]
                if not actor_name and len(row) >= 2:
                    actor_name = list(row.values())[1]
                    
                if character_name and len(character_name) > 1:
                    character = CharacterDataBuilder.create_character(
                        name=character_name,
                        actor=actor_name,
                        description=f"Character from Norsemen TV series. {description}".strip(),
                        source="Norsemen TV series"
                    )
                    if character:
                        characters.append(character)
                        
        except Exception as e:
            logger.debug(f"Error extracting from table: {str(e)}")
            
        return characters
        
    def _extract_from_paragraph(self, p_element) -> List[Dict[str, Any]]:
        """Extract characters from paragraph text."""
        characters = []
        
        try:
            text = ElementExtractor.safe_get_text(p_element)
            if not text:
                return characters
                
            pairs = TextPatternMatcher.extract_character_actor_pairs(text)
            
            for char_name, actor_name in pairs:
                character = CharacterDataBuilder.create_character(
                    name=char_name,
                    actor=actor_name,
                    description="Character from Norsemen TV series",
                    source="Norsemen TV series"
                )
                if character:
                    characters.append(character)
                    
        except Exception as e:
            logger.debug(f"Error extracting from paragraph: {str(e)}")
            
        return characters
        
    def _extract_from_infobox(self, driver) -> List[Dict[str, Any]]:
        """Extract characters from Wikipedia infobox as fallback."""
        characters = []
        
        try:
            infobox = ElementExtractor.find_element_safe(driver, By.CLASS_NAME, "infobox")
            if not infobox:
                return characters
                
            table_data = ElementExtractor.extract_table_data(infobox, has_header=False)
            
            for row in table_data:
                for key, value in row.items():
                    if any(keyword in key.lower() for keyword in ['starring', 'cast']):
                        # Split cast entries and create characters
                        cast_entries = [entry.strip() for entry in value.replace(',', '\n').split('\n') if entry.strip()]
                        
                        for entry in cast_entries:
                            pairs = TextPatternMatcher.extract_character_actor_pairs(entry)
                            for char_name, actor_name in pairs:
                                character = CharacterDataBuilder.create_character(
                                    name=char_name,
                                    actor=actor_name,
                                    description="Character from Norsemen TV series",
                                    source="Norsemen TV series"
                                )
                                if character:
                                    characters.append(character)
                                    
        except Exception as e:
            logger.debug(f"Error extracting from infobox: {str(e)}")
            
        return characters
        
    def _process_characters(self, characters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process and clean the extracted characters."""
        # Remove duplicates
        unique_characters = self.remove_duplicates(characters, "name")
        
        # Validate characters
        valid_characters = []
        for char in unique_characters:
            if self.validate_item(char, ["name"]):
                valid_characters.append(char)
                
        logger.info(f"Processed {len(characters)} -> {len(valid_characters)} characters")
        return valid_characters