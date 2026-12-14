package order

import (
	"errors"
	"testing"

	"example.com/shop-api/internal/catalog"
)

func newPlace() (PlaceOrder, Command) {
	cat := catalog.Query{Store: catalog.NewStore(catalog.Product{SKU: "mug", Price: 1200}, catalog.Product{SKU: "tee", Price: 2500})}
	cmd := Command{Store: NewStore()}
	return PlaceOrder{Catalog: cat, Orders: cmd}, cmd
}

func TestPlaceOrderPricesFromCatalog(t *testing.T) {
	place, _ := newPlace()
	o, err := place.Run([]Request{{SKU: "mug", Quantity: 2}, {SKU: "tee", Quantity: 1}})
	if err != nil {
		t.Fatal(err)
	}
	if o.Total() != 4900 || o.Status != Placed {
		t.Fatalf("got total %v status %s", o.Total(), o.Status)
	}
}

func TestPlaceOrderRejectsUnknownAndEmpty(t *testing.T) {
	place, _ := newPlace()
	if _, err := place.Run([]Request{{SKU: "nope", Quantity: 1}}); !errors.Is(err, catalog.ErrNotFound) {
		t.Fatalf("unknown sku: %v", err)
	}
	if _, err := place.Run(nil); !errors.Is(err, ErrEmpty) {
		t.Fatalf("empty: %v", err)
	}
	if _, err := place.Run([]Request{{SKU: "mug", Quantity: 0}}); !errors.Is(err, ErrBadQuantity) {
		t.Fatalf("zero quantity: %v", err)
	}
}

func TestCancelOnlyWhenPlaced(t *testing.T) {
	place, cmd := newPlace()
	o, _ := place.Run([]Request{{SKU: "mug", Quantity: 1}})
	if err := cmd.MarkPaid(o.ID); err != nil {
		t.Fatal(err)
	}
	if err := cmd.Cancel(o.ID); !errors.Is(err, ErrBadStatus) {
		t.Fatalf("cancel paid order: %v", err)
	}
}
