# db.py
"""
PantryDB: simple SQLite wrapper for pantry operations.

Tables:
    pantry(item TEXT PRIMARY KEY, quantity INTEGER, updated_at TEXT)
    shopping(item TEXT PRIMARY KEY, added_at TEXT)
"""

import sqlite3
from datetime import datetime
from typing import List, Optional
import pandas as pd


class PantryDB:
    """Simple SQLite-backed pantry database."""

    def __init__(self, filename: str = "pantry.db"):
        self.filename = filename
        self.conn = sqlite3.connect(self.filename, check_same_thread=False)
        self._init_db()

    def _init_db(self) -> None:
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS pantry (
                item TEXT PRIMARY KEY,
                quantity INTEGER,
                updated_at TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS shopping (
                item TEXT PRIMARY KEY,
                added_at TEXT
            )
            """
        )
        self.conn.commit()

    def add_item(self, item: str, quantity: int = 1) -> None:
        item = item.strip().lower()
        now = datetime.utcnow().isoformat()
        cursor = self.conn.cursor()
        existing = cursor.execute(
            "SELECT quantity FROM pantry WHERE item = ?", (item,)
        ).fetchone()
        if existing:
            new_qty = existing[0] + quantity
            cursor.execute(
                "UPDATE pantry SET quantity = ?, updated_at = ? WHERE item = ?",
                (new_qty, now, item),
            )
        else:
            cursor.execute(
                "INSERT INTO pantry (item, quantity, updated_at) VALUES (?, ?, ?)",
                (item, quantity, now),
            )
        self.conn.commit()

    def remove_item(self, item: str) -> None:
        item = item.strip().lower()
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM pantry WHERE item = ?", (item,))
        self.conn.commit()

    def get_all_items(self) -> List[dict]:
        cursor = self.conn.cursor()
        rows = cursor.execute("SELECT item, quantity, updated_at FROM pantry").fetchall()
        return [{"item": r[0], "quantity": r[1], "updated_at": r[2]} for r in rows]

    def get_all_items_df(self) -> pd.DataFrame:
        items = self.get_all_items()
        if not items:
            return pd.DataFrame(columns=["item", "quantity", "updated_at"])
        df = pd.DataFrame(items)
        return df

    def get_item_names(self) -> List[str]:
        cursor = self.conn.cursor()
        rows = cursor.execute("SELECT item FROM pantry").fetchall()
        return [r[0] for r in rows]

    def get_last_scan_time(self) -> Optional[str]:
        cursor = self.conn.cursor()
        row = cursor.execute(
            "SELECT updated_at FROM pantry ORDER BY updated_at DESC LIMIT 1"
        ).fetchone()
        return row[0] if row else None

    # Shopping list helpers
    def add_shopping_item(self, item: str) -> None:
        item = item.strip().lower()
        now = datetime.utcnow().isoformat()
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO shopping (item, added_at) VALUES (?, ?)",
            (item, now),
        )
        self.conn.commit()

    def get_shopping_list(self) -> List[str]:
        cursor = self.conn.cursor()
        rows = cursor.execute("SELECT item FROM shopping ORDER BY added_at ASC").fetchall()
        return [r[0] for r in rows]

    def remove_shopping_item(self, item: str) -> None:
        item = item.strip().lower()
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM shopping WHERE item = ?", (item,))
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()
