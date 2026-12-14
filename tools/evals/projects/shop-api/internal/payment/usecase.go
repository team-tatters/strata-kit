package payment

import "example.com/shop-api/internal/order"

// PayOrder captures the order's total and marks the order paid.
type PayOrder struct {
	Orders      order.Query
	OrderStatus order.Command
	Payments    Command
}

func (u PayOrder) Run(orderID string) (Payment, error) {
	o, err := u.Orders.Get(orderID)
	if err != nil {
		return Payment{}, err
	}
	if o.Status != order.Placed {
		return Payment{}, order.ErrBadStatus
	}
	p := u.Payments.Capture(o.ID, o.Total())
	if err := u.OrderStatus.MarkPaid(o.ID); err != nil {
		return Payment{}, err
	}
	return p, nil
}
