# Solutions for 403 Forbidden Error

The IndiaCode website is blocking automated HTTP requests with a 403 Forbidden error. Here are your options:

## Option 1: Use Selenium (Recommended) ✅

Install Selenium and use a real browser to bypass anti-bot protection:

```bash
# Install Selenium
pip install selenium

# Install webdriver-manager (automatic driver management)
pip install webdriver-manager
```

Then run the Selenium-based scraper:

```bash
cd backend
python -m app.legal_processing.phase1_ingestion_selenium
```

**Files Created:**
- `selenium_scraper.py` - Selenium WebDriver wrapper
- `phase1_ingestion_selenium.py` - Selenium-based ingestion script

---

## Option 2: Manual Download + Parse

Since the website blocks scraping, you can:

1. **Manually download the Act as HTML/PDF** from IndiaCode website
2. **Save it locally**
3. **Parse the local file**

For HTML files, modify the scraper to read from local file:

```python
# Read local HTML file
with open('path/to/downloaded/bns.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

soup = BeautifulSoup(html_content, 'html.parser')
# Continue with parsing...
```

---

## Option 3: Use the Existing PDF Approach

Your **current PDF-based system already works!** The output shows:

```
Phase 1 Complete: 435 sections saved successfully.
```

The PDF approach successfully extracted 435 sections from BNS. You can continue using this approach:

```bash
cd backend
python -m app.legal_processing.phase1_ingestion
```

**Pros:**
- ✅ Already working
- ✅ No website dependency
- ✅ Reliable and tested

**Cons:**
- ❌ Requires manual PDF download
- ❌ PDF parsing may miss formatting
- ❌ Need to update PDFs manually

---

## Option 4: Use Alternative Data Sources

Consider using alternative sources for Indian legal data:

1. **Indian Kanoon** (https://indiankanoon.org/) - May have better scraping policies
2. **Government APIs** - Check if there are official APIs
3. **Legal databases** - LexisNexis, Manupatra, SCC Online

---

## Recommendation

**For immediate use:** Continue with the **PDF-based approach** (Option 3) since it's already working and produced 435 sections.

**For future:** Implement **Selenium scraper** (Option 1) for automated updates, but be aware:
- Requires Chrome/ChromeDriver installation
- Slower than HTTP requests
- May still be blocked if website adds more protection

---

## Quick Test: Selenium Scraper

To test the Selenium scraper:

```bash
# Install dependencies
pip install selenium webdriver-manager

# Run Selenium scraper
cd backend
python -m app.legal_processing.phase1_ingestion_selenium
```

If you see browser automation errors, you may need to install Chrome or use the PDF approach.
