package order

// Query reads orders.
type Query struct{ Store *Store }

func (q Query) Get(id string) (Order, error) { return q.Store.Get(id) }
