"""
Selenium-based IndiaCode Scraper

Uses Selenium WebDriver to bypass anti-bot protection by using a real browser.
"""

import time
import logging
from typing import Dict, List, Optional
from bs4 import BeautifulSoup

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, WebDriverException
    HAS_SELENIUM = True
except ImportError:
    HAS_SELENIUM = False
    print("WARNING: Selenium not installed. Install with: pip install selenium")

logger = logging.getLogger(__name__)


class SeleniumActScraper:
    """Scraper using Selenium WebDriver to bypass anti-bot protection."""
    
    def __init__(
        self,
        headless: bool = True,
        timeout: int = 30,
        rate_limit_delay: float = 2.0
    ):
        """
        Initialize Selenium scraper.
        
        Args:
            headless: Run browser in headless mode
            timeout: Page load timeout in seconds
            rate_limit_delay: Delay between requests in seconds
        """
        if not HAS_SELENIUM:
            raise ImportError("Selenium is required. Install with: pip install selenium")
        
        self.timeout = timeout
        self.rate_limit_delay = rate_limit_delay
        self.driver = None
        self.headless = headless
        
        self._setup_driver()
    
    def _setup_driver(self):
        """Setup Chrome WebDriver with anti-detection options."""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless=new')
        
        # Anti-detection options
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # Exclude automation flags
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            
            # Execute CDP commands to hide webdriver
            self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
                "userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            })
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.driver.set_page_load_timeout(self.timeout)
            logger.info("Chrome WebDriver initialized successfully")
            
        except WebDriverException as e:
            logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            logger.info("Make sure Chrome and ChromeDriver are installed")
            raise
    
    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch a page using Selenium.
        
        Args:
            url: URL to fetch
            
        Returns:
            BeautifulSoup object or None if fetch failed
        """
        try:
            logger.info(f"Fetching with Selenium: {url}")
            self.driver.get(url)
            
            # Wait for page to load
            time.sleep(2)  # Give page time to render
            
            # Get page source
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Rate limiting
            time.sleep(self.rate_limit_delay)
            
            logger.info(f"Successfully fetched: {url}")
            return soup
            
        except TimeoutException:
            logger.error(f"Timeout loading {url}")
            return None
        except WebDriverException as e:
            logger.error(f"WebDriver error fetching {url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching {url}: {e}")
            return None
    
    def fetch_act_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch the main Act page."""
        return self.fetch_page(url)
    
    def fetch_section_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch an individual section page."""
        return self.fetch_page(url)
    
    def detect_section_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """
        Dynamically detect all section links from the Act page.
        Handles pagination by clicking through all pages.
        
        Args:
            soup: BeautifulSoup object of Act page (not used, we use driver directly)
            base_url: Base URL for resolving relative links
            
        Returns:
            List of dictionaries with section metadata
        """
        import re
        from urllib.parse import urljoin
        
        all_section_links = []
        page_num = 1
        
        logger.info("Starting section link detection with pagination support...")
        
        while True:
            logger.info(f"Processing page {page_num}...")
            
            # Get current page source and parse
            current_html = self.driver.page_source
            current_soup = BeautifulSoup(current_html, 'html.parser')
            
            # Extract section links from current page
            page_links = self._extract_section_links_from_page(current_soup, base_url)
            
            if page_links:
                all_section_links.extend(page_links)
                logger.info(f"Found {len(page_links)} sections on page {page_num} (total so far: {len(all_section_links)})")
            else:
                logger.warning(f"No sections found on page {page_num}")
            
            # Check if there's a Next button and if it's enabled
            try:
                # Try to find Next button - common patterns
                next_button = None
                
                # Strategy 1: Look for link/button with text "Next"
                next_candidates = self.driver.find_elements(By.XPATH, 
                    "//a[contains(text(), 'Next')] | //button[contains(text(), 'Next')]")
                
                for candidate in next_candidates:
                    # Check if button is enabled (not disabled)
                    if candidate.is_enabled() and candidate.is_displayed():
                        # Check if it has disabled class or attribute
                        classes = candidate.get_attribute('class') or ''
                        disabled_attr = candidate.get_attribute('disabled')
                        if 'disabled' not in classes.lower() and not disabled_attr:
                            next_button = candidate
                            break
                
                if next_button:
                    logger.info(f"Next button found, clicking to go to page {page_num + 1}...")
                    
                    # Scroll to button
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", next_button)
                    time.sleep(0.5)
                    
                    # Click the button
                    next_button.click()
                    
                    # Wait for page to load
                    time.sleep(self.rate_limit_delay + 1)  # Extra time for page load
                    
                    page_num += 1
                else:
                    logger.info(f"No more pages found or Next button disabled. Completed pagination at page {page_num}")
                    break
                    
            except Exception as e:
                logger.info(f"Pagination ended (likely last page): {e}")
                break
        
        # Remove duplicates based on section number
        unique_links = []
        seen_sections = set()
        for link in all_section_links:
            if link['section_number'] not in seen_sections:
                unique_links.append(link)
                seen_sections.add(link['section_number'])
        
        logger.info(f"✅ Total unique sections found across {page_num} pages: {len(unique_links)}")
        return unique_links
    
    def _extract_section_links_from_page(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """
        Extract section links from a single page.
        
        Args:
            soup: BeautifulSoup object of current page
            base_url: Base URL for resolving relative links
            
        Returns:
            List of section link dictionaries
        """
        import re
        from urllib.parse import urljoin
        
        section_links = []
        
        # Strategy 1: Look for links with "section" in href or text
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            text = link.get_text(strip=True)
            
            # Check if link looks like a section link
            if any([
                'sectionno=' in href.lower(),
                'section' in href.lower(),
                re.search(r'Section\s+\d+', text, re.I),
                re.search(r'^\d+\.', text)  # Links starting with number
            ]):
                # Extract section number from text or href
                section_num = self._extract_section_number_from_link(text, href)
                
                if section_num and section_num.isdigit():  # Only numeric sections
                    full_url = urljoin(base_url, href)
                    section_links.append({
                        'section_number': section_num,
                        'url': full_url,
                        'link_text': text
                    })
        
        # Strategy 2: Look for structured tables of sections
        for table in soup.find_all('table'):
            for row in table.find_all('tr'):
                links = row.find_all('a', href=True)
                for link in links:
                    href = link.get('href', '')
                    text = link.get_text(strip=True)
                    section_num = self._extract_section_number_from_link(text, href)
                    
                    if section_num and section_num.isdigit():
                        full_url = urljoin(base_url, href)
                        # Avoid duplicates
                        if not any(s['section_number'] == section_num for s in section_links):
                            section_links.append({
                                'section_number': section_num,
                                'url': full_url,
                                'link_text': text
                            })
        
        return section_links
    
    def _extract_section_number_from_link(self, text: str, href: str) -> Optional[str]:
        """
        Extract section number from link text or href.
        
        Args:
            text: Link text
            href: Link href attribute
            
        Returns:
            Section number as string or None
        """
        import re
        
        # Try to extract from text first
        match = re.search(r'Section\s+(\d+)', text, re.I)
        if match:
            return match.group(1)
        
        # Try number at start of text
        match = re.search(r'^(\d+)\.', text)
        if match:
            return match.group(1)
        
        # Try to extract from href (sectionno parameter)
        match = re.search(r'sectionno=(\d+)', href, re.I)
        if match:
            return match.group(1)
        
        # Try to extract from href (section in path)
        match = re.search(r'section[_-]?(\d+)', href, re.I)
        if match:
            return match.group(1)
        
        # Try any number in href
        match = re.search(r'/(\d+)(?:/|$)', href)
        if match:
            return match.group(1)
        
        return None
    
    def close(self):
        """Close the browser."""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser closed")
            except Exception as e:
                logger.error(f"Error closing browser: {e}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


# Installation instructions
INSTALLATION_INSTRUCTIONS = """
To use the Selenium scraper, install the required dependencies:

1. Install Selenium:
   pip install selenium

2. Install ChromeDriver:
   - Download from: https://chromedriver.chromium.org/
   - Or use webdriver-manager: pip install webdriver-manager
   
3. Alternative: Use webdriver-manager for automatic driver management:
   pip install webdriver-manager
   
   Then modify the code to use:
   from webdriver_manager.chrome import ChromeDriverManager
   service = Service(ChromeDriverManager().install())
   self.driver = webdriver.Chrome(service=service, options=chrome_options)
"""
