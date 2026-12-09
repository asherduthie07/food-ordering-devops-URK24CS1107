from flask import Flask, jsonify
from common import configure, call

app = configure(Flask(__name__))
payments = {}

@app.post("/payment/<int:order_id>")
def pay(order_id):
    order = call("order", f"/order/{order_id}")
    if order_id not in payments:
        payments[order_id] = {"payment": "Paid", "amount": order["total"]}
    return jsonify(message="Payment successful", **payments[order_id])

@app.get("/payment/<int:order_id>")
def get_payment(order_id):
    return jsonify(payments.get(order_id, {"payment": "Pending"}))

if __name__ == "__main__":
    app.run(port=5004, threaded=False)
