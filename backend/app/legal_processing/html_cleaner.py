"""
HTML Cleaner Utilities for Legal Document Scraping

Removes navigation noise, headers, footers while preserving legal formatting.
"""

import re
from bs4 import BeautifulSoup, NavigableString, Tag
from typing import Optional


class HTMLCleaner:
    """Utilities for cleaning HTML content from legal websites."""
    
    # Common navigation/noise element selectors
    NOISE_SELECTORS = [
        'nav', 'header', 'footer', 'aside',
        '.navigation', '.nav', '.menu', '.sidebar',
        '.breadcrumb', '.footer', '.header',
        '#navigation', '#nav', '#menu', '#sidebar',
        '#breadcrumb', '#footer', '#header'
    ]
    
    @staticmethod
    def remove_navigation(soup: BeautifulSoup) -> BeautifulSoup:
        """
        Remove navigation elements from HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Cleaned BeautifulSoup object
        """
        for selector in HTMLCleaner.NOISE_SELECTORS:
            for element in soup.select(selector):
                element.decompose()
        
        return soup
    
    @staticmethod
    def remove_headers_footers(soup: BeautifulSoup) -> BeautifulSoup:
        """
        Remove page headers and footers.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Cleaned BeautifulSoup object
        """
        # Remove header tags
        for header in soup.find_all('header'):
            header.decompose()
        
        # Remove footer tags
        for footer in soup.find_all('footer'):
            footer.decompose()
        
        return soup
    
    @staticmethod
    def clean_whitespace(text: str) -> str:
        """
        Normalize whitespace while preserving paragraph structure.
        
        Args:
            text: Raw text
            
        Returns:
            Cleaned text with normalized whitespace
        """
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        
        # Replace multiple newlines with double newline (paragraph break)
        text = re.sub(r'\n\n+', '\n\n', text)
        
        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        return text.strip()
    
    @staticmethod
    def preserve_legal_formatting(text: str) -> str:
        """
        Preserve legal numbering and formatting.
        Ensures subsections like (1), (2), (a), (b) are kept intact.
        
        Args:
            text: Text content
            
        Returns:
            Text with preserved legal formatting
        """
        # Ensure space after numbered subsections: (1)text -> (1) text
        text = re.sub(r'\((\d+)\)([a-zA-Z])', r'(\1) \2', text)
        text = re.sub(r'\(([a-z])\)([a-zA-Z])', r'(\1) \2', text)
        
        # Preserve section references
        text = re.sub(r'Section(\d+)', r'Section \1', text)
        
        return text
    
    @staticmethod
    def extract_clean_text(soup: BeautifulSoup, preserve_structure: bool = True) -> str:
        """
        Extract clean text from BeautifulSoup object.
        
        Args:
            soup: BeautifulSoup object
            preserve_structure: Whether to preserve paragraph structure
            
        Returns:
            Clean text content
        """
        # Remove noise
        soup = HTMLCleaner.remove_navigation(soup)
        soup = HTMLCleaner.remove_headers_footers(soup)
        
        if preserve_structure:
            # Get text with some structure preserved
            text = soup.get_text(separator='\n', strip=True)
        else:
            # Get plain text
            text = soup.get_text(strip=True)
        
        # Clean whitespace
        text = HTMLCleaner.clean_whitespace(text)
        
        # Preserve legal formatting
        text = HTMLCleaner.preserve_legal_formatting(text)
        
        return text
    
    @staticmethod
    def remove_script_style(soup: BeautifulSoup) -> BeautifulSoup:
        """
        Remove script and style tags.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Cleaned BeautifulSoup object
        """
        for script in soup.find_all(['script', 'style']):
            script.decompose()
        
        return soup


# Convenience functions
def clean_html(html: str) -> str:
    """
    Clean HTML content (convenience function).
    
    Args:
        html: Raw HTML string
        
    Returns:
        Clean text content
    """
    soup = BeautifulSoup(html, 'html.parser')
    return HTMLCleaner.extract_clean_text(soup)


def remove_noise(soup: BeautifulSoup) -> BeautifulSoup:
    """
    Remove noise from BeautifulSoup object (convenience function).
    
    Args:
        soup: BeautifulSoup object
        
    Returns:
        Cleaned BeautifulSoup object
    """
    soup = HTMLCleaner.remove_script_style(soup)
    soup = HTMLCleaner.remove_navigation(soup)
    soup = HTMLCleaner.remove_headers_footers(soup)
    return soup
