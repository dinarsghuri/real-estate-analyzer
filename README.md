# Dynamic Real Estate Market Analyzer

A professional automation tool that scrapes real-time real estate listings using **Playwright**, processes market data with **Pandas**, and visualizes property distributions on an interactive **Leaflet.js** map.

## Professional Features
- **Stealth Scraping:** Bypasses modern anti-bot systems using Playwright Stealth.
- **Analytics Engine:** Automated calculation of average price per m² and neighborhood performance.
- **Interactive Map:** Dynamic property markers with custom popups and image previews.
- **FastAPI Backend:** High-performance asynchronous API for seamless data delivery.

## Tech Stack
- **Languages:** Python (Async/Await)
- **Scraping:** Playwright, Playwright-Stealth
- **Data:** Pandas, SQLite (aiosqlite)
- **Web:** FastAPI, Jinja2, Leaflet.js

## Project Preview
![Market Dashboard](screenshots/dashboard_main.png)
![Interactive Map](screenshots/map_view.png)

## Installation
1. Install dependencies: `pip install -r requirements.txt`
2. Install browsers: `python -m playwright install chromium`
3. Run the dashboard: `python -m web.app`

## Usage
- Open `http://localhost:8000` in your browser.
- Click **"Refresh Data"** to trigger a new scrape of real-time listings.
- Explore property distribution on the interactive map.
