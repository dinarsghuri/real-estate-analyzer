import pandas as pd
import sqlite3
import logging
from config import DB_PATH

logger = logging.getLogger(__name__)

class DataProcessor:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def load_data(self):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM listings", conn)
        conn.close()
        return df

    def get_market_summary(self):
        df = self.load_data()
        if df.empty:
            return {}

        # Calculate price per m2
        df['price_per_m2'] = df['price'] / df['area'].replace(0, float('nan'))
        
        summary = {
            "total_listings": len(df),
            "avg_price": df['price'].mean(),
            "avg_area": df['area'].mean(),
            "avg_price_per_m2": df['price_per_m2'].mean(),
            "avg_rooms": df['rooms'].mean(),
            "price_by_location": df.groupby('location')['price'].mean().to_dict(),
            "listings_by_location": df['location'].value_counts().to_dict()
        }
        return summary

    def get_map_data(self):
        df = self.load_data()
        # For Mubawab, we might not have lat/long directly, 
        # so for this demo, we'll assign some random coordinates 
        # based on the location strings if they are missing
        # In a real scenario, we'd use a geocoding API
        
        map_listings = []
        for _, row in df.iterrows():
            map_listings.append({
                "id": row['id'],
                "title": row['title'],
                "price": f"{row['price']:,} {row['currency']}",
                "location": row['location'],
                "url": row['url'],
                "image": row['image_url'],
                "area": row['area'],
                # Mock coords if missing for demo visual
                "lat": row.get('latitude') or (31.6295 + (hash(row['location'] or "") % 100) / 1000), 
                "lon": row.get('longitude') or (-8.0083 + (hash(row['title'] or "") % 100) / 1000)
            })
        return map_listings

if __name__ == "__main__":
    processor = DataProcessor()
    summary = processor.get_market_summary()
    print("Market Summary:")
    print(f"Total Listings: {summary.get('total_listings')}")
    print(f"Avg Price: {summary.get('avg_price'):,.2f} DH")
