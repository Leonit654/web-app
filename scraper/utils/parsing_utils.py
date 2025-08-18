"""Common parsing utilities for all scrapers."""
import re
import logging
from typing import List, Dict, Any, Optional, Tuple
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

logger = logging.getLogger(__name__)


class TextPatternMatcher:
    """Utility class for common text pattern matching."""
    
    @staticmethod
    def extract_character_actor_pairs(text: str) -> List[Tuple[str, str]]:
        """Extract character-actor pairs from text using various patterns."""
        patterns = [
            # "**Character** Played by Actor" (History.com format)
            r'\*\*(.+?)\*\*\s*[Pp]layed by\s+(.+?)(?=\n|\*\*|$)',
            
            # "Character Played by Actor" (generic format)
            r'^(.+?)\s*[Pp]layed by\s+(.+?)$',
            
            # "Actor as Character" (Wikipedia format)
            r'^(.+?)\s+as\s+(.+?)$',
            
            # "Character - Actor" (dash separated)
            r'^(.+?)\s*[-–—]\s*(.+?)$',
            
            # "Character (Actor)" (parentheses format)
            r'^(.+?)\s*\((.+?)\)$'
        ]
        
        pairs = []
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)
            
            for match in matches:
                if len(match) == 2:
                    char_name, actor_name = match
                    char_name = char_name.strip().replace('*', '')
                    actor_name = actor_name.strip()
                    
                    if len(char_name) > 1 and len(actor_name) > 1:
                        # For "Actor as Character" pattern, swap the order
                        if ' as ' in text.lower():
                            pairs.append((actor_name, char_name))
                        else:
                            pairs.append((char_name, actor_name))
                            
        return pairs
        
    @staticmethod
    def clean_name(name: str) -> str:
        """Clean and normalize a name."""
        if not name:
            return ""
            
        # Remove formatting characters and normalize whitespace
        cleaned = re.sub(r'[*\[\]_]', '', name)
        cleaned = ' '.join(cleaned.split())
        
        return cleaned.strip()
        
    @staticmethod
    def extract_numeric_value(text: str, field_name: str) -> Optional[int]:
        """Extract numeric values from text (e.g., age, jersey number)."""
        if not text:
            return None
            
        # Look for digits
        numbers = re.findall(r'\d+', text)
        if numbers:
            try:
                value = int(numbers[0])
                # Basic validation for common fields
                if field_name == 'age' and (value < 16 or value > 50):
                    return None
                elif field_name == 'jersey_number' and (value < 0 or value > 99):
                    return None
                return value
            except ValueError:
                pass
                
        return None


class ElementExtractor:
    """Utility class for extracting data from web elements."""
    
    @staticmethod
    def safe_get_text(element: WebElement) -> str:
        """Safely get text from an element."""
        try:
            return element.text.strip() if element else ""
        except Exception:
            return ""
            
    @staticmethod
    def safe_get_attribute(element: WebElement, attribute: str) -> Optional[str]:
        """Safely get an attribute from an element."""
        try:
            return element.get_attribute(attribute) if element else None
        except Exception:
            return None
            
    @staticmethod
    def find_element_safe(parent: WebElement, by: By, value: str) -> Optional[WebElement]:
        """Safely find an element without raising exceptions."""
        try:
            return parent.find_element(by, value)
        except NoSuchElementException:
            return None
            
    @staticmethod
    def find_elements_safe(parent: WebElement, by: By, value: str) -> List[WebElement]:
        """Safely find elements without raising exceptions."""
        try:
            return parent.find_elements(by, value)
        except Exception:
            return []
            
    @staticmethod
    def extract_table_data(table: WebElement, has_header: bool = True) -> List[Dict[str, str]]:
        """Extract data from a table element."""
        try:
            rows = ElementExtractor.find_elements_safe(table, By.TAG_NAME, "tr")
            if not rows:
                return []
                
            headers = []
            data_rows = rows
            
            if has_header and rows:
                # Extract headers
                header_cells = ElementExtractor.find_elements_safe(rows[0], By.TAG_NAME, "th")
                if not header_cells:
                    header_cells = ElementExtractor.find_elements_safe(rows[0], By.TAG_NAME, "td")
                    
                headers = [ElementExtractor.safe_get_text(cell).lower().strip() 
                          for cell in header_cells]
                data_rows = rows[1:]  # Skip header row
                
            # Extract data
            table_data = []
            for row in data_rows:
                cells = ElementExtractor.find_elements_safe(row, By.TAG_NAME, "td")
                if cells:
                    if headers:
                        # Map to headers
                        row_data = {}
                        for i, cell in enumerate(cells):
                            if i < len(headers):
                                row_data[headers[i]] = ElementExtractor.safe_get_text(cell)
                        table_data.append(row_data)
                    else:
                        # Just use numeric indices
                        row_data = {str(i): ElementExtractor.safe_get_text(cell) 
                                  for i, cell in enumerate(cells)}
                        table_data.append(row_data)
                        
            return table_data
            
        except Exception as e:
            logger.error(f"Error extracting table data: {str(e)}")
            return []
            
    @staticmethod
    def extract_image_url(element: WebElement) -> Optional[str]:
        """Extract image URL from an element or its children."""
        try:
            # Check if element itself is an image
            if element.tag_name.lower() == 'img':
                return ElementExtractor.safe_get_attribute(element, 'src')
                
            # Look for image within the element
            img = ElementExtractor.find_element_safe(element, By.TAG_NAME, "img")
            if img:
                return ElementExtractor.safe_get_attribute(img, 'src')
                
        except Exception:
            pass
            
        return None


class CharacterDataBuilder:
    """Utility class for building character data structures."""
    
    @staticmethod
    def create_character(name: str, actor: str = None, description: str = None, 
                        photo_url: str = None, source: str = None) -> Dict[str, Any]:
        """Create a standardized character dictionary."""
        # Clean the inputs
        clean_name = TextPatternMatcher.clean_name(name)
        clean_actor = TextPatternMatcher.clean_name(actor) if actor else None
        
        if not clean_name or len(clean_name) < 2:
            return None
            
        character = {
            'name': clean_name,
            'actor': clean_actor,
            'description': description or f"Character from {source}" if source else None,
            'photo_url': photo_url
        }
        
        return character
        
    @staticmethod
    def create_player(name: str, position: str = None, **kwargs) -> Dict[str, Any]:
        """Create a standardized player dictionary."""
        clean_name = TextPatternMatcher.clean_name(name)
        
        if not clean_name or len(clean_name) < 2:
            return None
            
        player = {
            'name': clean_name,
            'position': position,
            'jersey_number': kwargs.get('jersey_number'),
            'height': kwargs.get('height'),
            'weight': kwargs.get('weight'),
            'age': kwargs.get('age'),
            'college': kwargs.get('college'),
            'experience': kwargs.get('experience'),
            'photo_url': kwargs.get('photo_url'),
            'games_played': kwargs.get('games_played'),
            'games_started': kwargs.get('games_started'),
            'rushing_yards': kwargs.get('rushing_yards'),
            'rushing_attempts': kwargs.get('rushing_attempts'),
            'rushing_touchdowns': kwargs.get('rushing_touchdowns'),
            'receiving_yards': kwargs.get('receiving_yards'),
            'receptions': kwargs.get('receptions'),
            'receiving_touchdowns': kwargs.get('receiving_touchdowns'),
            'passing_yards': kwargs.get('passing_yards'),
            'pass_attempts': kwargs.get('pass_attempts'),
            'pass_completions': kwargs.get('pass_completions'),
            'passing_touchdowns': kwargs.get('passing_touchdowns'),
            'interceptions': kwargs.get('interceptions'),
            'tackles': kwargs.get('tackles'),
            'sacks': kwargs.get('sacks'),
            'interceptions_defense': kwargs.get('interceptions_defense'),
            'forced_fumbles': kwargs.get('forced_fumbles')
        }
        
        return player
