# Orders

An order is a list of lines, each a product SKU and a quantity. The unit price is copied from the catalog when the
order is placed, so later catalog changes do not change existing orders.

- An order needs at least one line, and every quantity must be positive.
- An unknown SKU rejects the whole order.
- Status moves only forward: `placed` → `paid` → `refunded`, or `placed` → `cancelled`.
- Only a placed order can be cancelled.

| Endpoint | Does |
|---|---|
| `POST /orders` | place an order from `[{"SKU", "Quantity"}]` |
| `GET /orders/{id}` | read an order |
| `POST /orders/{id}/cancel` | cancel a placed order |
