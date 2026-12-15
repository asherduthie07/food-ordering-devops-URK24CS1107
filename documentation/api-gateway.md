# API gateway practices

The microservices gateway is the client entry point at `http://127.0.0.1:5000`. It forwards requests to the service that owns each operation. The monolith serves its routes directly from the Flask application on port 5050.

## Public routes

| Method and path | Destination | Success status |
| --- | --- | ---: |
| `GET /` | Gateway welcome response | 200 |
| `POST /register` | User | 201 |
| `GET /menu` | Menu | 200 |
| `POST /order` | Order | 201 |
| `GET /orders` | Order | 200 |
| `POST /payment/<order_id>` | Payment | 200 |
| `POST /delivery/<order_id>` | Delivery | 200 |
| `GET /bill/<order_id>` | Billing | 200 |

## Practices in the demo

- **Keep routing explicit.** The gateway lists each public route. Lookup routes such as `GET /users/<user_id>` and `GET /order/<order_id>` are called directly by services.
- **Keep business rules with the owning service.** Order validates the customer and food, Delivery enforces payment before dispatch, and Billing assembles the bill. The gateway forwards JSON requests and responses.
- **Use configurable service addresses.** The shared client reads `USER_URL`, `MENU_URL`, `ORDER_URL`, `PAYMENT_URL`, `DELIVERY_URL`, and `BILLING_URL`. Each defaults to its own localhost port.
- **Set timeouts and preserve service errors.** The shared HTTP helper sets a three-second client timeout on each downstream request. It forwards downstream JSON errors and their HTTP status, and returns JSON with HTTP 503 if a call fails at the transport layer or the response cannot be decoded as JSON.

## Practices for a deployed system

- **Expose the gateway over HTTPS.** Keep service ports reachable only on the internal network. Authenticate requests at the entry point and enforce authorization for order and bill access in the owning services.
- **Bound traffic and request sizes.** Apply rate limits and body-size limits at the gateway. Agree on API contracts and stable error formats with each service.
- **Handle timeouts across the full call chain.** Use end-to-end deadlines and retries with bounded backoff for safe operations. Require durable idempotency keys before automatically retrying state-changing requests such as order creation or payment.
- **Measure and trace requests.** Pass a correlation ID through each call and monitor route latency, error rates, and dependency timeouts. Keep customer details and payment data out of operational logs.
- **Deploy the gateway redundantly.** Use a production server, readiness checks, and multiple gateway instances behind a load balancer to reduce the impact of an instance failure.

The demo uses a single localhost gateway and Flask development servers. The practices above describe how to deploy the gateway with HTTPS, authentication, traffic controls, tracing, and redundancy.
