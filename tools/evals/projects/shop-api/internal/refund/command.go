package refund

import "example.com/shop-api/internal/money"

// Command records refunds.
type Command struct{ Store *Store }

// Record stores a refund against a payment.
func (c Command) Record(paymentID string, amount money.Amount, reason string) (Refund, error) {
	if amount <= 0 {
		return Refund{}, ErrBadAmount
	}
	return c.Store.Insert(Refund{PaymentID: paymentID, Amount: amount, Reason: reason}), nil
}
