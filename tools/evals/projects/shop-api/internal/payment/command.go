package payment

import "example.com/shop-api/internal/money"

// Command records payments.
type Command struct{ Store *Store }

// Capture records money taken for an order.
func (c Command) Capture(orderID string, amount money.Amount) Payment {
	return c.Store.Insert(Payment{OrderID: orderID, Amount: amount})
}
