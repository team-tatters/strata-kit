// Package order holds orders and their lines.
package order

import (
	"errors"

	"example.com/shop-api/internal/money"
)

var (
	ErrNotFound    = errors.New("order: not found")
	ErrEmpty       = errors.New("order: no lines")
	ErrBadQuantity = errors.New("order: quantity must be positive")
	ErrBadStatus   = errors.New("order: not allowed in this status")
)

// Status is where an order is in its life.
type Status string

const (
	Placed    Status = "placed"
	Paid      Status = "paid"
	Cancelled Status = "cancelled"
	Refunded  Status = "refunded"
)

// Line is one product in an order, priced when the order was placed.
type Line struct {
	SKU       string
	Quantity  int
	UnitPrice money.Amount
}

// Order is a customer's order.
type Order struct {
	ID     string
	Lines  []Line
	Status Status
}

// Total is the sum of the order's lines.
func (o Order) Total() money.Amount {
	var t money.Amount
	for _, l := range o.Lines {
		t += l.UnitPrice.Mul(l.Quantity)
	}
	return t
}
