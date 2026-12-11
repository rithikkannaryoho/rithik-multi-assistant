import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[2] / "orders.db"


def _query(statement, params):
    """Read-only connection and parameterised SQL: values are never joined into the text."""
    conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True, timeout=3)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in conn.execute(statement, params).fetchall()]
    finally:
        conn.close()


def get_order_status(order_id):
    try:
        oid = int(order_id)
    except (TypeError, ValueError):
        return {"error": f"'{order_id}' is not a valid order id. It must be a number."}
    try:
        rows = _query("SELECT order_id, customer_id, status, ordered_at, shipped_at, eta, total "
                      "FROM orders WHERE order_id = ?", (oid,))
        if not rows:
            return {"error": f"Order {oid} was not found."}
        items = _query("SELECT item_name, quantity, unit_price FROM order_items "
                       "WHERE order_id = ? ORDER BY id", (oid,))
    except sqlite3.Error:
        return {"error": "The order database is unavailable. Please try again later."}
    result = rows[0]
    result["items"] = items
    return result


def get_customer_orders(customer_id):
    try:
        cid = int(customer_id)
    except (TypeError, ValueError):
        return {"error": f"'{customer_id}' is not a valid customer id. It must be a number."}
    try:
        rows = _query("SELECT order_id, status, ordered_at, total FROM orders "
                      "WHERE customer_id = ? ORDER BY ordered_at DESC LIMIT 20", (cid,))
    except sqlite3.Error:
        return {"error": "The order database is unavailable. Please try again later."}
    if not rows:
        return {"error": f"No orders found for customer {cid}."}
    return {"customer_id": cid, "orders": rows}


# The model can only pick one of these tools and fill in an integer. It never writes SQL.
TOOLS = [
    {"type": "function", "function": {
        "name": "get_order_status",
        "description": "Get the status, dates, total and items of one order by order id.",
        "parameters": {"type": "object", "properties": {"order_id": {"type": "integer"}},
                       "required": ["order_id"]}}},
    {"type": "function", "function": {
        "name": "get_customer_orders",
        "description": "List the recent orders of a customer by customer id.",
        "parameters": {"type": "object", "properties": {"customer_id": {"type": "integer"}},
                       "required": ["customer_id"]}}},
]

FUNCTIONS = {"get_order_status": get_order_status, "get_customer_orders": get_customer_orders}