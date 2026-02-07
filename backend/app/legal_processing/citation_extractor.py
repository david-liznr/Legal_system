"""
Citation Extractor Module for Indian Legal Documents

Detects and extracts cross-references to other sections within legal text.
Supports multiple citation patterns and section ranges.
"""

import re
from typing import List, Set


class CitationExtractor:
    """Extracts citations to other sections from legal text."""
    
    # Regex patterns for different citation formats
    PATTERNS = [
        # "Section 24", "section 105"
        r'[Ss]ection\s+(\d+)',
        # "sub-section (2) of section 45"
        r'sub-section\s*\([^)]+\)\s+of\s+[Ss]ection\s+(\d+)',
        # "sections 10 to 15", "sections 10-15"
        r'[Ss]ections\s+(\d+)\s+(?:to|-)\s+(\d+)',
        # "Section 24 or Section 25"
        r'[Ss]ection\s+(\d+)\s+or\s+[Ss]ection\s+(\d+)',
        # "as per section 67"
        r'as\s+per\s+[Ss]ection\s+(\d+)',
        # "under section 89"
        r'under\s+[Ss]ection\s+(\d+)',
        # "in section 123"
        r'in\s+[Ss]ection\s+(\d+)',
    ]
    
    @staticmethod
    def extract_citations(text: str) -> List[str]:
        """
        Extract all section citations from text.
        
        Args:
            text: Legal text content
            
        Returns:
            List of section numbers as strings (deduplicated and sorted)
        """
        citations: Set[str] = set()
        
        # Pattern 1: Simple section references
        simple_pattern = r'[Ss]ection\s+(\d+)'
        matches = re.findall(simple_pattern, text)
        citations.update(matches)
        
        # Pattern 2: Section ranges (e.g., "sections 10 to 15")
        range_pattern = r'[Ss]ections\s+(\d+)\s+(?:to|-)\s+(\d+)'
        range_matches = re.findall(range_pattern, text)
        for start, end in range_matches:
            # Expand range into individual sections
            start_num = int(start)
            end_num = int(end)
            if start_num < end_num and (end_num - start_num) < 100:  # Sanity check
                citations.update(str(i) for i in range(start_num, end_num + 1))
        
        # Pattern 3: Multiple sections with "or" (e.g., "Section 24 or Section 25")
        or_pattern = r'[Ss]ection\s+(\d+)\s+or\s+[Ss]ection\s+(\d+)'
        or_matches = re.findall(or_pattern, text)
        for sec1, sec2 in or_matches:
            citations.add(sec1)
            citations.add(sec2)
        
        # Pattern 4: Sub-section references (e.g., "sub-section (2) of section 45")
        subsec_pattern = r'sub-section\s*\([^)]+\)\s+of\s+[Ss]ection\s+(\d+)'
        subsec_matches = re.findall(subsec_pattern, text)
        citations.update(subsec_matches)
        
        # Sort and return as list
        return sorted(citations, key=lambda x: int(x))
    
    @staticmethod
    def parse_section_range(start: str, end: str) -> List[str]:
        """
        Parse a section range into individual section numbers.
        
        Args:
            start: Starting section number
            end: Ending section number
            
        Returns:
            List of section numbers in the range
        """
        try:
            start_num = int(start)
            end_num = int(end)
            
            # Sanity check: don't expand huge ranges
            if end_num - start_num > 100:
                return [start, end]
            
            return [str(i) for i in range(start_num, end_num + 1)]
        except ValueError:
            return [start, end]
    
    @staticmethod
    def normalize_citations(citations: List[str]) -> List[str]:
        """
        Deduplicate and sort citations.
        
        Args:
            citations: List of section numbers (may contain duplicates)
            
        Returns:
            Sorted, deduplicated list of section numbers
        """
        unique_citations = set(citations)
        return sorted(unique_citations, key=lambda x: int(x) if x.isdigit() else 0)


# Convenience function for quick extraction
def extract_citations(text: str) -> List[str]:
    """
    Extract citations from text (convenience function).
    
    Args:
        text: Legal text content
        
    Returns:
        List of section numbers as strings
    """
    return CitationExtractor.extract_citations(text)
