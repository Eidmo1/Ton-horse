"""
🗄️ Ton Work Bot - Database Manager
"""

import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = "database/ton_work.db"

class Database:
    def __init__(self):
        os.makedirs("database", exist_ok=True)
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.init_tables()

    def init_tables(self):
        """إنشاء جميع الجداول"""
        self.cursor.executescript("""
            -- المستخدمين
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                language TEXT DEFAULT 'ar',
                wallet_address TEXT,
                balance REAL DEFAULT 0.0,
                joined_date TEXT,
                last_active TEXT,
                is_active INTEGER DEFAULT 1
            );

            -- الخدمات
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                seller_id INTEGER,
                category TEXT,
                title TEXT,
                description TEXT,
                price REAL,
                delivery_time TEXT,
                status TEXT DEFAULT 'active',
                created_date TEXT,
                FOREIGN KEY (seller_id) REFERENCES users(user_id)
            );

            -- الطلبات
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_id INTEGER,
                buyer_id INTEGER,
                seller_id INTEGER,
                price REAL,
                commission REAL,
                status TEXT DEFAULT 'pending',
                created_date TEXT,
                completed_date TEXT,
                FOREIGN KEY (service_id) REFERENCES services(id),
                FOREIGN KEY (buyer_id) REFERENCES users(user_id),
                FOREIGN KEY (seller_id) REFERENCES users(user_id)
            );

            -- الإعلانات
            CREATE TABLE IF NOT EXISTS advertisements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                advertiser_id INTEGER,
                title TEXT,
                description TEXT,
                link TEXT,
                image_url TEXT,
                duration_days INTEGER,
                price_paid REAL,
                tx_hash TEXT,
                status TEXT DEFAULT 'pending',
                start_date TEXT,
                end_date TEXT,
                views INTEGER DEFAULT 0,
                clicks INTEGER DEFAULT 0,
                FOREIGN KEY (advertiser_id) REFERENCES users(user_id)
            );

            -- المعاملات المالية
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                type TEXT,
                amount REAL,
                description TEXT,
                tx_hash TEXT,
                status TEXT,
                created_date TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );

            -- سجل النشاطات
            CREATE TABLE IF NOT EXISTS bot_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT,
                details TEXT,
                timestamp TEXT
            );
        """)
        self.conn.commit()

    # ─── Users ───
    def add_user(self, user_id, username, first_name, last_name):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("""
            INSERT OR IGNORE INTO users 
            (user_id, username, first_name, last_name, joined_date, last_active)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, username, first_name, last_name, now, now))
        self.conn.commit()

    def get_user(self, user_id):
        self.cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        return self.cursor.fetchone()

    def update_last_active(self, user_id):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute(
            "UPDATE users SET last_active = ? WHERE user_id = ?",
            (now, user_id)
        )
        self.conn.commit()

    def set_user_wallet(self, user_id, wallet_address):
        self.cursor.execute(
            "UPDATE users SET wallet_address = ? WHERE user_id = ?",
            (wallet_address, user_id)
        )
        self.conn.commit()

    def update_balance(self, user_id, amount):
        self.cursor.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (amount, user_id)
        )
        self.conn.commit()

    # ─── Services ───
    def add_service(self, seller_id, category, title, description, price, delivery_time):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("""
            INSERT INTO services (seller_id, category, title, description, price, delivery_time, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (seller_id, category, title, description, price, delivery_time, now))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_services(self, category=None, status='active'):
        if category:
            self.cursor.execute("""
                SELECT * FROM services WHERE category = ? AND status = ?
                ORDER BY created_date DESC
            """, (category, status))
        else:
            self.cursor.execute("""
                SELECT * FROM services WHERE status = ?
                ORDER BY created_date DESC
            """, (status,))
        return self.cursor.fetchall()

    def get_service(self, service_id):
        self.cursor.execute("SELECT * FROM services WHERE id = ?", (service_id,))
        return self.cursor.fetchone()

    def get_user_services(self, user_id):
        self.cursor.execute("""
            SELECT * FROM services WHERE seller_id = ? ORDER BY created_date DESC
        """, (user_id,))
        return self.cursor.fetchall()

    # ─── Orders ───
    def add_order(self, service_id, buyer_id, seller_id, price, commission):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("""
            INSERT INTO orders (service_id, buyer_id, seller_id, price, commission, created_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (service_id, buyer_id, seller_id, price, commission, now))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_user_orders(self, user_id, as_buyer=True):
        if as_buyer:
            self.cursor.execute("""
                SELECT * FROM orders WHERE buyer_id = ? ORDER BY created_date DESC
            """, (user_id,))
        else:
            self.cursor.execute("""
                SELECT * FROM orders WHERE seller_id = ? ORDER BY created_date DESC
            """, (user_id,))
        return self.cursor.fetchall()

    def update_order_status(self, order_id, status):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("""
            UPDATE orders SET status = ?, completed_date = ? WHERE id = ?
        """, (status, now, order_id))
        self.conn.commit()

    # ─── Advertisements ───
    def add_advertisement(self, advertiser_id, title, description, link, image_url, duration_days, price_paid, tx_hash):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        end = (datetime.now() + timedelta(days=duration_days)).strftime("%Y-%m-%d %H:%M:%S")

        self.cursor.execute("""
            INSERT INTO advertisements 
            (advertiser_id, title, description, link, image_url, duration_days, price_paid, tx_hash, start_date, end_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (advertiser_id, title, description, link, image_url, duration_days, price_paid, tx_hash, now, end))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_active_ads(self):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("""
            SELECT * FROM advertisements 
            WHERE status = 'active' AND end_date > ?
            ORDER BY created_date DESC
        """, (now,))
        return self.cursor.fetchall()

    def get_user_ads(self, user_id):
        self.cursor.execute("""
            SELECT * FROM advertisements WHERE advertiser_id = ? ORDER BY created_date DESC
        """, (user_id,))
        return self.cursor.fetchall()

    def activate_ad(self, ad_id):
        self.cursor.execute(
            "UPDATE advertisements SET status = 'active' WHERE id = ?",
            (ad_id,)
        )
        self.conn.commit()

    def increment_ad_views(self, ad_id):
        self.cursor.execute(
            "UPDATE advertisements SET views = views + 1 WHERE id = ?",
            (ad_id,)
        )
        self.conn.commit()

    def increment_ad_clicks(self, ad_id):
        self.cursor.execute(
            "UPDATE advertisements SET clicks = clicks + 1 WHERE id = ?",
            (ad_id,)
        )
        self.conn.commit()

    # ─── Transactions ───
    def add_transaction(self, user_id, type, amount, description, tx_hash=None, status='completed'):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("""
            INSERT INTO transactions (user_id, type, amount, description, tx_hash, status, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, type, amount, description, tx_hash, status, now))
        self.conn.commit()

    # ─── Logs ───
    def log_action(self, user_id, action, details=""):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("""
            INSERT INTO bot_logs (user_id, action, details, timestamp)
            VALUES (?, ?, ?, ?)
        """, (user_id, action, details, now))
        self.conn.commit()

    # ─── Stats ───
    def get_stats(self):
        stats = {}
        self.cursor.execute("SELECT COUNT(*) FROM users")
        stats['total_users'] = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM services WHERE status = 'active'")
        stats['active_services'] = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM orders")
        stats['total_orders'] = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM advertisements WHERE status = 'active'")
        stats['active_ads'] = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT SUM(price_paid) FROM advertisements WHERE status = 'active'")
        result = self.cursor.fetchone()[0]
        stats['total_ad_revenue'] = result or 0

        self.cursor.execute("SELECT SUM(commission) FROM orders WHERE status = 'completed'")
        result = self.cursor.fetchone()[0]
        stats['total_commission'] = result or 0

        return stats

    def get_all_users(self):
        self.cursor.execute("SELECT * FROM users ORDER BY joined_date DESC")
        return self.cursor.fetchall()

    def close(self):
        self.conn.close()

# Singleton instance
db = Database()
