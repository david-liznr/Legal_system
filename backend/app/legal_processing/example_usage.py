"""
Example Usage Script for IndiaCode Scraper

Demonstrates how to use the scraper programmatically.
"""

import json
from backend.app.legal_processing.indiacode_scraper import ActScraper
from backend.app.legal_processing.section_parser import SectionParser
from backend.app.legal_processing.citation_extractor import CitationExtractor


def example_scrape_single_section():
    """Example: Scrape a single section."""
    print("=" * 60)
    print("Example 1: Scraping a Single Section")
    print("=" * 60)
    
    # Initialize scraper and parser
    scraper = ActScraper(rate_limit_delay=1.0)
    parser = SectionParser()
    
    # Example section URL (replace with actual URL)
    section_url = "https://www.indiacode.nic.in/handle/123456789/20062/section/1"
    
    try:
        # Fetch section page
        print(f"Fetching: {section_url}")
        soup = scraper.fetch_section_page(section_url)
        
        if soup:
            # Parse section
            section_data = parser.parse_section(soup, section_url)
            
            # Display results
            print(f"\nSection Number: {section_data['section_number']}")
            print(f"Title: {section_data['title']}")
            print(f"Subsections: {len(section_data['subsections'])}")
            print(f"Citations: {section_data['citations']}")
            print(f"\nContent Preview:")
            print(section_data['content'][:200] + "...")
        else:
            print("Failed to fetch section")
            
    finally:
        scraper.close()


def example_extract_citations():
    """Example: Extract citations from text."""
    print("\n" + "=" * 60)
    print("Example 2: Extracting Citations")
    print("=" * 60)
    
    sample_text = """
    Whoever commits murder shall be punished with death or imprisonment
    for life, and shall also be liable to fine as per Section 24.
    
    If the offense is committed under Section 100 or Section 105,
    then sections 120 to 125 shall apply.
    """
    
    extractor = CitationExtractor()
    citations = extractor.extract_citations(sample_text)
    
    print(f"\nSample Text:\n{sample_text}")
    print(f"\nExtracted Citations: {citations}")


def example_parse_subsections():
    """Example: Parse subsections from content."""
    print("\n" + "=" * 60)
    print("Example 3: Parsing Subsections")
    print("=" * 60)
    
    sample_content = """
    This Sanhita may be called the Bharatiya Nyaya Sanhita, 2023.
    
    (1) It shall come into force on such date as the Central Government
    may, by notification in the Official Gazette, appoint.
    
    (2) It extends to the whole of India except the State of Jammu and Kashmir.
    
    (3) Every person shall be liable to punishment under this Sanhita and
    not otherwise for every act or omission contrary to the provisions thereof.
    """
    
    parser = SectionParser()
    subsections = parser.parse_subsections(sample_content)
    
    print(f"\nSample Content:\n{sample_content}")
    print(f"\nParsed Subsections:")
    for key, value in subsections.items():
        print(f"  {key}: {value[:80]}...")


def example_full_act_scrape():
    """Example: Scrape a complete Act (simplified)."""
    print("\n" + "=" * 60)
    print("Example 4: Scraping a Complete Act")
    print("=" * 60)
    
    # This is a simplified example
    # For full implementation, see phase1_ingestion_new.py
    
    act_url = "https://www.indiacode.nic.in/handle/123456789/20062"
    
    scraper = ActScraper()
    parser = SectionParser()
    
    try:
        # Fetch Act page
        print(f"Fetching Act page: {act_url}")
        act_soup = scraper.fetch_act_page(act_url)
        
        if act_soup:
            # Detect section links
            section_links = scraper.detect_section_links(act_soup, act_url)
            print(f"\nDetected {len(section_links)} sections")
            
            # Show first 5 sections
            print("\nFirst 5 sections:")
            for link in section_links[:5]:
                print(f"  Section {link['section_number']}: {link['link_text']}")
        else:
            print("Failed to fetch Act page")
            
    finally:
        scraper.close()


def example_custom_configuration():
    """Example: Using custom scraper configuration."""
    print("\n" + "=" * 60)
    print("Example 5: Custom Scraper Configuration")
    print("=" * 60)
    
    # Create scraper with custom settings
    scraper = ActScraper(
        timeout=60,              # Longer timeout
        retry_attempts=5,        # More retries
        retry_backoff=3.0,       # Longer backoff
        rate_limit_delay=2.0,    # Slower requests
        user_agent="CustomBot/1.0"
    )
    
    print("Scraper configured with:")
    print(f"  Timeout: {scraper.timeout}s")
    print(f"  Retry attempts: {scraper.retry_attempts}")
    print(f"  Retry backoff: {scraper.retry_backoff}x")
    print(f"  Rate limit delay: {scraper.rate_limit_delay}s")
    print(f"  User agent: {scraper.user_agent}")
    
    scraper.close()


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("IndiaCode Scraper - Example Usage")
    print("=" * 60)
    
    # Run examples
    # Note: Some examples may fail if the URLs are not accessible
    # or if the website structure has changed
    
    try:
        example_extract_citations()
        example_parse_subsections()
        example_custom_configuration()
        
        # Uncomment to run network-dependent examples
        # example_scrape_single_section()
        # example_full_act_scrape()
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        print("This is expected if you don't have network access or if URLs have changed.")
    
    print("\n" + "=" * 60)
    print("Examples Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
