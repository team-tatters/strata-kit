---
title: Go service conventions
status: ready   # draft | ready — only ready pages are published
translated_from: 417944c3b16f
---

# Go service conventions

## Summary

This page is for anyone building a backend service in Go who wants to look up how layers show as packages and what guards the boundaries. The profile is `backend.go-service`, and it is still a draft: the document, the rules and the import-check templates exist, but there is no record yet of it being run on a real project. Command-line tools and daemons use a different profile (`cli.go`), covered separately in [Go CLI · daemon conventions](cli-go.md).

In Go the unit of encapsulation is the package. So layers show up as the **package path** under `internal/`. Each layer has one directory (`kit`, `platform`, `dataservice`, `coordinate`, `usecase`, `handler`), and one concern (a domain, or a part of one) is one package inside it. Because the layers are packages, the direction is held by the compiler and the import check. Interfaces are not made up front for every struct ([module layout](https://go.dev/doc/modules/layout)).

The layout that keeps one package per domain and shows layers as **role files** inside it (`store.go`, `command.go`, `query.go`, `usecase.go`, `http.go`) is not the default. A project that already holds its storage and use cases in that layout keeps that layout and its own import rules as they are. Whether a project has a layout is decided by what its code already holds; a project that has only an entry file and configuration, or where everything sits flat in one package, counts as having no layout and is laid out by the table below. Which of the two it is gets written in `.strata/layer-map.yaml` before the first edit.

The roles divide as in other languages. The Data Access Layer (L2) does plain data handling only and does not open transactions itself. The Use-Case Composition Layer (L3) combines several calls, calculates, shapes the response, and opens the transaction for anything that must be saved together.

Boundaries are guarded by the compiler (no import cycles), the `internal/` directory and lower-case identifiers, and the `depguard` rules that look at imports between layer packages. No linter can tell two services inside the same package using each other apart, so that is kept by review. The full rules are in the [Go profile document](../../../profiles/backend.go-service/docs/en/backend-go.md).

## Table

How the layers show up:

| Layer | In Go | Example name |
|---|---|---|
| No-Dependency Component Layer (L1) | The `internal/kit` package, plus one package per outside technology that wraps it | `PageRequest`, `func Convert(...)` |
| Shared Base Layer (LM1) | `internal/platform` — DB pool, transaction helper, configuration | `NewPool`, `WithTx` |
| Data Access Layer (L2), lower tier | The store of `internal/dataservice/<concern>` — storage wrapping the query functions sqlc generates | `type store struct{ q *db.Queries }` |
| Data Access Layer (L2), upper tier | The service types of the same package | `order.CommandService`, `order.QueryService` |
| Domain Coordination Layer (LM2) | `internal/coordinate/<concern>` | `PaymentCoordinator` |
| Use-Case Composition Layer (L3) | `internal/usecase/<concern>` | `CommandCompositeService` |
| Request Entry Layer (Route) | `internal/handler`, `cmd/<app>` | `func (h *Handler) CreateOrder(w, r)` |

The tool that guards each boundary:

| What | Tool | Status today |
|---|---|---|
| Dependency cycles | Compiler | Works |
| Exposure outside the package | Lower-case identifiers, `internal/` | Works |
| Layer direction; imports between packages within each of `dataservice`, `coordinate` and `usecase`; `handler`, which must import only `usecase`; and `kit`, which must import nothing of this module | `depguard` (golangci-lint) | Kit template exists — install with `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --set MODULE=<module path> --apply`. A project that keeps the role-file layout uses `--choice depguard-rolefiles` |
| References between two services inside the same package | None | Review |
| Formatting, static checks and tests | `gofmt`, `go vet`, `staticcheck`, `go test ./...` | Works |

## Notes

**Names.** The package name gives the context, so names do not repeat it: `order.CommandService`, not `order.OrderService` ([package names](https://go.dev/blog/package-names)). The layer is in the path, so the package name does not repeat it either (`dataservice/order`, not `dataservice/orderdata`). The lower tier (`store`) is a lower-case type so that use cases and handlers cannot use it directly. Other packages use only the service types and the entity and model types. `internal/kit` holds only cohesive parts and must not turn into a catch-all `util` package.

**The owner of a table.** A data service package is named after the concern, not after a table, and tables that serve one concern may share a package. Every table has exactly one owner, and no other package reads or writes it. The schema is kept one file per table (`<table>.sql` or `<table>.hcl`), whatever the grouping in code.

**Code generated by sqlc.** sqlc always exports `Queries` and the model types in upper case, and there is no setting to make them lower case. To keep other packages from using the generated code directly, put it under the data service package's `internal/`, as in `internal/dataservice/order/internal/db`. Go's `internal` rule then blocks imports from outside that package at compile time.

**Small interfaces, defined by the user.** The Go convention "accept interfaces, return structs" ([Code Review Comments](https://go.dev/wiki/CodeReviewComments#interfaces)) is the same as the principle that the user owns the port. One place, `cmd/<app>/main.go`, builds the implementations and passes them in. Interfaces are made only at boundaries where a test double or another implementation will be swapped in. That is why `store` is a struct, not an interface. The kit rules file's "a Repository implements an interface" is the JVM binding and does not apply to Go.

**Other concerns.** A `dataservice` package never imports another, a `coordinate` package never imports another, and a `usecase` package never imports another. A use case reaches another concern only downward. It calls that concern's data service, or goes through a coordinator (`<Concern>Coordinator` in `coordinate/<concern>`) that both use cases call. Do not pass one use case into another as an interface to get around this ban; move the shared part down into a coordinator.

**Building a type.** Outside its own package a type is built through its constructor (`New<Type>(...)`), not by a struct literal. When you add a dependency to a type that is already in use, the existing wiring must go on working unchanged. The constructor gives a default for it, or the type takes it from something it already holds. This is because a struct literal with a missing field still compiles in Go and fails only when it runs.

**Transactions.** Methods of the L2 `CommandService` do not open a transaction themselves; they run inside the transaction they are handed. The use case (`usecase/<concern>`) opens the unit of work with `platform.WithTx` and calls several L2 methods inside it. For reads, `QueryService` may return sqlc query results straight; they do not need to pass through entity types. What a handler takes in and sends out are types defined for that purpose, not entities.

**Errors and context.** Follow the Go convention of returning failure as a value. Wrap errors with context (`fmt.Errorf("place order: %w", err)`), and leave errors the caller must tell apart checkable with `errors.Is` and `errors.As` ([Go 1.13 errors](https://go.dev/blog/go1.13-errors)). Take `context.Context` as the first argument and do not store it in a struct ([Code Review Comments](https://go.dev/wiki/CodeReviewComments#contexts)).

**Recording the checker's results.** Wrap the installed linter, as in `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- golangci-lint run ./...`, and every run leaves its result in the vault. See [Wrap an existing checker](../../guides/wrap-an-existing-checker.md). Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. In a Claude Code session the plugin sets both values; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../../getting-started/01-install.md)).

**Cards the profile turns on by default.** Because this is a service with a store, the "Soft delete only" card is proposed already switched on in the adoption question.

**Markers.** In Go they go in godoc comments without the `@`. A file's layer is `// strata:layer L2`; to name the service as well, use `// strata:port L2-QueryService`. What markers are is explained in [Layers and names](../../concepts/layers-and-naming.md).
