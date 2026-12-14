package refund

import (
	"fmt"
	"sync"
)

// Store keeps refunds in memory.
type Store struct {
	mu      sync.Mutex
	next    int
	refunds []Refund
}

func NewStore() *Store { return &Store{} }

func (s *Store) Insert(r Refund) Refund {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.next++
	r.ID = fmt.Sprintf("r-%d", s.next)
	s.refunds = append(s.refunds, r)
	return r
}

// ForPayment returns the refunds of one payment in the order they were issued.
func (s *Store) ForPayment(paymentID string) []Refund {
	s.mu.Lock()
	defer s.mu.Unlock()
	var out []Refund
	for _, r := range s.refunds {
		if r.PaymentID == paymentID {
			out = append(out, r)
		}
	}
	return out
}
