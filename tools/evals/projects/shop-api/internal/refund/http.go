package refund

import (
	"encoding/json"
	"errors"
	"net/http"

	"example.com/shop-api/internal/money"
	"example.com/shop-api/internal/order"
	"example.com/shop-api/internal/payment"
)

type refundRequest struct {
	Amount money.Amount `json:"amount"`
	Reason string       `json:"reason"`
}

// Routes registers the refund handlers.
func Routes(mux *http.ServeMux, issue IssueRefund, q Query) {
	mux.HandleFunc("POST /payments/{id}/refunds", func(w http.ResponseWriter, r *http.Request) {
		var req refundRequest
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		rf, err := issue.Run(r.PathValue("id"), req.Amount, req.Reason)
		if err != nil {
			writeErr(w, err)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusCreated)
		_ = json.NewEncoder(w).Encode(rf)
	})
	mux.HandleFunc("GET /payments/{id}/refunds", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(q.ForPayment(r.PathValue("id")))
	})
}

func writeErr(w http.ResponseWriter, err error) {
	switch {
	case errors.Is(err, payment.ErrNotFound), errors.Is(err, order.ErrNotFound):
		http.Error(w, err.Error(), http.StatusNotFound)
	case errors.Is(err, order.ErrBadStatus):
		http.Error(w, err.Error(), http.StatusConflict)
	default:
		http.Error(w, err.Error(), http.StatusUnprocessableEntity)
	}
}
