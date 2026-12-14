package refund

import (
	"errors"
	"testing"

	"example.com/shop-api/internal/order"
	"example.com/shop-api/internal/payment"
)

type world struct {
	orders order.Query
	pay    payment.PayOrder
	issue  IssueRefund
}

func newWorld() world {
	os, ps, rs := order.NewStore(), payment.NewStore(), NewStore()
	oc, oq := order.Command{Store: os}, order.Query{Store: os}
	pq := payment.Query{Store: ps}
	return world{
		orders: oq,
		pay:    payment.PayOrder{Orders: oq, OrderStatus: oc, Payments: payment.Command{Store: ps}},
		issue:  IssueRefund{Payments: pq, OrderStatus: oc, Refunds: Command{Store: rs}, Totals: Query{Store: rs}},
	}
}

func (w world) paidOrder(t *testing.T) payment.Payment {
	t.Helper()
	o, err := order.Command{Store: w.orders.Store}.Create([]order.Line{{SKU: "mug", Quantity: 2, UnitPrice: 1200}})
	if err != nil {
		t.Fatal(err)
	}
	p, err := w.pay.Run(o.ID)
	if err != nil {
		t.Fatal(err)
	}
	return p
}

func TestPartialRefundKeepsOrderPaid(t *testing.T) {
	w := newWorld()
	p := w.paidOrder(t)
	if _, err := w.issue.Run(p.ID, 1000, "damaged"); err != nil {
		t.Fatal(err)
	}
	o, _ := w.orders.Get(p.OrderID)
	if o.Status != order.Paid {
		t.Fatalf("status %s", o.Status)
	}
}

func TestFullRefundMarksOrderRefunded(t *testing.T) {
	w := newWorld()
	p := w.paidOrder(t)
	if _, err := w.issue.Run(p.ID, 1400, "first"); err != nil {
		t.Fatal(err)
	}
	if _, err := w.issue.Run(p.ID, 1000, "rest"); err != nil {
		t.Fatal(err)
	}
	o, _ := w.orders.Get(p.OrderID)
	if o.Status != order.Refunded {
		t.Fatalf("status %s", o.Status)
	}
}

func TestRefundNeedsPositiveAmountAndKnownPayment(t *testing.T) {
	w := newWorld()
	p := w.paidOrder(t)
	if _, err := w.issue.Run(p.ID, 0, ""); !errors.Is(err, ErrBadAmount) {
		t.Fatalf("zero amount: %v", err)
	}
	if _, err := w.issue.Run("p-404", 100, ""); !errors.Is(err, payment.ErrNotFound) {
		t.Fatalf("unknown payment: %v", err)
	}
}
