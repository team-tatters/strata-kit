// Package payment holds payments captured for orders.
package payment

import (
	"errors"

	"example.com/shop-api/internal/money"
)

var ErrNotFound = errors.New("payment: not found")

// Payment is money captured for one order.
type Payment struct {
	ID      string
	OrderID string
	Amount  money.Amount
}
