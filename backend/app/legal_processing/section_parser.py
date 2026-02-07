"""
Section Parser for Indian Legal Documents

Parses section content from HTML, extracting metadata, subsections,
illustrations, and explanations.
"""

import re
from bs4 import BeautifulSoup, Tag
from typing import Dict, List, Optional, Tuple
from .html_cleaner import HTMLCleaner, remove_noise
from .citation_extractor import CitationExtractor


class SectionParser:
    """Parses legal section content from HTML."""
    
    def __init__(self):
        self.cleaner = HTMLCleaner()
        self.citation_extractor = CitationExtractor()
    
    def parse_section(self, soup: BeautifulSoup, section_url: str) -> Dict:
        """
        Parse a complete section from HTML.
        
        Args:
            soup: BeautifulSoup object of section page
            section_url: URL of the section page
            
        Returns:
            Dictionary with section data
        """
        # Clean the HTML first
        soup = remove_noise(soup)
        
        # Extract components
        section_number = self.extract_section_number(soup)
        section_title = self.extract_section_title(soup)
        content = self.extract_content(soup)
        subsections = self.parse_subsections(content)
        illustrations = self.extract_illustrations(soup, content)
        explanations = self.extract_explanations(soup, content)
        citations = self.citation_extractor.extract_citations(content)
        
        return {
            "section_number": section_number,
            "title": section_title,
            "content": content,
            "subsections": subsections,
            "illustrations": illustrations,
            "explanations": explanations,
            "citations": citations,
            "source_url": section_url
        }
    
    def extract_section_number(self, soup: BeautifulSoup) -> str:
        """
        Extract section number from HTML.
        Tries multiple strategies to find the section number.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Section number as string
        """
        # Strategy 1: Look for elements with class containing 'section'
        section_elem = soup.find(class_=re.compile(r'section[-_]?number', re.I))
        if section_elem:
            text = section_elem.get_text(strip=True)
            match = re.search(r'(\d+)', text)
            if match:
                return match.group(1)
        
        # Strategy 2: Look for heading with "Section X"
        for heading in soup.find_all(['h1', 'h2', 'h3', 'h4']):
            text = heading.get_text(strip=True)
            match = re.search(r'Section\s+(\d+)', text, re.I)
            if match:
                return match.group(1)
        
        # Strategy 3: Look in the first strong/bold text
        for strong in soup.find_all(['strong', 'b']):
            text = strong.get_text(strip=True)
            match = re.search(r'Section\s+(\d+)', text, re.I)
            if match:
                return match.group(1)
        
        # Strategy 4: Look anywhere in the text
        text = soup.get_text()
        match = re.search(r'Section\s+(\d+)', text, re.I)
        if match:
            return match.group(1)
        
        return "UNKNOWN"
    
    def extract_section_title(self, soup: BeautifulSoup) -> str:
        """
        Extract section title from HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Section title as string
        """
        # Strategy 1: Look for title class
        title_elem = soup.find(class_=re.compile(r'title|heading', re.I))
        if title_elem:
            title = title_elem.get_text(strip=True)
            # Remove "Section X." prefix if present
            title = re.sub(r'^Section\s+\d+\.?\s*', '', title, flags=re.I)
            return title.strip()
        
        # Strategy 2: Look in headings
        for heading in soup.find_all(['h1', 'h2', 'h3']):
            text = heading.get_text(strip=True)
            # Check if it contains section number
            if re.search(r'Section\s+\d+', text, re.I):
                # Extract title after section number
                match = re.search(r'Section\s+\d+\.?\s*[-–—]?\s*(.+)', text, re.I)
                if match:
                    return match.group(1).strip()
        
        # Strategy 3: Look for first bold/strong text after section number
        found_section_num = False
        for elem in soup.find_all(['strong', 'b', 'h1', 'h2', 'h3']):
            text = elem.get_text(strip=True)
            if re.search(r'Section\s+\d+', text, re.I):
                found_section_num = True
                # Try to extract title from same element
                match = re.search(r'Section\s+\d+\.?\s*[-–—]?\s*(.+)', text, re.I)
                if match:
                    return match.group(1).strip()
            elif found_section_num and len(text) > 5:
                # Next significant text might be the title
                return text.strip()
        
        return "Untitled Section"
    
    def extract_content(self, soup: BeautifulSoup) -> str:
        """
        Extract full section text content.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Full section content as string
        """
        # Try to find main content area
        content_elem = soup.find(class_=re.compile(r'content|body|text|section[-_]content', re.I))
        
        if content_elem:
            text = self.cleaner.extract_clean_text(content_elem)
        else:
            # Fall back to full page text
            text = self.cleaner.extract_clean_text(soup)
        
        # Clean up the content
        text = self.clean_content(text)
        
        return text
    
    def clean_content(self, text: str) -> str:
        """
        Clean section content, removing noise while preserving legal formatting.
        
        Args:
            text: Raw section text
            
        Returns:
            Cleaned text
        """
        # Remove common noise patterns
        noise_patterns = [
            r'Print\s+Page',
            r'Download\s+PDF',
            r'Share\s+this',
            r'Back\s+to\s+top',
            r'Copyright.*?\d{4}',
            r'All\s+rights\s+reserved',
        ]
        
        for pattern in noise_patterns:
            text = re.sub(pattern, '', text, flags=re.I)
        
        # Clean whitespace
        text = self.cleaner.clean_whitespace(text)
        
        # Preserve legal formatting
        text = self.cleaner.preserve_legal_formatting(text)
        
        return text
    
    def parse_subsections(self, content: str) -> Dict[str, str]:
        """
        Parse subsections from content.
        Extracts (1), (2), (3), (a), (b), etc.
        
        Args:
            content: Section content text
            
        Returns:
            Dictionary mapping subsection markers to their content
        """
        subsections = {}
        
        # Pattern for numbered subsections: (1), (2), etc.
        numbered_pattern = r'\((\d+)\)\s*([^(]+?)(?=\(\d+\)|$)'
        numbered_matches = re.findall(numbered_pattern, content, re.DOTALL)
        
        for num, text in numbered_matches:
            key = f"({num})"
            subsections[key] = text.strip()
        
        # Pattern for lettered subsections: (a), (b), etc.
        lettered_pattern = r'\(([a-z])\)\s*([^(]+?)(?=\([a-z]\)|$)'
        lettered_matches = re.findall(lettered_pattern, content, re.DOTALL)
        
        for letter, text in lettered_matches:
            key = f"({letter})"
            # Only add if not already captured in numbered subsections
            if key not in subsections:
                subsections[key] = text.strip()
        
        return subsections
    
    def extract_illustrations(self, soup: BeautifulSoup, content: str) -> List[str]:
        """
        Extract illustrations from section.
        
        Args:
            soup: BeautifulSoup object
            content: Section content text
            
        Returns:
            List of illustrations
        """
        illustrations = []
        
        # Look for "Illustration" or "Illustrations" heading
        illustration_pattern = r'Illustrations?:?\s*\n(.+?)(?=\n\n|Explanation|Exception|$)'
        matches = re.findall(illustration_pattern, content, re.DOTALL | re.I)
        
        for match in matches:
            illustrations.append(match.strip())
        
        # Also look for HTML elements with illustration class
        for elem in soup.find_all(class_=re.compile(r'illustration', re.I)):
            text = elem.get_text(strip=True)
            if text and text not in illustrations:
                illustrations.append(text)
        
        return illustrations
    
    def extract_explanations(self, soup: BeautifulSoup, content: str) -> List[str]:
        """
        Extract explanations from section.
        
        Args:
            soup: BeautifulSoup object
            content: Section content text
            
        Returns:
            List of explanations
        """
        explanations = []
        
        # Look for "Explanation" heading
        explanation_pattern = r'Explanations?:?\s*\n(.+?)(?=\n\n|Illustration|Exception|$)'
        matches = re.findall(explanation_pattern, content, re.DOTALL | re.I)
        
        for match in matches:
            explanations.append(match.strip())
        
        # Also look for HTML elements with explanation class
        for elem in soup.find_all(class_=re.compile(r'explanation', re.I)):
            text = elem.get_text(strip=True)
            if text and text not in explanations:
                explanations.append(text)
        
        return explanations
