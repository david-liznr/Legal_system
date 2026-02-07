# IndiaCode Web Scraper - User Guide

## Overview

The IndiaCode Web Scraper is a robust Python-based system for ingesting Indian legal statutes directly from the official [India Code website](https://www.indiacode.nic.in). It replaces the previous PDF-based ingestion approach with real-time web scraping.

## Architecture

The scraper consists of four main components:

### 1. **ActScraper** (`indiacode_scraper.py`)
- Fetches Act pages from IndiaCode URLs
- Implements retry logic with exponential backoff
- Rate limiting to respect server resources
- Session management for efficient scraping
- Response caching

### 2. **SectionParser** (`section_parser.py`)
- Parses section content from HTML
- Extracts section metadata (number, title)
- Parses subsection structure: (1), (2), (3), (a), (b)
- Extracts illustrations and explanations
- Cleans navigation noise while preserving legal formatting

### 3. **CitationExtractor** (`citation_extractor.py`)
- Detects cross-references to other sections
- Supports multiple citation patterns
- Handles section ranges (e.g., "sections 10 to 15")
- Deduplicates and normalizes citations

### 4. **HTMLCleaner** (`html_cleaner.py`)
- Removes navigation elements, headers, footers
- Normalizes whitespace
- Preserves legal formatting and numbering

## Installation

### Prerequisites

```bash
pip install requests beautifulsoup4 lxml
```

### Optional (for testing)

```bash
pip install pytest
```

## Usage

### Basic Usage

Run the scraper for BNS 2023:

```bash
cd backend/app/legal_processing
python phase1_ingestion_new.py
```

### Scrape a Different Act

```bash
python phase1_ingestion_new.py BNSS_2023
```

### Available Acts

The following Acts are pre-configured in `config.py`:

- `BNS_2023` - Bharatiya Nyaya Sanhita, 2023
- `BNSS_2023` - Bharatiya Nagarik Suraksha Sanhita, 2023
- `BSA_2023` - Bharatiya Sakshya Adhiniyam, 2023

## Adding New Acts

To add a new Act to the scraper:

1. Open `config.py`
2. Add a new entry to the `ACT_URLS` dictionary:

```python
ACT_URLS = {
    # ... existing acts ...
    "YOUR_ACT_KEY": {
        "url": "https://www.indiacode.nic.in/handle/123456789/XXXXX",
        "act_code": "SHORT_CODE",
        "year": "2023",
        "full_name": "Full Name of the Act, Year"
    }
}
```

3. Run the scraper:

```bash
python phase1_ingestion_new.py YOUR_ACT_KEY
```

## Output Format

The scraper outputs JSON in the following schema:

```json
{
  "act": "BNS",
  "year": "2023",
  "full_name": "Bharatiya Nyaya Sanhita, 2023",
  "sections": [
    {
      "id": "BNS_Sec_1",
      "section_number": "1",
      "title": "Short title, commencement and application",
      "content": "...full section text...",
      "subsections": {
        "(1)": "This Sanhita may be called...",
        "(2)": "It shall come into force..."
      },
      "illustrations": [],
      "explanations": [],
      "citations": ["24", "105"],
      "source_url": "https://www.indiacode.nic.in/..."
    }
  ]
}
```

Output file: `backend/app/legal_processing/data/phase1_output.json`

## Configuration

Edit `config.py` to customize scraper behavior:

```python
# Scraper Settings
REQUEST_TIMEOUT = 30  # Request timeout in seconds
RETRY_ATTEMPTS = 3    # Number of retry attempts
RETRY_BACKOFF = 2.0   # Exponential backoff multiplier
RATE_LIMIT_DELAY = 1.0  # Delay between requests (seconds)
USER_AGENT = "LegalAI-Scraper/1.0"  # User agent string
```

## Testing

### Run Unit Tests

```bash
# Test citation extractor
python -m pytest test_citation_extractor.py -v

# Test section parser
python -m pytest test_section_parser.py -v

# Run all tests
python -m pytest -v
```

### Test Coverage

The test suite covers:
- Citation extraction (single, multiple, ranges, complex patterns)
- Section parsing (numbers, titles, subsections)
- Content cleaning and formatting preservation
- Illustration and explanation extraction

## Troubleshooting

### Issue: Scraper times out

**Solution:** Increase `REQUEST_TIMEOUT` in `config.py`:

```python
REQUEST_TIMEOUT = 60  # Increase to 60 seconds
```

### Issue: Too many failed requests

**Solution:** Increase retry attempts and backoff:

```python
RETRY_ATTEMPTS = 5
RETRY_BACKOFF = 3.0
RATE_LIMIT_DELAY = 2.0  # Slow down requests
```

### Issue: Sections not detected

**Cause:** IndiaCode website structure may have changed.

**Solution:** The scraper uses multiple detection strategies. Check the logs for details and consider updating the `detect_section_links()` method in `indiacode_scraper.py`.

### Issue: Content contains noise

**Solution:** Update the noise patterns in `html_cleaner.py`:

```python
noise_patterns = [
    r'Print\s+Page',
    r'Download\s+PDF',
    # Add your custom patterns here
]
```

## Extension Guide

### Scraping Other Legal Websites

To adapt the scraper for other legal websites:

1. **Create a new scraper class** (e.g., `OtherSiteScraper`) inheriting from or similar to `ActScraper`
2. **Override detection methods** to match the new website's HTML structure
3. **Update the parser** if the section format differs
4. **Test thoroughly** with multiple Acts from the new source

### Custom Section Parsing

If sections have a unique structure:

1. Create a custom parser class inheriting from `SectionParser`
2. Override specific extraction methods (e.g., `extract_section_number()`)
3. Use the custom parser in `phase1_ingestion_new.py`

## Integration with Downstream Phases

### Phase 2: Vector Database

The output JSON is compatible with Phase 2 vector database ingestion. Each section becomes an embeddable document.

### Phase 3: Graph Database

Citations extracted by the scraper are used to build the knowledge graph in Phase 3, creating relationships between sections.

## Best Practices

1. **Respect rate limits**: Don't reduce `RATE_LIMIT_DELAY` below 0.5 seconds
2. **Cache responses**: The scraper automatically caches responses to avoid redundant requests
3. **Monitor logs**: Check logs for warnings about failed requests or parsing issues
4. **Verify output**: Always spot-check the output JSON against the official website
5. **Handle errors gracefully**: The scraper continues even if individual sections fail

## License

This scraper is part of the Liznr Legal AI system.

## Support

For issues or questions, check the logs first. Most problems are related to:
- Network connectivity
- Website structure changes
- Configuration issues

Logs are output to the console with timestamps and severity levels.
