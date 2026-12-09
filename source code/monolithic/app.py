from flask import Flask, request, jsonify

app = Flask(__name__)

# Shared data store
users = {}
orders = {}

menu = {
    1: {"name": "Burger", "price": 100},
    2: {"name": "Pizza", "price": 250},
    3: {"name": "Sandwich", "price": 80},
    4: {"name": "Pasta", "price": 150},
    5: {"name": "French Fries", "price": 70}
}


# 1. User Service
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    user_id = len(users) + 1

    users[user_id] = {
        "name": data["name"],
        "address": data["address"]
    }

    return jsonify({
        "message": "User registered successfully",
        "user_id": user_id
    })


# 2. Menu Service
@app.route("/menu", methods=["GET"])
def view_menu():
    return jsonify(menu)


# 3. Order Service
@app.route("/order", methods=["POST"])
def place_order():
    data = request.get_json()

    user_id = data["user_id"]
    food_id = data["food_id"]
    quantity = data["quantity"]

    if user_id not in users:
        return jsonify({"error": "User not found"}), 404

    if food_id not in menu:
        return jsonify({"error": "Food not found"}), 404

    if type(quantity) is not int or quantity <= 0:
        return jsonify({"error": "Invalid quantity"}), 400

    order_id = len(orders) + 1
    total = menu[food_id]["price"] * quantity

    orders[order_id] = {
        "user_id": user_id,
        "food": menu[food_id]["name"],
        "quantity": quantity,
        "total": total,
        "payment": "Pending",
        "status": "Order Placed"
    }

    return jsonify({
        "message": "Order placed successfully",
        "order_id": order_id,
        "total": total
    })


# 4. Payment Service (Simulated)
@app.route("/payment/<int:order_id>", methods=["POST"])
def payment(order_id):
    if order_id not in orders:
        return jsonify({"error": "Order not found"}), 404

    orders[order_id]["payment"] = "Paid"

    return jsonify({
        "message": "Payment successful",
        "amount": orders[order_id]["total"]
    })


# 5. Delivery Service
@app.route("/delivery/<int:order_id>", methods=["POST"])
def delivery(order_id):
    if order_id not in orders:
        return jsonify({"error": "Order not found"}), 404

    if orders[order_id]["payment"] != "Paid":
        return jsonify({"error": "Payment pending"}), 400

    orders[order_id]["status"] = "Out for Delivery"

    return jsonify({
        "message": "Order dispatched successfully",
        "status": orders[order_id]["status"]
    })


# 6. Billing Service
@app.route("/bill/<int:order_id>", methods=["GET"])
def bill(order_id):
    if order_id not in orders:
        return jsonify({"error": "Order not found"}), 404

    return jsonify(orders[order_id])


# View All Orders
@app.route("/orders", methods=["GET"])
def view_orders():
    return jsonify(orders)


# Start Application
if __name__ == "__main__":
    app.run(port=5000)
