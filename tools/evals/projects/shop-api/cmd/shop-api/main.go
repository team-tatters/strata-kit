// Command shop-api serves the shop over HTTP.
package main

import (
	"log"
	"net/http"

	"example.com/shop-api/internal/catalog"
	"example.com/shop-api/internal/order"
	"example.com/shop-api/internal/payment"
	"example.com/shop-api/internal/refund"
)

func main() {
	products := catalog.NewStore(
		catalog.Product{SKU: "mug", Name: "Mug", Price: 1200},
		catalog.Product{SKU: "tee", Name: "T-shirt", Price: 2500},
		catalog.Product{SKU: "cap", Name: "Cap", Price: 1800},
	)
	orders, payments, refunds := order.NewStore(), payment.NewStore(), refund.NewStore()

	catQ := catalog.Query{Store: products}
	ordC, ordQ := order.Command{Store: orders}, order.Query{Store: orders}
	payC, payQ := payment.Command{Store: payments}, payment.Query{Store: payments}
	refC, refQ := refund.Command{Store: refunds}, refund.Query{Store: refunds}

	mux := http.NewServeMux()
	catalog.Routes(mux, catQ)
	order.Routes(mux, order.PlaceOrder{Catalog: catQ, Orders: ordC}, ordC, ordQ)
	payment.Routes(mux, payment.PayOrder{Orders: ordQ, OrderStatus: ordC, Payments: payC}, payQ)
	refund.Routes(mux, refund.IssueRefund{Payments: payQ, OrderStatus: ordC, Refunds: refC, Totals: refQ}, refQ)

	log.Println("shop-api listening on :8080")
	log.Fatal(http.ListenAndServe(":8080", mux))
}
