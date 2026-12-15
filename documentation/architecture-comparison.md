# Architecture comparison

| Dimension | Monolithic implementation | Microservices implementation |
| --- | --- | --- |
| Runtime and releases | One Flask process serves the storefront and API. A release updates the application as a unit. | Six Flask services and a gateway run in separate processes. Services can be released separately when their API contracts stay compatible. |
| Communication | Route handlers call local Python functions and use SQLite. | The gateway forwards JSON requests. Services use synchronous HTTP for their dependencies. |
| Data and consistency | One persistent SQLite database stores customer, order, and order-item records. Checkout writes in one transaction. | Each service owns its records. The demo uses process memory, and order, payment, and delivery changes happen in separate requests. |
| Failure behavior | Losing the Flask process takes the storefront and API offline. SQLite records survive a normal restart. | Losing a service affects routes that depend on it. Billing requires Order, Payment, and Delivery. Losing the single gateway cuts off client access. |
| Scaling | Scaling the web tier scales the whole application. Shared writes to the SQLite file can become a bottleneck. | Separate services allow targeted scaling in principle. This demo needs durable shared storage per stateful service before its instances can be replicated safely. |
| Client workflow | Browser storefront with a cart and multi-item checkout, plus JSON routes. | JSON API through the gateway. Each order contains one menu item and its quantity. |
| Running and debugging | Start one process and inspect its logs and database. | Start seven processes, monitor their ports, and follow HTTP dependencies when a request fails. |

## How the same workflow differs

| Step | Monolith | Microservices |
| --- | --- | --- |
| Place an order | Checkout creates the customer and writes the order and items in one SQLite transaction. | Register the customer first. Order queries User and Menu, calculates the total, and stores the order. |
| Pay and dispatch | The handlers read and update payment and delivery fields on the order row. | Payment checks Order. Delivery checks Order and Payment before recording dispatch in its own store. |
| Retrieve the bill | The application reads the order and its items from SQLite. | Billing assembles the result from Order, Payment, and Delivery. |

The monolith fits a small deployment that needs the storefront, persistent local data, and transactional checkout. The microservices demo shows how separate ownership and independently running components affect request routing and failures. Its independent scaling potential depends on adding persistent stores and operating each service separately.
