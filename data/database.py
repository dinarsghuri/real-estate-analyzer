import sqlite3
import logging
import asyncio
import aiosqlite
from config import DB_PATH

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    async def initialize(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS listings (
                    id TEXT PRIMARY KEY,
                    title TEXT,
                    price REAL,
                    currency TEXT,
                    location TEXT,
                    area REAL,
                    rooms INTEGER,
                    bathrooms INTEGER,
                    url TEXT,
                    image_url TEXT,
                    source TEXT,
                    latitude REAL,
                    longitude REAL,
                    scraped_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS price_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    listing_id TEXT,
                    price REAL,
                    recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (listing_id) REFERENCES listings (id)
                )
            """)
            await db.commit()
            logger.info("Database initialized successfully.")

    async def save_listings(self, listings):
        new_count = 0
        update_count = 0
        
        async with aiosqlite.connect(self.db_path) as db:
            for item in listings:
                # Check if exists
                async with db.execute("SELECT price FROM listings WHERE id = ?", (item['id'],)) as cursor:
                    row = await cursor.fetchone()
                    
                    if row:
                        old_price = row[0]
                        if old_price != item['price']:
                            # Update price and log history
                            await db.execute("""
                                UPDATE listings SET price = ?, scraped_at = CURRENT_TIMESTAMP WHERE id = ?
                            """, (item['price'], item['id']))
                            await db.execute("""
                                INSERT INTO price_history (listing_id, price) VALUES (?, ?)
                            """, (item['id'], item['price']))
                            update_count += 1
                    else:
                        # Insert new
                        await db.execute("""
                            INSERT INTO listings (id, title, price, currency, location, area, rooms, bathrooms, url, image_url, source, latitude, longitude)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            item['id'], item['title'], item['price'], item['currency'], 
                            item['location'], item['area'], item['rooms'], item['bathrooms'],
                            item['url'], item['image_url'], item['source'], 
                            item.get('latitude'), item.get('longitude')
                        ))
                        await db.execute("""
                            INSERT INTO price_history (listing_id, price) VALUES (?, ?)
                        """, (item['id'], item['price']))
                        new_count += 1
            await db.commit()
        return {"new": new_count, "updated": update_count}

    async def get_all_listings(self):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM listings ORDER BY scraped_at DESC") as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
