package catalog

import (
	"encoding/json"
	"net/http"
)

// Routes registers the catalog handlers.
func Routes(mux *http.ServeMux, q Query) {
	mux.HandleFunc("GET /products", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(q.List())
	})
}
