import sqlite3
from fetch_prices import fetch_deals

DB_NAME = "prices.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id TEXT,
            title TEXT,
            store_id TEXT,
            normal_price REAL,
            sale_price REAL,
            claimed_discount_pct REAL,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_deals(deals):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    for deal in deals:
        cursor.execute("""
            INSERT INTO price_history (
                game_id, title, store_id, normal_price,
                sale_price, claimed_discount_pct, timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            deal["game_id"],
            deal["title"],
            deal["store_id"],
            deal["normal_price"],
            deal["sale_price"],
            deal["claimed_discount_pct"],
            deal["timestamp"]
        ))
    conn.commit()
    conn.close()

def count_rows():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM price_history")
    total = cursor.fetchone()[0]
    conn.close()
    return total

if __name__ == "__main__":
    init_db()
    deals = fetch_deals()
    save_deals(deals)
    print(f"Saved {len(deals)} deals. Total rows in {DB_NAME}: {count_rows()}")