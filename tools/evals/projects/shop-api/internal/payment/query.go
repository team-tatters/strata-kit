package payment

// Query reads payments.
type Query struct{ Store *Store }

func (q Query) Get(id string) (Payment, error) { return q.Store.Get(id) }
