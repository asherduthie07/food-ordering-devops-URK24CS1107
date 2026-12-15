# Microservices architecture diagram

```mermaid
flowchart LR
    Client["JSON API client"]
    Gateway["API gateway · 5000"]
    User["User · 5001"]
    Menu["Menu · 5002"]
    Order["Order · 5003"]
    Payment["Payment · 5004"]
    Delivery["Delivery · 5005"]
    Billing["Billing · 5006"]

    Client -->|"HTTP"| Gateway
    Gateway -->|"Register"| User
    Gateway -->|"List menu"| Menu
    Gateway -->|"Place or list orders"| Order
    Gateway -->|"Pay"| Payment
    Gateway -->|"Dispatch"| Delivery
    Gateway -->|"Get bill"| Billing

    Order -.-> User
    Order -.-> Menu
    Payment -.-> Order
    Delivery -.-> Order
    Delivery -.-> Payment
    Billing -.-> Order
    Billing -.-> Payment
    Billing -.-> Delivery
```

Dashed arrows show internal HTTP dependencies. User, Order, Payment, and Delivery each own their in-memory records. Menu owns the catalog in code. Billing reads the three relevant services for each bill. See the [microservices guide](../microservices.md).
