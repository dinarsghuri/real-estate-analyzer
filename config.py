import os
from dotenv import load_dotenv

load_dotenv()

# Project Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
DB_PATH = os.path.join(DATA_DIR, "listings.db")

# Playwright Settings
HEADLESS = True
BROWSER_TYPE = "chromium"  # chromium, firefox, webkit
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Target Configuration
# Default target is a sandbox or common portal for demonstration
TARGET_REGION = "Marrakech"
TARGET_URL = "https://www.mubawab.ma/fr/sc/appartements-a-vendre" # Updated local portal

# Scraping Settings
MAX_PAGES = 5
REQUEST_DELAY = 2.0  # Seconds
TIMEOUT = 30000     # Milliseconds

# Web UI Settings
WEB_HOST = "127.0.0.1"
WEB_PORT = 8000
