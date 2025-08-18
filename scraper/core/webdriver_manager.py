"""WebDriver management for efficient resource usage."""
import logging
from typing import Optional
from contextlib import contextmanager
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from config.scraping_config import WebDriverConfig

logger = logging.getLogger(__name__)


class WebDriverManager:
    """Manages WebDriver instances efficiently with proper resource cleanup."""
    
    def __init__(self, config: WebDriverConfig):
        self.config = config
        self._driver: Optional[webdriver.Chrome] = None
        
    def create_driver(self) -> webdriver.Chrome:
        """Create and configure a new Chrome WebDriver instance."""
        try:
            chrome_options = Options()
            
            # Apply configuration options
            for option in self.config.chrome_options:
                chrome_options.add_argument(option)
                
            driver = webdriver.Chrome(options=chrome_options)
            
            # Configure timeouts
            driver.set_page_load_timeout(self.config.page_load_timeout)
            driver.implicitly_wait(self.config.implicit_wait)
            
            logger.info("WebDriver created successfully")
            return driver
            
        except Exception as e:
            logger.error(f"Failed to create WebDriver: {str(e)}")
            raise
            
    @contextmanager
    def get_driver(self):
        """Context manager for WebDriver that ensures proper cleanup."""
        driver = None
        try:
            driver = self.create_driver()
            yield driver
        finally:
            if driver:
                try:
                    driver.quit()
                    logger.debug("WebDriver cleaned up successfully")
                except Exception as e:
                    logger.warning(f"Error cleaning up WebDriver: {str(e)}")
                    
    def wait_for_element(self, driver: webdriver.Chrome, locator: tuple, timeout: int = None) -> bool:
        """Wait for an element to be present on the page."""
        timeout = timeout or self.config.page_load_timeout
        try:
            WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            return True
        except TimeoutException:
            logger.warning(f"Element {locator} not found within {timeout} seconds")
            return False
            
    def safe_get(self, driver: webdriver.Chrome, url: str, max_retries: int = 3) -> bool:
        """Safely load a URL with retry logic."""
        for attempt in range(max_retries):
            try:
                logger.info(f"Loading URL: {url} (attempt {attempt + 1})")
                driver.get(url)
                
                # Wait for basic page load
                self.wait_for_element(driver, (By.TAG_NAME, "body"))
                return True
                
            except Exception as e:
                logger.warning(f"Failed to load {url} on attempt {attempt + 1}: {str(e)}")
                if attempt == max_retries - 1:
                    logger.error(f"Failed to load {url} after {max_retries} attempts")
                    return False
                    
        return False
