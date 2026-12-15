# Microservices implementation

A Flask API gateway accepts client requests on port 5000. Six Flask services run as separate processes. They communicate through synchronous HTTP calls using the shared `common.py` helper.

| Component | Port | Responsibility and data |
| --- | ---: | --- |
| API gateway | 5000 | Route public JSON requests |
| User | 5001 | Register and look up customers in an in-memory dictionary |
| Menu | 5002 | Serve a hard-coded food catalog |
| Order | 5003 | Validate customers and menu items, calculate totals, and keep orders in memory |
| Payment | 5004 | Read the order total and store simulated payments in memory |
| Delivery | 5005 | Check the order and payment status, then store simulated dispatches in memory |
| Billing | 5006 | Read order, payment, and delivery data and return one bill |

See the [architecture diagram](diagrams/microservices.md), [API gateway guide](api-gateway.md), and [service source](source-code/microservices/).

## Run locally

Use Python 3.9 or newer and run these commands from the repository root.

```sh
cd documentation/source-code/microservices
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_all.py
```

The launcher starts the gateway and all six services. `Ctrl+C` stops the group. Restart the whole group for a fresh demo. Restarting an individual stateful service clears its records while the other processes retain theirs, so references may become inconsistent.

## Try the ordering flow

Send requests to <http://127.0.0.1:5000/>. Use `Content-Type: application/json` for requests with a JSON body.

1. Send `POST /register` with `{"name":"Demo User","address":"Coimbatore"}`. Save the returned `user_id`.
2. Send `GET /menu` to list the available items.
3. Send `POST /order` with `{"user_id":1,"food_id":2,"quantity":2}`, substituting the returned user ID. Two pizzas total 500. Save the returned `order_id`.
4. Send `POST /payment/<order_id>` to simulate payment.
5. Send `POST /delivery/<order_id>` to simulate dispatch. Before payment, dispatch returns HTTP 400.
6. Send `GET /bill/<order_id>` to confirm the total, `Paid` payment status, and `Out for Delivery` dispatch status. `GET /orders` lists the order service's own records.

With the services running, open another terminal, activate the same virtual environment, and run `python test_flow.py` from the microservices source folder to exercise this flow.
