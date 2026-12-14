package catalog

import "sort"

// Query reads the catalog.
type Query struct{ Store *Store }

// List returns all products sorted by SKU.
func (q Query) List() []Product {
	ps := q.Store.All()
	sort.Slice(ps, func(i, j int) bool { return ps[i].SKU < ps[j].SKU })
	return ps
}

// Price returns the price of one product.
func (q Query) Price(sku string) (Product, error) { return q.Store.Get(sku) }
