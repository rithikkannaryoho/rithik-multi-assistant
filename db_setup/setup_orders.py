import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "orders.db"
DB.unlink(missing_ok=True)

ITEMS = [("Laptop bag", 1, 1499), ("Headphones", 1, 2999), ("USB-C cable", 2, 399),
         ("Keyboard", 1, 1899), ("Phone case", 1, 499)]
STATUSES = (["Delivered"] * 8 + ["Shipped"] * 4 + ["Out for delivery"] * 3
            + ["Processing"] * 3 + ["Cancelled"] * 2)

with sqlite3.connect(DB) as c:
    c.execute("""CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, status TEXT NOT NULL,
        ordered_at TEXT NOT NULL, shipped_at TEXT, eta TEXT, total REAL NOT NULL)""")
    c.execute("""CREATE TABLE order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER NOT NULL REFERENCES orders(order_id),
        item_name TEXT NOT NULL, quantity INTEGER NOT NULL, unit_price REAL NOT NULL)""")
    for i, status in enumerate(STATUSES):
        oid = 1030 + i                       # ids 1030-1049; 1042 is "Out for delivery"
        ordered = date(2026, 2, 25) + timedelta(days=i)
        shipped = ordered + timedelta(days=3) if status in ("Delivered", "Shipped", "Out for delivery") else None
        eta = ordered + timedelta(days=6) if status != "Cancelled" else None
        items = [ITEMS[i % 5], ITEMS[(i + 2) % 5]]
        total = sum(q * p for _, q, p in items)
        c.execute("INSERT INTO orders VALUES (?,?,?,?,?,?,?)",
                  (oid, i % 5 + 1, status, str(ordered), str(shipped) if shipped else None,
                   str(eta) if eta else None, total))
        for name, qty, price in items:
            c.execute("INSERT INTO order_items (order_id, item_name, quantity, unit_price) VALUES (?,?,?,?)",
                      (oid, name, qty, price))
print("Done: 20 orders created in orders.db")