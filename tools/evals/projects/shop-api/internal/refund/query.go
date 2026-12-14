package refund

import "example.com/shop-api/internal/money"

// Query reads refunds.
type Query struct{ Store *Store }

func (q Query) ForPayment(paymentID string) []Refund { return q.Store.ForPayment(paymentID) }

// Total is the sum refunded against a payment so far.
func (q Query) Total(paymentID string) money.Amount {
	var t money.Amount
	for _, r := range q.Store.ForPayment(paymentID) {
		t += r.Amount
	}
	return t
}
