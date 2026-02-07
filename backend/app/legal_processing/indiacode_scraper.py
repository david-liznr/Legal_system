"""
IndiaCode Act Scraper

Fetches Act pages from IndiaCode website with retry logic, rate limiting,
and robust error handling.
"""

import time
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ActScraper:
    """Scraper for fetching Acts from IndiaCode website."""
    
    def __init__(
        self,
        timeout: int = 30,
        retry_attempts: int = 3,
        retry_backoff: float = 2.0,
        rate_limit_delay: float = 1.0,
        user_agent: str = "LegalAI-Scraper/1.0"
    ):
        """
        Initialize the scraper.
        
        Args:
            timeout: Request timeout in seconds
            retry_attempts: Number of retry attempts for failed requests
            retry_backoff: Exponential backoff multiplier
            rate_limit_delay: Delay between requests in seconds
            user_agent: User agent string for requests
        """
        self.timeout = timeout
        self.retry_attempts = retry_attempts
        self.retry_backoff = retry_backoff
        self.rate_limit_delay = rate_limit_delay
        self.user_agent = user_agent
        
        # Session for connection pooling
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'DNT': '1',
        })
        
        # Cache for fetched pages
        self._cache: Dict[str, BeautifulSoup] = {}
    
    def fetch_page(self, url: str, use_cache: bool = True) -> Optional[BeautifulSoup]:
        """
        Fetch a page with retry logic and rate limiting.
        
        Args:
            url: URL to fetch
            use_cache: Whether to use cached response if available
            
        Returns:
            BeautifulSoup object or None if fetch failed
        """
        # Check cache
        if use_cache and url in self._cache:
            logger.info(f"Using cached response for: {url}")
            return self._cache[url]
        
        # Retry logic
        for attempt in range(self.retry_attempts):
            try:
                logger.info(f"Fetching: {url} (attempt {attempt + 1}/{self.retry_attempts})")
                
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                
                # Parse HTML
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Cache the response
                self._cache[url] = soup
                
                # Rate limiting
                time.sleep(self.rate_limit_delay)
                
                logger.info(f"Successfully fetched: {url}")
                return soup
                
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout fetching {url}, attempt {attempt + 1}")
                if attempt < self.retry_attempts - 1:
                    wait_time = self.retry_backoff ** attempt
                    logger.info(f"Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    
            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching {url}: {e}")
                if attempt < self.retry_attempts - 1:
                    wait_time = self.retry_backoff ** attempt
                    logger.info(f"Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
        
        logger.error(f"Failed to fetch {url} after {self.retry_attempts} attempts")
        return None
    
    def fetch_act_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch the main Act page.
        
        Args:
            url: URL of the Act
            
        Returns:
            BeautifulSoup object or None
        """
        return self.fetch_page(url)
    
    def fetch_section_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch an individual section page.
        
        Args:
            url: URL of the section
            
        Returns:
            BeautifulSoup object or None
        """
        return self.fetch_page(url)
    
    def detect_section_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """
        Dynamically detect all section links from the Act page.
        
        Args:
            soup: BeautifulSoup object of Act page
            base_url: Base URL for resolving relative links
            
        Returns:
            List of dictionaries with section metadata
        """
        section_links = []
        
        # Strategy 1: Look for links with "section" in href or text
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            text = link.get_text(strip=True)
            
            # Check if link looks like a section link
            if any([
                'section' in href.lower(),
                'sec' in href.lower(),
                re.search(r'Section\s+\d+', text, re.I),
                re.search(r'^\d+\.', text)  # Links starting with number
            ]):
                # Extract section number from text or href
                section_num = self._extract_section_number_from_link(text, href)
                
                if section_num:
                    full_url = urljoin(base_url, href)
                    section_links.append({
                        'section_number': section_num,
                        'url': full_url,
                        'link_text': text
                    })
        
        # Strategy 2: Look for structured lists of sections
        for list_elem in soup.find_all(['ul', 'ol']):
            # Check if this list contains section links
            list_links = list_elem.find_all('a', href=True)
            if len(list_links) > 5:  # Likely a section list
                for link in list_links:
                    href = link.get('href', '')
                    text = link.get_text(strip=True)
                    section_num = self._extract_section_number_from_link(text, href)
                    
                    if section_num:
                        full_url = urljoin(base_url, href)
                        # Avoid duplicates
                        if not any(s['section_number'] == section_num for s in section_links):
                            section_links.append({
                                'section_number': section_num,
                                'url': full_url,
                                'link_text': text
                            })
        
        # Sort by section number
        section_links.sort(key=lambda x: int(x['section_number']) if x['section_number'].isdigit() else 0)
        
        logger.info(f"Detected {len(section_links)} section links")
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
        # Try to extract from text first
        match = re.search(r'Section\s+(\d+)', text, re.I)
        if match:
            return match.group(1)
        
        # Try number at start of text
        match = re.search(r'^(\d+)\.', text)
        if match:
            return match.group(1)
        
        # Try to extract from href
        match = re.search(r'section[_-]?(\d+)', href, re.I)
        if match:
            return match.group(1)
        
        # Try any number in href
        match = re.search(r'/(\d+)(?:/|$)', href)
        if match:
            return match.group(1)
        
        return None
    
    def is_paginated(self, soup: BeautifulSoup) -> bool:
        """
        Detect if sections are on separate pages or all on one page.
        
        Args:
            soup: BeautifulSoup object of Act page
            
        Returns:
            True if sections are paginated, False if all on one page
        """
        # Check if there are section links
        section_links = self.detect_section_links(soup, "")
        
        # If we found many links, likely paginated
        if len(section_links) > 10:
            return True
        
        # Check if the page contains full section content
        text = soup.get_text()
        section_count = len(re.findall(r'Section\s+\d+', text, re.I))
        
        # If page has many section references, likely all on one page
        if section_count > 20:
            return False
        
        return True
    
    def close(self):
        """Close the session."""
        self.session.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


import re
