"""
Phase 1: Data Preparation & Ingestion - IndiaCode Web Scraper

Fetches legal statutes from the official India Code website and outputs
clean section-wise JSON for downstream Vector DB + Neo4j use.

This replaces the previous PDF-based ingestion system.
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from .config import (
    DATA_DIR, ACT_URLS, REQUEST_TIMEOUT, RETRY_ATTEMPTS,
    RETRY_BACKOFF, RATE_LIMIT_DELAY, USER_AGENT
)
from .indiacode_scraper import ActScraper
from .section_parser import SectionParser
from .citation_extractor import CitationExtractor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Output file path
OUTPUT_FILE_PATH = os.path.join(DATA_DIR, "phase1_output.json")


def scrape_act_from_indiacode(
    act_url: str,
    act_code: str,
    year: str,
    full_name: str
) -> Dict[str, Any]:
    """
    Scrape an Act from IndiaCode website.
    
    Args:
        act_url: URL of the Act on IndiaCode
        act_code: Short code for the Act (e.g., "BNS")
        year: Year of the Act
        full_name: Full name of the Act
        
    Returns:
        Dictionary with Act data and sections
    """
    logger.info(f"Starting scrape for: {full_name}")
    logger.info(f"URL: {act_url}")
    
    # Initialize scraper and parser
    scraper = ActScraper(
        timeout=REQUEST_TIMEOUT,
        retry_attempts=RETRY_ATTEMPTS,
        retry_backoff=RETRY_BACKOFF,
        rate_limit_delay=RATE_LIMIT_DELAY,
        user_agent=USER_AGENT
    )
    parser = SectionParser()
    
    try:
        # Fetch main Act page
        logger.info("Fetching main Act page...")
        act_soup = scraper.fetch_act_page(act_url)
        
        if not act_soup:
            logger.error("Failed to fetch Act page")
            return {
                "act": act_code,
                "year": year,
                "full_name": full_name,
                "sections": [],
                "error": "Failed to fetch Act page"
            }
        
        # Detect section links
        logger.info("Detecting section links...")
        section_links = scraper.detect_section_links(act_soup, act_url)
        
        if not section_links:
            logger.warning("No section links detected, attempting to parse single-page Act")
            # Try to parse as single-page Act
            sections = parse_single_page_act(act_soup, act_url, parser, act_code)
        else:
            # Process each section
            logger.info(f"Found {len(section_links)} sections to process")
            sections = process_sections(section_links, scraper, parser, act_code)
        
        logger.info(f"Successfully scraped {len(sections)} sections")
        
        return {
            "act": act_code,
            "year": year,
            "full_name": full_name,
            "sections": sections
        }
        
    except Exception as e:
        logger.error(f"Error scraping Act: {e}", exc_info=True)
        return {
            "act": act_code,
            "year": year,
            "full_name": full_name,
            "sections": [],
            "error": str(e)
        }
    finally:
        scraper.close()


def process_sections(
    section_links: List[Dict],
    scraper: ActScraper,
    parser: SectionParser,
    act_code: str
) -> List[Dict[str, Any]]:
    """
    Process all sections from section links.
    
    Args:
        section_links: List of section link dictionaries
        scraper: ActScraper instance
        parser: SectionParser instance
        act_code: Act code for ID generation
        
    Returns:
        List of processed section dictionaries
    """
    sections = []
    total = len(section_links)
    
    for idx, link_info in enumerate(section_links, 1):
        section_num = link_info['section_number']
        section_url = link_info['url']
        
        logger.info(f"Processing section {section_num} ({idx}/{total})...")
        
        try:
            # Fetch section page
            section_soup = scraper.fetch_section_page(section_url)
            
            if not section_soup:
                logger.warning(f"Failed to fetch section {section_num}")
                continue
            
            # Parse section
            section_data = parser.parse_section(section_soup, section_url)
            
            # Build section object with required schema
            section = {
                "id": f"{act_code}_Sec_{section_num}",
                "section_number": section_num,
                "title": section_data.get('title', 'Untitled Section'),
                "content": section_data.get('content', ''),
                "subsections": section_data.get('subsections', {}),
                "illustrations": section_data.get('illustrations', []),
                "explanations": section_data.get('explanations', []),
                "citations": section_data.get('citations', []),
                "source_url": section_url
            }
            
            sections.append(section)
            
        except Exception as e:
            logger.error(f"Error processing section {section_num}: {e}")
            continue
    
    return sections


def parse_single_page_act(
    soup,
    act_url: str,
    parser: SectionParser,
    act_code: str
) -> List[Dict[str, Any]]:
    """
    Parse an Act where all sections are on a single page.
    
    Args:
        soup: BeautifulSoup object of the Act page
        act_url: URL of the Act
        parser: SectionParser instance
        act_code: Act code for ID generation
        
    Returns:
        List of section dictionaries
    """
    sections = []
    
    # Try to split content by section markers
    text = soup.get_text()
    
    # Find all section markers
    import re
    section_pattern = r'Section\s+(\d+)\.?\s*[-–—]?\s*([^\n]+)'
    matches = list(re.finditer(section_pattern, text, re.I))
    
    logger.info(f"Found {len(matches)} sections in single-page Act")
    
    for i, match in enumerate(matches):
        section_num = match.group(1)
        section_title = match.group(2).strip()
        
        # Extract content between this section and next
        start_pos = match.end()
        end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        content = text[start_pos:end_pos].strip()
        
        # Parse subsections
        subsections = parser.parse_subsections(content)
        
        # Extract citations
        citation_extractor = CitationExtractor()
        citations = citation_extractor.extract_citations(content)
        
        section = {
            "id": f"{act_code}_Sec_{section_num}",
            "section_number": section_num,
            "title": section_title,
            "content": content,
            "subsections": subsections,
            "illustrations": [],
            "explanations": [],
            "citations": citations,
            "source_url": act_url
        }
        
        sections.append(section)
    
    return sections


def save_output(data: Dict[str, Any], output_path: str):
    """
    Save the scraped data to JSON file.
    
    Args:
        data: Act data dictionary
        output_path: Path to output JSON file
    """
    logger.info(f"Saving output to: {output_path}")
    
    try:
        # Ensure data directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Successfully saved {len(data.get('sections', []))} sections")
        
    except Exception as e:
        logger.error(f"Error saving output: {e}")
        raise


def main(act_key: str = "BNS_2023"):
    """
    Main function to run the scraper.
    
    Args:
        act_key: Key from ACT_URLS config (default: "BNS_2023")
    """
    print("=" * 60)
    print("PHASE 1: Data Preparation & Ingestion (IndiaCode Scraper)")
    print("=" * 60)
    
    # Get Act configuration
    if act_key not in ACT_URLS:
        logger.error(f"Unknown Act key: {act_key}")
        logger.info(f"Available Acts: {', '.join(ACT_URLS.keys())}")
        return
    
    act_config = ACT_URLS[act_key]
    
    # Scrape the Act
    result = scrape_act_from_indiacode(
        act_url=act_config['url'],
        act_code=act_config['act_code'],
        year=act_config['year'],
        full_name=act_config['full_name']
    )
    
    # Check for errors
    if 'error' in result:
        logger.error(f"Scraping failed: {result['error']}")
        print(f"\n❌ Scraping failed: {result['error']}")
        return
    
    # Save output
    save_output(result, OUTPUT_FILE_PATH)
    
    print("=" * 60)
    print(f"✅ Phase 1 Complete!")
    print(f"   Act: {result['full_name']}")
    print(f"   Sections scraped: {len(result['sections'])}")
    print(f"   Output: {OUTPUT_FILE_PATH}")
    print("=" * 60)


if __name__ == "__main__":
    import sys
    
    # Allow specifying Act via command line
    act_key = sys.argv[1] if len(sys.argv) > 1 else "BNS_2023"
    main(act_key)
