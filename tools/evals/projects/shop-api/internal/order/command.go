package order

// Command changes orders.
type Command struct{ Store *Store }

// Create stores a new order from priced lines.
func (c Command) Create(lines []Line) (Order, error) {
	if len(lines) == 0 {
		return Order{}, ErrEmpty
	}
	for _, l := range lines {
		if l.Quantity <= 0 {
			return Order{}, ErrBadQuantity
		}
	}
	return c.Store.Insert(Order{Lines: lines, Status: Placed}), nil
}

// MarkPaid moves a placed order to paid.
func (c Command) MarkPaid(id string) error { return c.move(id, Placed, Paid) }

// Cancel moves a placed order to cancelled.
func (c Command) Cancel(id string) error { return c.move(id, Placed, Cancelled) }

// MarkRefunded moves a paid order to refunded.
func (c Command) MarkRefunded(id string) error { return c.move(id, Paid, Refunded) }

func (c Command) move(id string, from, to Status) error {
	o, err := c.Store.Get(id)
	if err != nil {
		return err
	}
	if o.Status != from {
		return ErrBadStatus
	}
	o.Status = to
	return c.Store.Update(o)
}
