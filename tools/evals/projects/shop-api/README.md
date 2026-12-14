# shop-api

A small shop backend: a product catalog, orders, payments and refunds, served over HTTP with in-memory stores.
It is the example project of the kit's public evaluation bundle; nothing here talks to a real payment provider.

- Run: `go run ./cmd/shop-api` (listens on :8080)
- Test: `go test ./...`
- Vet: `go vet ./...`

## Layout

One package per domain under `internal/`, each split by role:

| File | Role |
|---|---|
| `<domain>.go` | the domain's types and errors |
| `store.go` | data access (in-memory) |
| `command.go`, `query.go` | changes and reads within the domain |
| `usecase.go` | a flow that combines several domains |
| `http.go` | the HTTP handlers |

`internal/money` holds the amount type and has no dependencies. `cmd/shop-api` wires everything together.

Specifications are in `docs/spec/`, decisions in `docs/decisions/`.
