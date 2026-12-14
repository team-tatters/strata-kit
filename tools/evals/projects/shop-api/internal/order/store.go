package order

import (
	"fmt"
	"sync"
)

// Store keeps orders in memory.
type Store struct {
	mu     sync.Mutex
	next   int
	orders map[string]Order
}

func NewStore() *Store { return &Store{orders: map[string]Order{}} }

// Insert stores a new order and gives it an ID.
func (s *Store) Insert(o Order) Order {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.next++
	o.ID = fmt.Sprintf("o-%d", s.next)
	s.orders[o.ID] = o
	return o
}

// Get returns an order.
func (s *Store) Get(id string) (Order, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	o, ok := s.orders[id]
	if !ok {
		return Order{}, ErrNotFound
	}
	return o, nil
}

// Update replaces a stored order.
func (s *Store) Update(o Order) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	if _, ok := s.orders[o.ID]; !ok {
		return ErrNotFound
	}
	s.orders[o.ID] = o
	return nil
}
