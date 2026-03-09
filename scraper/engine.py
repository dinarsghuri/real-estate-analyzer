import asyncio
import logging
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
from config import USER_AGENT, HEADLESS, TIMEOUT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RealEstateScraper:
    def __init__(self, headless=HEADLESS):
        self.headless = headless
        self.browser = None
        self.context = None

    async def init_browser(self, playwright):
        self.browser = await playwright.chromium.launch(headless=self.headless)
        self.context = await self.browser.new_context(
            user_agent=USER_AGENT,
            viewport={'width': 1920, 'height': 1080}
        )
        return self.context

    async def scrape_listings(self, url, max_pages=1):
        all_listings = []
        async with async_playwright() as p:
            context = await self.init_browser(p)
            page = await context.new_page()
            # Apply stealth
            stealth = Stealth()
            await stealth.apply_stealth_async(page)
            
            for page_num in range(1, max_pages + 1):
                # Construct page URL
                current_url = f"{url}:p:{page_num}" if page_num > 1 else url
                logger.info(f"Scraping Page {page_num}: {current_url}")
                
                try:
                    await page.goto(current_url, wait_until="domcontentloaded", timeout=TIMEOUT)
                    # Wait for items to load
                    await page.wait_for_selector("div.listingBox", timeout=10000)
                    
                    # Extract listing elements
                    cards = await page.query_selector_all("div.listingBox")
                    logger.info(f"Found {len(cards)} listings on page {page_num}.")
                    
                    import re
                    for card in cards:
                        try:
                            # 1. Base Info
                            title_el = await card.query_selector("h2.listingTit a, h2.listing-title a")
                            title = (await title_el.inner_text()).strip() if title_el else "N/A"
                            detail_url = (await title_el.get_attribute("href")) if title_el else ""
                            
                            listing_id = "N/A"
                            if detail_url:
                                match = re.search(r'/(\d+)(?:\.html|$)', detail_url)
                                listing_id = match.group(1) if match else str(hash(detail_url))
                            
                            # 2. Price
                            price_el = await card.query_selector(".priceTag")
                            price_raw = (await price_el.inner_text()).strip() if price_el else "0"
                            # Keep only ASCII digits and dots for price
                            price_numeric = re.sub(r'[^0-9.]', '', price_raw)
                            price = float(price_numeric) if price_numeric else 0.0
                            currency = "DH" if "DH" in price_raw else "EUR"
                            
                            # 3. Location
                            loc_el = await card.query_selector(".listingH3, span.vAlignM")
                            location = (await loc_el.inner_text()).strip() if loc_el else "N/A"
                            
                            # 4. Features
                            area = 0.0
                            rooms = 0
                            bathrooms = 0
                            
                            # Standard listing features
                            area_el = await card.query_selector(".adDetailFeature:has(i.icon-triangle) span, .adDetailFeature:has-text('m²') span")
                            if area_el:
                                area_text = await area_el.inner_text()
                                # Strict extraction of standard digits only
                                area_numeric = re.sub(r'[^0-9.]', '', area_text)
                                area = float(area_numeric) if area_numeric else 0.0
                                
                            rooms_el = await card.query_selector(".adDetailFeature:has(i.icon-house-boxes) span, .adDetailFeature:has-text('Pièce') span")
                            if rooms_el:
                                rooms_text = await rooms_el.inner_text()
                                rooms_numeric = re.sub(r'[^0-9.]', '', rooms_text)
                                rooms = int(float(rooms_numeric)) if rooms_numeric else 0
                                
                            beds_el = await card.query_selector(".adDetailFeature:has(i.icon-bed) span, .adDetailFeature:has-text('Chambre') span")
                            if beds_el:
                                beds_text = await beds_el.inner_text()
                                beds_numeric = re.sub(r'[^0-9.]', '', beds_text)
                                bathrooms = int(float(beds_numeric)) if beds_numeric else 0
                            
                            # 5. Image
                            img_el = await card.query_selector("img.sliderImage")
                            image_url = ""
                            if img_el:
                                image_url = (await img_el.get_attribute("data-lazy")) or (await img_el.get_attribute("src")) or ""
                            
                            all_listings.append({
                                "id": listing_id,
                                "title": title,
                                "price": price,
                                "currency": currency,
                                "location": location,
                                "area": area,
                                "rooms": rooms,
                                "bathrooms": bathrooms,
                                "url": detail_url,
                                "image_url": image_url,
                                "source": "Mubawab"
                            })
                        except Exception as e:
                            logger.error(f"Error parsing card: {e}")
                            
                    # Small delay between pages
                    await asyncio.sleep(2)
                    
                except Exception as e:
                    logger.error(f"Error scraping page {page_num}: {e}")
                    break
            
            await self.browser.close()
            return all_listings

if __name__ == "__main__":
    from data.database import Database
    from config import TARGET_URL
    
    async def main():
        db = Database()
        await db.initialize()
        
        scraper = RealEstateScraper(headless=True)
        listings = await scraper.scrape_listings(TARGET_URL, max_pages=1)
        
        if listings:
            stats = await db.save_listings(listings)
            print(f"\n[SUCCESS] Scraped {len(listings)} listings.")
            print(f"[DATABASE] {stats['new']} new, {stats['updated']} updated.")
        else:
            print("\n[WARNING] No listings found.")

    asyncio.run(main())
