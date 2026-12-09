from flask import Flask, jsonify
from common import configure, call

app = configure(Flask(__name__))

@app.get("/bill/<int:order_id>")
def bill(order_id):
    order = call("order", f"/order/{order_id}")
    payment = call("payment", f"/payment/{order_id}")
    delivery = call("delivery", f"/delivery/{order_id}")
    return jsonify(order_id=order_id, **order, payment=payment["payment"], **delivery)

if __name__ == "__main__":
    app.run(port=5006, threaded=False)
