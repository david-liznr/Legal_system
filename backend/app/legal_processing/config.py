
import os

# Base directory for legal processing data
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# ===== PDF Extraction Configuration (Legacy) =====
# Page range for extraction (1-indexed)
START_PAGE = 16  # Start from page 16 (skip cover, TOC, etc.)
END_PAGE = None  # None means extract until the last page

# ===== IndiaCode Scraper Configuration =====
INDIACODE_BASE_URL = "https://www.indiacode.nic.in"
REQUEST_TIMEOUT = 30  # seconds
RETRY_ATTEMPTS = 3
RETRY_BACKOFF = 2.0  # exponential backoff multiplier
RATE_LIMIT_DELAY = 1.0  # seconds between requests
USER_AGENT = "LegalAI-Scraper/1.0"

# Act URLs Configuration
ACT_URLS = {
    "BNS_2023": {
        "url": "https://www.indiacode.nic.in/handle/123456789/20062",
        "act_code": "BNS",
        "year": "2023",
        "full_name": "Bharatiya Nyaya Sanhita, 2023"
    },
    "BNSS_2023": {
        "url": "https://www.indiacode.nic.in/handle/123456789/20063",
        "act_code": "BNSS",
        "year": "2023",
        "full_name": "Bharatiya Nagarik Suraksha Sanhita, 2023"
    },
    "BSA_2023": {
        "url": "https://www.indiacode.nic.in/handle/123456789/20064",
        "act_code": "BSA",
        "year": "2023",
        "full_name": "Bharatiya Sakshya Adhiniyam, 2023"
    }
}
