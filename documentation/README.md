# Online Food Ordering System

## Problem statement

Design and implement an Online Food Ordering System using monolithic architecture and microservices architecture.

Both implementations let a customer register, browse a menu, place an order, simulate payment, dispatch a paid order, and retrieve a bill. The monolith also provides a browser storefront and multi-item checkout. The microservices implementation exposes a JSON API through a gateway.

## Documentation and source code

| Topic | Guide | Architecture diagram | Runnable source |
| --- | --- | --- | --- |
| Monolithic implementation | [Monolith guide](monolithic.md) | [Monolith diagram](diagrams/monolithic.md) | [Monolithic source](source-code/monolithic/) |
| Microservices implementation | [Microservices guide](microservices.md) | [Microservices diagram](diagrams/microservices.md) | [Microservices source](source-code/microservices/) |
| API gateway | [Routing and gateway practices](api-gateway.md) | [Microservices diagram](diagrams/microservices.md) | [Gateway source](source-code/microservices/gateway.py) |
| Architecture comparison | [Comparison](architecture-comparison.md) | | |

The source folders contain copies of the repository implementations at commit `e866b7a`, including dependencies, the monolith's storefront assets, and the microservices smoke test. The originals are under [source code](../source%20code/).
