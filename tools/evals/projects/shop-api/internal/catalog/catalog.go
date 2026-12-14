// Package catalog holds the products that can be ordered.
package catalog

import (
	"errors"

	"example.com/shop-api/internal/money"
)

// ErrNotFound is returned when a product does not exist.
var ErrNotFound = errors.New("catalog: product not found")

// Product is something the shop sells.
type Product struct {
	SKU   string
	Name  string
	Price money.Amount
}
