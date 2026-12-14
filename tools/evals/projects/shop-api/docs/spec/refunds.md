# Refunds

A refund returns money against a payment. A payment can have several refunds, each with an amount and a free-text
reason.

- The amount must be positive.
- When the refunds of a payment add up to the payment's amount, the order moves to `refunded`.

| Endpoint | Does |
|---|---|
| `POST /payments/{id}/refunds` | issue a refund `{"amount", "reason"}` |
| `GET /payments/{id}/refunds` | list a payment's refunds |
