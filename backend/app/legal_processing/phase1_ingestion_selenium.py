"""
Alternative Phase 1 Ingestion using Selenium

This version uses Selenium WebDriver to bypass anti-bot protection.
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from .config import DATA_DIR, ACT_URLS, RATE_LIMIT_DELAY
from .section_parser import SectionParser
from .citation_extractor import CitationExtractor

# Try to import Selenium scraper
try:
    from .selenium_scraper import SeleniumActScraper, HAS_SELENIUM
except ImportError:
    HAS_SELENIUM = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Output file path
OUTPUT_FILE_PATH = os.path.join(DATA_DIR, "phase1_output.json")


def scrape_act_with_selenium(
    act_url: str,
    act_code: str,
    year: str,
    full_name: str
) -> Dict[str, Any]:
    """
    Scrape an Act using Selenium WebDriver.
    
    Args:
        act_url: URL of the Act on IndiaCode
        act_code: Short code for the Act (e.g., "BNS")
        year: Year of the Act
        full_name: Full name of the Act
        
    Returns:
        Dictionary with Act data and sections
    """
    if not HAS_SELENIUM:
        logger.error("Selenium is not installed!")
        logger.info("Install with: pip install selenium")
        logger.info("Also install ChromeDriver or use: pip install webdriver-manager")
        return {
            "act": act_code,
            "year": year,
            "full_name": full_name,
            "sections": [],
            "error": "Selenium not installed"
        }
    
    logger.info(f"Starting Selenium scrape for: {full_name}")
    logger.info(f"URL: {act_url}")
    
    # Initialize Selenium scraper and parser
    scraper = SeleniumActScraper(
        headless=True,  # Set to False to see browser
        timeout=30,
        rate_limit_delay=RATE_LIMIT_DELAY
    )
    parser = SectionParser()
    
    try:
        # Fetch main Act page
        logger.info("Fetching main Act page with Selenium...")
        act_soup = scraper.fetch_act_page(act_url)
        
        if not act_soup:
            logger.error("Failed to fetch Act page")
            return {
                "act": act_code,
                "year": year,
                "full_name": full_name,
                "sections": [],
                "error": "Failed to fetch Act page with Selenium"
            }
        
        # Detect section links
        logger.info("Detecting section links...")
        section_links = scraper.detect_section_links(act_soup, act_url)
        
        if not section_links:
            logger.warning("No section links detected, attempting to parse single-page Act")
            # Try to parse as single-page Act
            from .phase1_ingestion_new import parse_single_page_act
            sections = parse_single_page_act(act_soup, act_url, parser, act_code)
        else:
            # Process each section with incremental saving
            logger.info(f"Found {len(section_links)} sections to process")
            
            # Prepare act info for incremental saves
            act_info = {
                'act_code': act_code,
                'year': year,
                'full_name': full_name
            }
            
            sections = process_sections_selenium(
                section_links, 
                scraper, 
                parser, 
                act_code,
                OUTPUT_FILE_PATH,  # Pass output path
                act_info  # Pass act info
            )
        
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


def process_sections_selenium(
    section_links: List[Dict],
    scraper: SeleniumActScraper,
    parser: SectionParser,
    act_code: str,
    output_path: str,
    act_info: Dict[str, str]
) -> List[Dict[str, Any]]:
    """
    Process all sections using Selenium scraper with incremental saving.
    
    Args:
        section_links: List of section link dictionaries
        scraper: SeleniumActScraper instance
        parser: SectionParser instance
        act_code: Act code for ID generation
        output_path: Path to save output JSON
        act_info: Dictionary with act, year, full_name
        
    Returns:
        List of processed section dictionaries
    """
    sections = []
    total = len(section_links)
    
    # Try to load existing progress
    if os.path.exists(output_path):
        try:
            with open(output_path, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
                if existing_data.get('act') == act_code:
                    sections = existing_data.get('sections', [])
                    logger.info(f"Resuming from existing progress: {len(sections)} sections already scraped")
        except Exception as e:
            logger.warning(f"Could not load existing progress: {e}")
    
    # Track which sections we already have
    existing_section_nums = {s['section_number'] for s in sections}
    
    for idx, link_info in enumerate(section_links, 1):
        section_num = link_info['section_number']
        section_url = link_info['url']
        
        # Skip if already processed
        if section_num in existing_section_nums:
            logger.info(f"Skipping section {section_num} (already processed)")
            continue
        
        logger.info(f"Processing section {section_num} ({idx}/{total})...")
        
        try:
            # Fetch section page
            section_soup = scraper.fetch_section_page(section_url)
            
            if not section_soup:
                logger.warning(f"Failed to fetch section {section_num}")
                continue
            
            # Parse section
            section_data = parser.parse_section(section_soup, section_url)
            
            # Build section object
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
            
            # ✨ INCREMENTAL SAVE - Save after each section
            save_output({
                "act": act_info['act_code'],
                "year": act_info['year'],
                "full_name": act_info['full_name'],
                "sections": sections
            }, output_path)
            
            logger.info(f"✅ Section {section_num} saved ({len(sections)}/{total} total)")
            
        except Exception as e:
            logger.error(f"Error processing section {section_num}: {e}")
            continue
    
    return sections


def save_output(data: Dict[str, Any], output_path: str):
    """Save the scraped data to JSON file."""
    logger.info(f"Saving output to: {output_path}")
    
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Successfully saved {len(data.get('sections', []))} sections")
        
    except Exception as e:
        logger.error(f"Error saving output: {e}")
        raise


def main(act_key: str = "BNS_2023"):
    """
    Main function using Selenium scraper.
    
    Args:
        act_key: Key from ACT_URLS config (default: "BNS_2023")
    """
    print("=" * 60)
    print("PHASE 1: Data Preparation & Ingestion (Selenium Scraper)")
    print("=" * 60)
    
    # Get Act configuration
    if act_key not in ACT_URLS:
        logger.error(f"Unknown Act key: {act_key}")
        logger.info(f"Available Acts: {', '.join(ACT_URLS.keys())}")
        return
    
    act_config = ACT_URLS[act_key]
    
    # Scrape the Act
    result = scrape_act_with_selenium(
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
    
    # Data already saved incrementally, just show completion message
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
