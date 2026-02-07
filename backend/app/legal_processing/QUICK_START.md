# IndiaCode Scraper - Quick Reference

## What Was Built

A complete replacement for PDF-based ingestion with web scraping from India Code.

## Files Created

### Core Modules (Production Code)
1. **citation_extractor.py** - Extracts section cross-references
2. **html_cleaner.py** - Removes noise, preserves legal formatting
3. **section_parser.py** - Parses sections with multiple strategies
4. **indiacode_scraper.py** - Fetches pages with retry logic
5. **phase1_ingestion_new.py** - Main orchestrator

### Testing
6. **test_citation_extractor.py** - 15 test cases
7. **test_section_parser.py** - 12 test cases

### Documentation
8. **README_SCRAPER.md** - Comprehensive user guide
9. **example_usage.py** - Usage examples
10. **requirements_scraper.txt** - Dependencies

### Configuration
- Updated **config.py** with IndiaCode URLs and settings

## Quick Start

```bash
# Install dependencies
pip install -r requirements_scraper.txt

# Run scraper for BNS 2023
cd backend/app/legal_processing
python phase1_ingestion_new.py

# Run for different Act
python phase1_ingestion_new.py BNSS_2023

# Run tests
python -m pytest test_citation_extractor.py -v
python -m pytest test_section_parser.py -v

# See examples
python example_usage.py
```

## Output

**Location:** `backend/app/legal_processing/data/phase1_output.json`

**Schema:**
```json
{
  "act": "BNS",
  "year": "2023",
  "sections": [
    {
      "id": "BNS_Sec_1",
      "section_number": "1",
      "title": "...",
      "content": "...",
      "subsections": {"(1)": "...", "(2)": "..."},
      "illustrations": [],
      "explanations": [],
      "citations": ["24", "105"],
      "source_url": "https://..."
    }
  ]
}
```

## Key Features

✅ Dynamic section detection (no hardcoding)  
✅ Retry logic with exponential backoff  
✅ Rate limiting (1s delay between requests)  
✅ Multiple extraction strategies (fallbacks)  
✅ Subsection parsing: (1), (2), (a), (b)  
✅ Citation extraction with ranges  
✅ Illustrations & explanations extraction  
✅ Comprehensive error handling  
✅ Detailed logging  
✅ Works with ANY Act on India Code  

## Pre-configured Acts

- **BNS_2023** - Bharatiya Nyaya Sanhita, 2023
- **BNSS_2023** - Bharatiya Nagarik Suraksha Sanhita, 2023
- **BSA_2023** - Bharatiya Sakshya Adhiniyam, 2023

## Adding New Acts

Edit `config.py`:

```python
ACT_URLS["YOUR_ACT"] = {
    "url": "https://www.indiacode.nic.in/handle/123456789/XXXXX",
    "act_code": "CODE",
    "year": "2023",
    "full_name": "Full Act Name, 2023"
}
```

Then run: `python phase1_ingestion_new.py YOUR_ACT`

## Next Steps

1. **Live Testing** - Test with actual IndiaCode website
2. **Verify Output** - Spot-check against official website
3. **Integration** - Test with Phase 2 (Vector DB) and Phase 3 (Graph DB)

## Documentation

- **Full Guide:** [README_SCRAPER.md](file:///e:/work/Liznr_legal/backend/app/legal_processing/README_SCRAPER.md)
- **Walkthrough:** [walkthrough.md](file:///C:/Users/win10/.gemini/antigravity/brain/b2a23652-e232-432a-aeed-c7ac85b229c4/walkthrough.md)
- **Examples:** [example_usage.py](file:///e:/work/Liznr_legal/backend/app/legal_processing/example_usage.py)
