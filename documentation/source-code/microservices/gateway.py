from flask import Flask, request, jsonify
from common import configure, call

app = configure(Flask(__name__))

@app.get("/")
def home():
    return jsonify(message="Food Ordering API Gateway")

@app.post("/register")
def register():
    return jsonify(call("user", "/register", "POST", request.get_json(silent=True))), 201

@app.get("/menu")
def menu():
    return jsonify(call("menu", "/menu"))

@app.post("/order")
def order():
    return jsonify(call("order", "/order", "POST", request.get_json(silent=True))), 201

@app.get("/orders")
def orders():
    return jsonify(call("order", "/orders"))

@app.post("/payment/<int:order_id>")
def payment(order_id):
    return jsonify(call("payment", f"/payment/{order_id}", "POST"))

@app.post("/delivery/<int:order_id>")
def delivery(order_id):
    return jsonify(call("delivery", f"/delivery/{order_id}", "POST"))

@app.get("/bill/<int:order_id>")
def bill(order_id):
    return jsonify(call("billing", f"/bill/{order_id}"))

if __name__ == "__main__":
    app.run(port=5000)
