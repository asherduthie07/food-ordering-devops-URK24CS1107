# Monolithic implementation

One Flask application serves the storefront and JSON routes on port 5050 by default. The same process handles registration, menu lookup, ordering, simulated payment and dispatch, and billing. The menu is defined in Python. A local SQLite file holds users, orders, and order items. Each order stores its payment and delivery status, and the order items capture the names and prices used when it was placed.

See the [architecture diagram](diagrams/monolithic.md) and [application source](source-code/monolithic/app.py).

## Run locally

Use Python 3.9 or newer and run these commands from the repository root.

```sh
cd documentation/source-code/monolithic
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5050/> to use the storefront. Set `PORT` to change the port or `FOOD_ORDERING_DB` to use a different SQLite path. The default database is `instance/orders.sqlite3` and persists across restarts.

## Try the ordering flow

Add items to the cart, enter a name and delivery address, and place the order. In the order view, select **Pay (simulated)** and then **Simulate dispatch**. The order should show payment as Paid and the status `Out for Delivery`. The bill is available via `GET /bill/<order_id>`.

The storefront submits `POST /checkout` with customer details, an array of items, and a client-generated `checkout_key`. The app writes the customer, order, and items in one SQLite transaction. Repeating a valid checkout with the same key returns the stored order ID and total. An API client can also use `POST /register` followed by `POST /order` for a single menu item.

| Method and path | Purpose |
| --- | --- |
| `GET /` | Render the storefront |
| `GET /menu` | List the catalog of food and prices |
| `POST /register` | Create a customer from `name` and `address` |
| `POST /order` | Place an order from `user_id`, `food_id`, and `quantity` |
| `POST /checkout` | Create a customer and a multi-item order |
| `POST /payment/<order_id>` | Mark the order as paid |
| `POST /delivery/<order_id>` | Dispatch the order after payment |
| `GET /bill/<order_id>` | Read the order details, total, payment, and delivery status |
| `GET /orders` | List orders with their payment and delivery status |
