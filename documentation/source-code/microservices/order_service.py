from flask import Flask, request, jsonify
from common import configure, call

app = configure(Flask(__name__))
orders = {}

@app.post("/order")
def place_order():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not all(type(data.get(k)) is int and data[k] > 0 for k in ("user_id", "food_id", "quantity")):
        return jsonify(error="Positive integer user_id, food_id and quantity required"), 400
    user_id, food_id, quantity = data["user_id"], data["food_id"], data["quantity"]
    call("user", f"/users/{user_id}")
    food = call("menu", f"/menu/{food_id}")
    order_id = len(orders) + 1
    total = food["price"] * quantity
    orders[order_id] = {"user_id": user_id, "food": food["name"],
                        "quantity": quantity, "total": total}
    return jsonify(message="Order placed successfully", order_id=order_id, total=total), 201

@app.get("/order/<int:order_id>")
def get_order(order_id):
    if order_id not in orders:
        return jsonify(error="Order not found"), 404
    return jsonify(orders[order_id])

@app.get("/orders")
def view_orders():
    return jsonify(orders)

if __name__ == "__main__":
    app.run(port=5003, threaded=False)
