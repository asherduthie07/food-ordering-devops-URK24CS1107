from flask import Flask, jsonify
from common import configure

app = configure(Flask(__name__))
menu = {
    1: {"name": "Burger", "price": 100},
    2: {"name": "Pizza", "price": 250},
    3: {"name": "Sandwich", "price": 80},
    4: {"name": "Pasta", "price": 150},
    5: {"name": "French Fries", "price": 70}
}

@app.get("/menu")
def view_menu():
    return jsonify(menu)

@app.get("/menu/<int:food_id>")
def get_food(food_id):
    if food_id not in menu:
        return jsonify(error="Food not found"), 404
    return jsonify(menu[food_id])

if __name__ == "__main__":
    app.run(port=5002, threaded=False)
