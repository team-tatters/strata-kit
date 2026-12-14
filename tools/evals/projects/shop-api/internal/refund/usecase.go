package refund

import (
	"example.com/shop-api/internal/money"
	"example.com/shop-api/internal/order"
	"example.com/shop-api/internal/payment"
)

// IssueRefund returns money against a payment. When the refunds reach the payment's amount, the order becomes refunded.
type IssueRefund struct {
	Payments    payment.Query
	OrderStatus order.Command
	Refunds     Command
	Totals      Query
}

func (u IssueRefund) Run(paymentID string, amount money.Amount, reason string) (Refund, error) {
	p, err := u.Payments.Get(paymentID)
	if err != nil {
		return Refund{}, err
	}
	r, err := u.Refunds.Record(p.ID, amount, reason)
	if err != nil {
		return Refund{}, err
	}
	if u.Totals.Total(p.ID) >= p.Amount {
		if err := u.OrderStatus.MarkRefunded(p.OrderID); err != nil {
			return Refund{}, err
		}
	}
	return r, nil
}
