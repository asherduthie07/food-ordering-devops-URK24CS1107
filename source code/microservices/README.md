# Food Ordering System – Microservices Architecture

A Python/Flask academic example with six independently running REST services and a gateway. Each stateful service owns its own in-memory data (not a shared database); billing is stateless. Payment and dispatch are simulations. Restarting services loses data, so stop/restart the whole demo together to avoid inconsistent IDs. No authentication, production deployment, or payment integration is included.

## Run

From this folder (Python 3.9+):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_all.py
```

On Windows use `.venv\Scripts\activate` instead. Alternatively, start each of the six `*_service.py` scripts and `gateway.py` in separate terminals. All bind to localhost. Run `python test_flow.py` in another terminal for an integration smoke test. Source syntax was checked, but the Flask runtime test was not executed in the creation environment because Flask was unavailable.

## Services

| Component | Port | Responsibility |
|---|---:|---|
| Gateway | 5000 | Routes client API requests |
| User | 5001 | Register and look up users |
| Menu | 5002 | Food catalog |
| Order | 5003 | Validate user and food, calculate total, store order |
| Payment | 5004 | Verify order, simulate payment |
| Delivery | 5005 | Verify order and payment, dispatch |
| Billing | 5006 | Aggregate order, payment, delivery |

## Postman (all requests go to http://127.0.0.1:5000)

1. POST `/register` with JSON `{"name":"Demo User","address":"Coimbatore"}`.
2. GET `/menu`.
3. POST `/order` with JSON `{"user_id":1,"food_id":2,"quantity":2}` (use the actual returned user ID). Total: 500.
4. POST `/payment/1` (use the actual order ID; no body).
5. POST `/delivery/1` (no body).
6. GET `/bill/1`.
7. GET `/orders` (order-owned records only; use billing to view combined status).

Set Content-Type to application/json for POSTs with a body. Service-to-service calls are HTTP using `requests`; each service runs in a separate process. For independent deployment to other hosts, service base URLs can be set with USER_URL, MENU_URL, ORDER_URL, PAYMENT_URL, DELIVERY_URL and BILLING_URL. The development server is localhost-only by default; deployment would require appropriate binding and a production server.

## Diagram

Open `food-ordering-architecture.drawio` in https://app.diagrams.net/ via File > Open From > Device. The diagram shows the gateway, services, owned stores and REST dependencies.
