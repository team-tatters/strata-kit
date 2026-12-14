### What this structure is for

The code is laid out so that its shape is predictable: the same kind of thing is always in the same place under the same kind of name. Three ideas decide where a thing goes.

- **One concern per layer.** Each layer answers one question: what do we compute with, what does stored state look like and how is it read and written, what counts as one piece of work, and how does a request get in.
- **One way in for each kind of dependency.** An outside library, the database, the tables of one domain, another domain and an incoming request each enter the code at exactly one place. When one of them changes, there is one place to change.
- **One owner for stored state.** The stored state of a domain belongs to that domain's data access and changes only through it. The other parts hold no stored state: they give it a common form, or decide which changes belong together.

### Layers

The layer of a file is its **package path** under `internal/`. Each layer has its own directory, and a concern (a domain, or a part of one) is a package inside it. A layer imports only the layers listed for it; the compiler and the import check hold this, not review.

| Layer | Package | May reference |
|---|---|---|
| L1 Component | `internal/kit`; one package per outside technology | nothing of this module |
| LM1 Platform | `internal/platform` | L1 |
| L2 Data service | `internal/dataservice/<concern>` | L1, LM1 — never another `dataservice` package |
| LM2 Coordinate | `internal/coordinate/<concern>` | L2 and below — never another `coordinate` package |
| L3 Use case | `internal/usecase/<concern>` | LM2, L2, L1 — never another `usecase` package |
| Route | `internal/handler`, `cmd/<app>` | L3 |

**L1 Component — parts that do not know this system.** A component knows nothing of this module's concerns or tables, so it could be moved to another module unchanged. There are two kinds.

- *Calculation parts and contract types*: functions that return a result from their arguments, error codes, value types, and the small types concerns show each other. They import no framework, keep no package-level state, and do not reach a store, a file, the network or the clock.
- *Technology parts*: a package that wraps one outside technology — token signing, mail, object storage. It is the one place that technology's library is imported. It may talk to that technology; it imports no package of the layers above.

**LM1 Platform — the common base.** The connection pool, the transaction helper (`WithTx`), configuration, logging setup. It belongs to no concern.

**L2 Data service — the one owner of stored state.** A data service package owns the tables of one concern and is named after that concern (`dataservice/order`, `dataservice/ledger`), not after a table. Tables that serve one concern may share a package; every table has **exactly one owner**, and no other package reads or writes it.

- The store type is lowercase (`store`), so no other package can use it: a use case cannot reach a store even by mistake. Generated query code goes under the package's own `internal/db`.
- `CommandService` creates, updates and deletes; `QueryService` only reads and may return a joined result directly. A command service does not open a transaction; it runs on the transaction it is handed. With several tables in one package, name each table's operations after the table so that each is found by name.
- The type that says what one stored row looks like carries the entity's own name (`Order`), with no `Row`, `Entity` or `Model` suffix; when the specification already gives the type of that table's rows, that type is the entity. The services work on it and may hand it to the layers that call them; it stops before the way in (see Route).
- Types of the concern that are not entities — a read model, a state or result type a service hands upward — are exported from the same package, in `models.go`.
- The schema is kept **one file per table** (`<table>.sql`, or `<table>.hcl`), whatever the grouping in code. The schema files are the list of tables; each names its owning data service.

**LM2 Coordinate — what use cases share.** Use cases never reference each other. When one use case needs what another does, or several need the same combination of data-service operations, that part is not a use case: give it a name, `<Concern>Coordinator` in `coordinate/<concern>`, and let each use case call it. A coordinator owns no state and opens no transaction; it runs on the one its caller opened. Write one only when a second use case needs it.

**L3 Use case — one piece of work.** A use case is where data services come together: it combines them, computes with L1 functions, and shapes the result — it returns a model or a result type. How much one use-case type holds is a judgement by the size and meaning of the work. It decides which changes belong together: the use case opens the transaction with `platform.WithTx` and passes it down. A use case does not call or import another use case: what two of them share goes down into a coordinator.

**Route — the way in for requests.** A handler validates, calls one use case, converts the result and maps errors. What comes in and what goes out are types defined for that purpose, never an entity; a type used only here carries a suffix that tells what comes in from what goes out (`Req` and `Res`, or `Params` and `Result`). A handler imports `usecase` only, so it cannot see a data service or a store.

**Wiring.** `cmd/<app>/main.go` builds everything and passes implementations in. No other place chooses an implementation.

**Building a type.** Outside its own package a type is built through its constructor (`New<Type>(...)`), never by a struct literal. When you add a dependency to a type that others already build, they must go on working unchanged: give the constructor a default for it, or take it from something the type already holds. A field you add must not panic when it was left unset. (A struct literal with a missing field still compiles in Go and fails only when it runs.)

### Other concerns

A `dataservice` package never imports another, a `coordinate` package never imports another, and a `usecase` package never imports another. Go forbids import cycles, so with these rules the dependencies can only point down, and the import check holds them. A use case reaches another concern only downward: through that concern's data service, or through a coordinator both use cases call. Do not pass one use case into another as an interface to get around this — move the shared part into a coordinator.

### Code that is already there

The package rule needs nothing from the project, so in a project with no layout it holds from the first file. Whether a project has a layout is decided by what its code already holds, not by whether files exist.

- **The project already has a layout** when its code already holds, in packages or role files of its own, something that reads or writes a store and something that carries out a piece of work by calling it. Then that layout stands, and so do the project's own rules about who may import whom. New code goes into those places, in the form the existing code of that layer has; a package you add takes the layer of what it does and keeps the same import rules. Do not re-lay existing packages, and do not split an existing data service by table, unless that is the task.
- **The project has no layout** when it holds only an entry file, the contract types it was given, configuration and test tooling — or when everything sits flat in one package. Then lay new code out by the table above; a flat package is not a layout to follow.
- Either way, before the first edit write which of the two it is in `.strata/layer-map.yaml`: for a layout, which existing package or file is which layer and what the project's own documents say about who may import whom; for none, one line saying so. Later sessions read that file and do not decide again.
- The rules that do not depend on the layout hold from the first edit in both cases: one owner per table, no sideways imports, and building a type so that those who already build it go on working.
- **A layout of role files** — one package per domain under `internal/`, with `store.go`, `command.go`, `query.go`, `usecase.go`, `http.go` — keeps these rules: the store is reached only through the package's `Command` and `Query` (never from `usecase.go` or `http.go`, its own package's or another's); only `usecase.go` and `http.go` import another package of the module; a leaf package imports nothing of the module; each exported declaration sits in its role file, and a type that holds another domain's `Query` or `Command` is a use case in `usecase.go`. In `cmd/`, a store goes only into a `Command` or `Query`. `go test ./...` checks them when the profile's check `structcheck-rolefiles` is installed.

### Placing code

Before writing a type or function, decide its package by asking in this order, and take the first yes.

1. Does it handle a request? → `handler`.
2. Does it read or write a table? → the data service that owns that table. A new table goes to the data service of its concern, or to a new one when no concern fits; it gets its own schema file.
3. Does it carry out one piece of work by calling data services, a channel, a clock or another concern? → `usecase/<concern>`. What a second use case also needs → `coordinate/<concern>`.
4. Does it wrap one outside technology and know nothing of the concerns? → a package of its own.
5. Is it handed nothing and does it keep no state? → `internal/kit`.

### Names

- Packages are named after the concern, short, lowercase, singular; the layer is in the path, so the name does not repeat it (`dataservice/order`, not `dataservice/orderdata`).
- Service types carry the role, not the concern: `order.CommandService`, `order.QueryService`; with several tables in a package, `ItemCommandService`, `ItemQueryService`. A coordinator is `<Concern>Coordinator`.
- No `util`, `common`, `helper` or `manager` packages: name a package after what it provides.

### Check

- The import rules run as a check next to `go vet ./...` and `go test ./...`: layer direction, no `dataservice` → `dataservice`, no `coordinate` → `coordinate`, no `usecase` → `usecase`, `handler` → `usecase` only. Install them once: `python3 $STRATA_KIT/tools/install_checks.py . --set MODULE=<module path> --apply` (`depguard` rules for golangci-lint; `--choice depguard-rolefiles` for a project that keeps role files).
- What the store's lowercase name and the package boundary already stop, no check has to: a use case that reaches a store does not compile.
- When a check blocks an import, change the design, not the check. Write no new violation; report one you find.
