package order

import "example.com/shop-api/internal/catalog"

// Request is one wanted product.
type Request struct {
	SKU      string
	Quantity int
}

// PlaceOrder prices the requested products from the catalog and creates the order.
type PlaceOrder struct {
	Catalog catalog.Query
	Orders  Command
}

func (u PlaceOrder) Run(reqs []Request) (Order, error) {
	lines := make([]Line, 0, len(reqs))
	for _, r := range reqs {
		p, err := u.Catalog.Price(r.SKU)
		if err != nil {
			return Order{}, err
		}
		lines = append(lines, Line{SKU: r.SKU, Quantity: r.Quantity, UnitPrice: p.Price})
	}
	return u.Orders.Create(lines)
}
