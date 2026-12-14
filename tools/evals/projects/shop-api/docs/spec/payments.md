# Payments

Paying an order captures its total in one payment and marks the order paid. There is no payment provider: capture
always succeeds.

- Only a placed order can be paid.
- One payment per order.

| Endpoint | Does |
|---|---|
| `POST /orders/{id}/pay` | capture the order's total |
| `GET /payments/{id}` | read a payment |
