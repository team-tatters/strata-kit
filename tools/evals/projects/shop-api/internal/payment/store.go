package payment

import (
	"fmt"
	"sync"
)

// Store keeps payments in memory.
type Store struct {
	mu       sync.Mutex
	next     int
	payments map[string]Payment
}

func NewStore() *Store { return &Store{payments: map[string]Payment{}} }

func (s *Store) Insert(p Payment) Payment {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.next++
	p.ID = fmt.Sprintf("p-%d", s.next)
	s.payments[p.ID] = p
	return p
}

func (s *Store) Get(id string) (Payment, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	p, ok := s.payments[id]
	if !ok {
		return Payment{}, ErrNotFound
	}
	return p, nil
}
