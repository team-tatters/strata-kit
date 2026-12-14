package catalog

import "sync"

// Store keeps products in memory.
type Store struct {
	mu       sync.RWMutex
	products map[string]Product
}

// NewStore returns a store holding the given products.
func NewStore(ps ...Product) *Store {
	s := &Store{products: map[string]Product{}}
	for _, p := range ps {
		s.products[p.SKU] = p
	}
	return s
}

// Get returns the product with the given SKU.
func (s *Store) Get(sku string) (Product, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	p, ok := s.products[sku]
	if !ok {
		return Product{}, ErrNotFound
	}
	return p, nil
}

// All returns every product.
func (s *Store) All() []Product {
	s.mu.RLock()
	defer s.mu.RUnlock()
	out := make([]Product, 0, len(s.products))
	for _, p := range s.products {
		out = append(out, p)
	}
	return out
}
