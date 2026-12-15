# Monolithic architecture diagram

```mermaid
flowchart LR
    Browser["Browser storefront"]
    Client["JSON API client"]
    subgraph Monolith["One Flask process · port 5050"]
        Routes["HTML and JSON routes"]
        Features["Registration, checkout, orders,<br/>payment, delivery, and billing"]
        Menu["In-code menu"]
        Routes --> Features
        Features --> Menu
        Routes --> Menu
    end
    Database[("SQLite<br/>users, orders, order_items")]
    Browser -->|"HTTP"| Routes
    Client -->|"HTTP"| Routes
    Features -->|"Local reads and writes"| Database
```

The storefront submits a checkout request to the same Flask application that renders the page. The application handles the transaction and reads the resulting order, payment, and delivery status from SQLite. See the [monolith guide](../monolithic.md).
