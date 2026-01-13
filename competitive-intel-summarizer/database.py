"""
Database module for storing competitive intelligence items
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import config


class CompetitiveIntelDB:
    """Manages SQLite database for competitive intelligence items"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.DATABASE_PATH
        self.init_database()

    def init_database(self):
        """Initialize the database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS intel_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                competitor_name TEXT NOT NULL,
                source_type TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT,
                url TEXT UNIQUE NOT NULL,
                published_date TEXT,
                fetched_at TEXT NOT NULL,
                UNIQUE(url)
            )
        """)

        # Create index on published_date for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_published_date
            ON intel_items(published_date)
        """)

        # Create index on competitor_name for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_competitor_name
            ON intel_items(competitor_name)
        """)

        conn.commit()
        conn.close()

    def add_item(self, competitor_name: str, source_type: str, title: str,
                 content: str, url: str, published_date: Optional[str] = None) -> bool:
        """
        Add a new item to the database
        Returns True if added, False if duplicate (URL already exists)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        fetched_at = datetime.now().isoformat()

        try:
            cursor.execute("""
                INSERT INTO intel_items
                (competitor_name, source_type, title, content, url, published_date, fetched_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (competitor_name, source_type, title, content, url, published_date, fetched_at))

            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            # Duplicate URL
            conn.close()
            return False

    def get_recent_items(self, days: int = 7) -> List[Dict]:
        """
        Get items from the past N days, grouped by competitor
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Calculate the date threshold
        from datetime import timedelta
        threshold_date = (datetime.now() - timedelta(days=days)).isoformat()

        cursor.execute("""
            SELECT * FROM intel_items
            WHERE published_date >= ? OR published_date IS NULL
            ORDER BY competitor_name, published_date DESC
        """, (threshold_date,))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_items_by_competitor(self, competitor_name: str, days: int = 7) -> List[Dict]:
        """
        Get recent items for a specific competitor
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        from datetime import timedelta
        threshold_date = (datetime.now() - timedelta(days=days)).isoformat()

        cursor.execute("""
            SELECT * FROM intel_items
            WHERE competitor_name = ?
            AND (published_date >= ? OR published_date IS NULL)
            ORDER BY published_date DESC
        """, (competitor_name, threshold_date))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_all_competitors(self) -> List[str]:
        """Get list of all competitors in the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DISTINCT competitor_name FROM intel_items
            ORDER BY competitor_name
        """)

        competitors = [row[0] for row in cursor.fetchall()]
        conn.close()

        return competitors

    def get_stats(self) -> Dict:
        """Get database statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM intel_items")
        total_items = cursor.fetchone()[0]

        cursor.execute("""
            SELECT competitor_name, COUNT(*) as count
            FROM intel_items
            GROUP BY competitor_name
        """)
        items_by_competitor = dict(cursor.fetchall())

        conn.close()

        return {
            "total_items": total_items,
            "items_by_competitor": items_by_competitor
        }
