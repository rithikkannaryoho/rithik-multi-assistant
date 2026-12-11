import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "orders.db"
c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
print("SELECT works:", c.execute("SELECT count(*) FROM orders").fetchone())
try:
    c.execute("DELETE FROM orders")
except sqlite3.Error as e:
    print("DELETE blocked:", type(e).__name__, "-", e)