from flask import Flask, jsonify
from common import configure, call

app = configure(Flask(__name__))
deliveries = {}

@app.post("/delivery/<int:order_id>")
def dispatch(order_id):
    call("order", f"/order/{order_id}")
    payment = call("payment", f"/payment/{order_id}")
    if payment["payment"] != "Paid":
        return jsonify(error="Payment pending"), 400
    deliveries[order_id] = {"status": "Out for Delivery"}
    return jsonify(message="Order dispatched successfully", **deliveries[order_id])

@app.get("/delivery/<int:order_id>")
def get_delivery(order_id):
    return jsonify(deliveries.get(order_id, {"status": "Order Placed"}))

if __name__ == "__main__":
    app.run(port=5005, threaded=False)
