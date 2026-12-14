import os
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, abort, g, jsonify, render_template, request

app = Flask(__name__)
app.config["DATABASE"] = os.environ.get(
    "FOOD_ORDERING_DB", str(Path(app.instance_path) / "orders.sqlite3")
)

menu = {
    1: {"name": "Burger", "price": 100},
    2: {"name": "Pizza", "price": 250},
    3: {"name": "Sandwich", "price": 80},
    4: {"name": "Pasta", "price": 150},
    5: {"name": "French Fries", "price": 70},
}

menu_details = {
    1: ("🍔", "A stacked burger on a toasted bun."),
    2: ("🍕", "A classic slice of cheesy comfort."),
    3: ("🥪", "Toasted bread with a crisp, fresh filling."),
    4: ("🍝", "Pasta tossed in a rich tomato sauce."),
    5: ("🍟", "Golden fries with a pinch of salt."),
}


def init_db():
    path = app.config["DATABASE"]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                address TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                total INTEGER NOT NULL,
                payment TEXT NOT NULL DEFAULT 'Pending',
                status TEXT NOT NULL DEFAULT 'Order Placed',
                checkout_key TEXT UNIQUE
            );
            CREATE TABLE IF NOT EXISTS order_items (
                order_id INTEGER NOT NULL REFERENCES orders(id),
                name TEXT NOT NULL,
                price INTEGER NOT NULL,
                quantity INTEGER NOT NULL
            );
            """
        )


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.errorhandler(400)
@app.errorhandler(404)
def api_error(error):
    return jsonify(error=error.description), error.code


def json_payload():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, "Send a JSON object")
    return data


def customer_details(data):
    name, address = data.get("name"), data.get("address")
    if not isinstance(name, str) or not isinstance(address, str):
        abort(400, "Enter your name and delivery address")
    name, address = name.strip(), address.strip()
    if not name or not address or len(name) > 120 or len(address) > 500:
        abort(400, "Enter a valid name and delivery address")
    return name, address


def order_item(data):
    if not isinstance(data, dict):
        abort(400, "Invalid order item")
    food_id, quantity = data.get("food_id"), data.get("quantity")
    if type(food_id) is not int or food_id not in menu:
        abort(404, "Food not found")
    if type(quantity) is not int or not 1 <= quantity <= (2**63 - 1) // menu[food_id]["price"]:
        abort(400, "Invalid quantity")
    return menu[food_id]["name"], menu[food_id]["price"], quantity


def create_order(db, user_id, items, checkout_key=None):
    total = sum(price * quantity for _, price, quantity in items)
    order_id = db.execute(
        "INSERT INTO orders (user_id, total, checkout_key) VALUES (?, ?, ?)",
        (user_id, total, checkout_key),
    ).lastrowid
    db.executemany(
        "INSERT INTO order_items (order_id, name, price, quantity) VALUES (?, ?, ?, ?)",
        [(order_id, *item) for item in items],
    )
    return order_id, total


def get_order(order_id):
    if order_id > 2**63 - 1:
        abort(404, "Order not found")
    order = get_db().execute(
        "SELECT id, user_id, total, payment, status FROM orders WHERE id = ?", (order_id,)
    ).fetchone()
    if order is None:
        abort(404, "Order not found")
    return order


def serialize_order(order):
    order = dict(order)
    order_id = order.pop("id")
    items = [
        dict(item)
        for item in get_db().execute(
            "SELECT name, price, quantity FROM order_items WHERE order_id = ?", (order_id,)
        )
    ]
    order["food"] = ", ".join(item["name"] for item in items)
    order["quantity"] = sum(item["quantity"] for item in items)
    if len(items) > 1:
        order["items"] = items
    return order


@app.get("/")
def home():
    return render_template("index.html", menu=menu, details=menu_details)


@app.get("/menu")
def view_menu():
    return jsonify(menu)


@app.post("/register")
def register():
    details = customer_details(json_payload())
    db = get_db()
    with db:
        user_id = db.execute(
            "INSERT INTO users (name, address) VALUES (?, ?)", details
        ).lastrowid
    return jsonify(message="User registered successfully", user_id=user_id)


@app.post("/order")
def place_order():
    data = json_payload()
    user_id = data.get("user_id")
    db = get_db()
    if type(user_id) is not int or not 1 <= user_id <= 2**63 - 1 or db.execute(
        "SELECT id FROM users WHERE id = ?", (user_id,)
    ).fetchone() is None:
        abort(404, "User not found")
    with db:
        order_id, total = create_order(db, user_id, [order_item(data)])
    return jsonify(message="Order placed successfully", order_id=order_id, total=total)


@app.post("/checkout")
def checkout():
    data = json_payload()
    details = customer_details(data)
    items = data.get("items")
    key = data.get("checkout_key")
    if not isinstance(items, list) or not 1 <= len(items) <= len(menu):
        abort(400, "Add items to your cart")
    if not isinstance(key, str) or not 1 <= len(key) <= 64:
        abort(400, "Invalid checkout reference")
    items = [order_item(item) for item in items]
    if any(quantity > 99 for _, _, quantity in items):
        abort(400, "You can order up to 99 of each item")
    if len({name for name, _, _ in items}) != len(items):
        abort(400, "Combine duplicate items before checkout")
    db = get_db()
    with db:
        db.execute("BEGIN IMMEDIATE")
        existing = db.execute(
            "SELECT id, total FROM orders WHERE checkout_key = ?", (key,)
        ).fetchone()
        if existing:
            return jsonify(order_id=existing["id"], total=existing["total"])
        user_id = db.execute(
            "INSERT INTO users (name, address) VALUES (?, ?)", details
        ).lastrowid
        order_id, total = create_order(db, user_id, items, key)
    return jsonify(order_id=order_id, total=total)


@app.post("/payment/<int:order_id>")
def payment(order_id):
    order = get_order(order_id)
    db = get_db()
    with db:
        db.execute("UPDATE orders SET payment = 'Paid' WHERE id = ?", (order_id,))
    return jsonify(message="Payment successful", amount=order["total"])


@app.post("/delivery/<int:order_id>")
def delivery(order_id):
    if get_order(order_id)["payment"] != "Paid":
        abort(400, "Payment pending")
    db = get_db()
    with db:
        db.execute("UPDATE orders SET status = 'Out for Delivery' WHERE id = ?", (order_id,))
    return jsonify(message="Order dispatched successfully", status="Out for Delivery")


@app.get("/bill/<int:order_id>")
def bill(order_id):
    return jsonify(serialize_order(get_order(order_id)))


@app.get("/orders")
def view_orders():
    orders = get_db().execute("SELECT id, user_id, total, payment, status FROM orders")
    return jsonify({order["id"]: serialize_order(order) for order in orders})


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5050")))
