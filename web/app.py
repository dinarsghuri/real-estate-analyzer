from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
from data.processor import DataProcessor
from scraper.engine import RealEstateScraper
from config import TARGET_URL, WEB_HOST, WEB_PORT

app = FastAPI(title="Real Estate Market Analyzer")

# Setup templates and static files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

processor = DataProcessor()

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    summary = processor.get_market_summary()
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "summary": summary
    })

@app.get("/api/listings")
async def get_listings():
    return processor.get_map_data()

@app.post("/api/scrape")
async def trigger_scrape():
    scraper = RealEstateScraper()
    listings = await scraper.scrape_listings(TARGET_URL, max_pages=2)
    from data.database import Database
    db = Database()
    await db.initialize()
    stats = await db.save_listings(listings)
    return {"status": "success", "data": stats}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=WEB_HOST, port=WEB_PORT)
