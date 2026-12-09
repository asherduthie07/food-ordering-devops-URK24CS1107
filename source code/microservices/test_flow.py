# Run against a running application: python test_flow.py
import requests

BASE = "http://127.0.0.1:5000"
def api(method, path, data=None, expected=200):
    r = requests.request(method, BASE + path, json=data, timeout=15)
    assert r.status_code == expected, (r.status_code, r.text)
    print(method, path, r.json())
    return r.json()

user = api("POST", "/register", {"name":"Demo User","address":"Coimbatore"}, 201)
api("GET", "/menu")
order = api("POST", "/order", {"user_id":user["user_id"], "food_id":2, "quantity":2}, 201)
order_id = order["order_id"]
assert order["total"] == 500
api("POST", f"/delivery/{order_id}", expected=400)
api("POST", f"/payment/{order_id}")
api("POST", f"/delivery/{order_id}")
bill = api("GET", f"/bill/{order_id}")
assert bill["payment"] == "Paid" and bill["status"] == "Out for Delivery" and bill["total"] == 500
api("GET", "/orders")
print("PASS: end-to-end food ordering flow")
