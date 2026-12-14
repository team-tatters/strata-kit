# Backend Go — Projection of the Conceptual Model

> Canonical: strata-kit `profiles/backend.go-service/docs/en/backend-go.md` (2026-10-29, DEC-2026-10-29-06 — the layout changed to layer packages on 2026-12-11, DEC-2026-12-11-09)
> Conceptual model: `core/docs/en/architecture/backend-cqrs.md` — the meaning of the layers, the dependency direction, and the ban on same-tier references are defined there. This document only decides how Go expresses them.

## Summary

- The unit of encapsulation in Go is the **package**. So the layers show up as the **package path** under `internal/`: each layer has one directory (`kit`, `platform`, `dataservice`, `coordinate`, `usecase`, `handler`), and one concern (a domain, or a part of one) is one package inside it. Because the layers are packages, the direction is held by the compiler and the import check, not by review.
- The layout that keeps one feature package per domain and shows the layers inside it as **role files** (`store.go`, `command.go`, `query.go`, `usecase.go`, `http.go`) is not the default. It remains only as the layout that a project keeps as it is when it already holds its storage and use cases that way (see "Code that is already there" in the Layout section below).
- Reference stack: standard `net/http` (Go 1.22 pattern routing), `pgx`, `sqlc` (generates typed query functions from SQL), `log/slog`. A framework (gin, echo) is optional and the projection is the same.
- Interfaces are defined **on the consumer side** and kept small ("accept interfaces, return structs"). This is the same as the port-ownership principle of hexagonal architecture. Do not create an interface per struct in advance.
- Boundaries are enforced by the compiler (no import cycles), the `internal/` directory, lowercase identifiers, and `depguard` (golangci-lint).

## Layout

```
cmd/api/main.go                 Route assembly — server start, dependency wiring (hand-written DI). The only place that chooses an implementation
internal/
  kit/                          L1 — pure functions, error codes, value types, the small types concerns show each other (no framework imports)
  platform/                     LM1 — db pool, transaction helper (WithTx), config, logging setup (pgxpool, slog)
  dataservice/
    order/                      L2 — the package that owns the tables of one concern: lowercase store, CommandService, QueryService, entity types
      models.go                 types that are not entities — read models, state and result types a service hands upward
      internal/db/              sqlc-generated output
    ledger/ …
  coordinate/
    payment/                    LM2 — the coordinator that use cases share (only when a second use case needs it)
  usecase/
    order/                      L3 — use case: combines data services, computes, shapes the result, opens the transaction
  handler/                      Route — handler: validation, response conversion, error mapping, imports only usecase
```

| Conceptual layer | In Go | Name | May reference |
|---|---|---|---|
| L1 | `internal/kit`, plus one package per outside technology (token signing, mail, object storage) that wraps it | `PageRequest`, `func Convert(...)` | nothing of this module |
| LM1 | `internal/platform` | `NewPool`, `WithTx` | L1 |
| L2 lower tier | the store of `internal/dataservice/<concern>` — sqlc `Queries` wrapper | `type store struct{ q *db.Queries }` (lowercase: hidden outside the package) | L1, LM1 — never another `dataservice` package |
| L2 upper tier | the service types of the same package | `order.CommandService`, `order.QueryService` (with several tables in one package, `ItemCommandService`, `ItemQueryService`) | same as above |
| LM2 | `internal/coordinate/<concern>` | `PaymentCoordinator` | L2 and below — never another `coordinate` package |
| L3 | `internal/usecase/<concern>` | `type CommandCompositeService struct` | LM2, L2, L1 — never another `usecase` package |
| Route | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` | L3 |

- A data service package is named after the **concern**, not after a table (`dataservice/order`, `dataservice/ledger`). Tables that serve one concern may share a package, but every table has **exactly one owner**, and no other package reads or writes it. The schema is kept **one file per table** (`<table>.sql` or `<table>.hcl`), whatever the grouping in code, and each file names its owning data service.
- The store is a **lowercase type**, so no other package can use it. Code in which a use case reaches a store does not compile. sqlc-generated code is always exported in upper case, so put it in `internal/dataservice/<concern>/internal/db` and hide it with Go's `internal` rule.
- The type that says what one stored row looks like carries the entity's own name (`Order` — no `Row`, `Entity` or `Model` suffix). When the specification already gives the type of that table's rows, that type is the entity. An entity may go up as far as the layers that call the services, and it stops before the way in (Route).
- Neither the compiler nor the import check sees two services in the same package using each other. **The ban on same-tier references is kept by review and the package's tests**: L2 upper-tier types do not hold each other as fields, and `store` does not know the service types.
- Avoid stutter: `order.CommandService`, not `order.OrderService`. The layer is in the path, so the package name does not repeat it (`dataservice/order`, not `dataservice/orderdata`). Do not make `util`, `common`, `helper` or `manager` packages.
- **Code that is already there.** Whether a project has a layout is decided by what its code already holds, not by whether files exist. When something that reads or writes a store and something that carries out a piece of work by calling it are already held in packages or role files of their own, the project has that layout. Then follow that layout and the project's own import rules, and do not re-lay existing packages or split a data service by table (do so only when that is the task). When the project holds only an entry file, the contract types it was given, configuration and test tooling, or when everything sits flat in one package, it has no layout, and code is laid out by the table above. Write which of the two it is in `.strata/layer-map.yaml` before the first edit; later sessions read that file. One owner per table, no sideways imports, and the constructor rule below hold from the first edit in both cases.

## Dependencies and Interfaces

```go
// internal/usecase/order/place.go — L3
type CommandCompositeService struct {
    pool     *pgxpool.Pool
    orders   *orderdata.CommandService          // internal/dataservice/order
    payments *paymentcoord.PaymentCoordinator   // internal/coordinate/payment — a coordinator other use cases also use
}

func NewCommandCompositeService(pool *pgxpool.Pool, orders *orderdata.CommandService, payments *paymentcoord.PaymentCoordinator) *CommandCompositeService {
    return &CommandCompositeService{pool: pool, orders: orders, payments: payments}
}

func (s *CommandCompositeService) PlaceOrder(ctx context.Context, in PlaceOrderInput) (PlaceOrderResult, error) {
    var out PlaceOrderResult
    err := platform.WithTx(ctx, s.pool, func(tx pgx.Tx) error {
        o, err := s.orders.Create(ctx, tx, in.toNew())
        if err != nil { return err }
        out = resultOf(o)
        return s.payments.Authorize(ctx, tx, o.ID, in.Total)
    })
    return out, err
}
```

- A `dataservice` package never imports another, a `coordinate` package never imports another, and a `usecase` package never imports another (L3 ↔ L3 is forbidden). Go forbids import cycles, so with these rules the dependencies can only point down. A use case reaches another concern only downward: it calls that concern's data service, or goes through a coordinator (`<Concern>Coordinator`) that both use cases call. Do not pass one use case into another as an interface to get around this ban — move the shared part down into a coordinator.
- A coordinator owns no state and opens no transaction. It runs inside the transaction its caller opened.
- Do not create an interface per struct in advance. Interfaces exist only at boundaries that need substitution (test doubles, alternative implementations).
- `cmd/<app>/main.go` builds everything and passes implementations in. No other place chooses an implementation.
- Outside its own package a type is built through its constructor (`New<Type>(...)`), not by a struct literal. When you add a dependency to a type that others already build, the existing wiring must go on working unchanged: the constructor gives a default for it, or the type takes it from something it already holds. A field you add must not panic when it was left unset (a struct literal with a missing field still compiles in Go and fails only when it runs).

## Commands and Queries

- Writes: `CommandService` methods do not open a transaction themselves; they run inside the transaction they are handed (they bind their own package's sqlc `Queries` to that transaction). The use case (L3) opens the unit of work with `platform.WithTx` and passes it down (DEC-2026-12-09-11).
- Reads: `QueryService` may return the result of the query functions generated by sqlc (joins included) directly. It does not have to pass through entity types, and such read models go in `models.go`.
- The way in: what a handler takes in and sends out are types defined for that purpose, not entities. A type used only there carries a suffix that tells what comes in from what goes out (`Req` and `Res`, or `Params` and `Result`).

## Enforcement

| What | Tool |
|---|---|
| Layer direction; no imports between packages within each of `dataservice`, `coordinate` and `usecase`; `handler` imports only `usecase`; `kit` imports nothing of this module | `golangci-lint` `depguard` rules (by package path). Install them once: `python3 $STRATA_KIT/tools/install_checks.py . --set MODULE=<module path> --apply`. A project that uses `go-arch-lint` writes the same rules there |
| Import rules of a project that keeps the role-file layout | the same install command with `--choice depguard-rolefiles` |
| Blocking exposure outside the package | lowercase identifiers, `internal/` — no check has to look at it separately |
| Circular dependencies | the compiler |
| References between two services in the same package | no tool — review and the package's tests |
| Formatting and static checks | `gofmt`, `go vet`, `staticcheck` |
| Tests | `go test ./...` (store against a real PG via testcontainers) |

When a check blocks an import, change the design, not the check. The templates and the verification record are in `profiles/backend.go-service/enforcement/README.md`.

## Markers

In Go, the marker goes in the godoc comment without the `@` (`core/rules/naming-convention.yaml` markers.language_format.go, `core/docs/en/conventions/strata-markers.md`):

```go
// strata:port L2-QueryService
type QueryService struct{ … }
```
