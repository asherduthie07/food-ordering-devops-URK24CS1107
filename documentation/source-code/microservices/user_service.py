from flask import Flask, request, jsonify
from common import configure

app = configure(Flask(__name__))
users = {}

@app.post("/register")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not all(isinstance(data.get(k), str) and data[k].strip() for k in ("name", "address")):
        return jsonify(error="Name and address required"), 400
    user_id = len(users) + 1
    users[user_id] = {"name": data["name"], "address": data["address"]}
    return jsonify(message="User registered successfully", user_id=user_id), 201

@app.get("/users/<int:user_id>")
def get_user(user_id):
    if user_id not in users:
        return jsonify(error="User not found"), 404
    return jsonify(users[user_id])

if __name__ == "__main__":
    app.run(port=5001, threaded=False)
