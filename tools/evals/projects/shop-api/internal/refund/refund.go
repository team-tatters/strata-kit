// Package refund holds money returned against a payment.
package refund

import (
	"errors"

	"example.com/shop-api/internal/money"
)

var (
	ErrNotFound  = errors.New("refund: not found")
	ErrBadAmount = errors.New("refund: amount must be positive")
)

// Refund is money returned against one payment. A payment can have several.
type Refund struct {
	ID        string
	PaymentID string
	Amount    money.Amount
	Reason    string
}
