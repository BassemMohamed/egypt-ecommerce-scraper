"""
Data models + Database handler
"""
import sqlite3
from datetime import datetime

class Product:
    """يمثل منتج واحد"""
    def __init__(self, source, title, price, rating="", old_price="", url=""):
        self.source = source
        self.title = title
        self.price = price
        self.rating = rating
        self.old_price = old_price
        self.url = url

    def to_dict(self):
        return {
            "المصدر": self.source,
            "اسم المنتج": self.title,
            "السعر": self.price,
            "التقييم": self.rating,
            "السعر القديم": self.old_price,
            "الرابط": self.url,
        }


class Database:
    """يتعامل مع قاعدة بيانات SQLite"""
    def __init__(self, db_path="products.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT,
                title TEXT,
                price TEXT,
                rating TEXT,
                old_price TEXT,
                url TEXT,
                scraped_at TEXT,
                UNIQUE(source, title)
            )
        """)
        conn.commit()
        conn.close()

    def save_products(self, products):
        """حفظ قائمة المنتجات (مع تحديث لو موجود)"""
        conn = sqlite3.connect(self.db_path)
        now = datetime.now().isoformat()
        for p in products:
            conn.execute("""
                INSERT OR REPLACE INTO products 
                (source, title, price, rating, old_price, url, scraped_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (p.source, p.title, p.price, p.rating, p.old_price, p.url, now))
        conn.commit()
        conn.close()

    def get_cheapest_for_query(self, query):
        conn = sqlite3.connect(self.db_path)
        cur = conn.execute("""
            SELECT source, title, price, url 
            FROM products 
            WHERE title LIKE ? 
              AND price != 'غير متوفر'
              AND price != ''
            ORDER BY CAST(REPLACE(REPLACE(price, ' EGP', ''), ',', '') AS REAL) ASC
            LIMIT 10
        """, (f"%{query}%",))
        rows = cur.fetchall()
        conn.close()
        return rows