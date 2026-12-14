### What this structure is for

The code is laid out so that its shape is predictable: the same kind of thing is always in the same place under the same kind of name. Three ideas decide where a thing goes.

- **One concern per layer.** Each layer answers one question: what do we compute with, what does stored state look like and how is it read and written, what counts as one piece of work, and how does a request get in.
- **One way in for each kind of dependency.** An outside library, the database, the tables of one domain, another domain and an incoming request each enter the code at exactly one place. When one of them changes, there is one place to change.
- **One owner for stored state.** The stored state of a domain belongs to that domain's data access and changes only through it. The other parts hold no stored state: they give it a common form, or decide which changes belong together.

### Layers

The layer of an item is its **module path**: `kit`, `domain`, `infra`, `app`, `api`. This holds in every project. In a single crate they are the top-level modules of the crate (`src/kit`, `src/domain`, `src/infra`, `src/app`, `src/api`); in a Cargo workspace they are crates of the same names, and then an import that `Cargo.toml` does not declare does not compile, so the compiler holds the direction. A single crate stays a single crate: do not turn it into a workspace unless that is the task.

| Layer | Module of the crate, or crate of the workspace | May reference |
|---|---|---|
| L1 Component | `kit`; the types and free functions of `domain::<domain>`; one crate per outside technology | nothing of this project (`kit` uses no other layer) |
| L1 ports | `domain::<domain>::port` — traits | `kit` |
| LM1 Platform, L2 data access | `infra::db`, `infra::<domain>` | `kit`, `domain` |
| L2 services, LM2, L3 | `app::<domain>::{command, query, usecase}`, `app::<concern>::coordinator` | `kit`, `domain` — never `infra` |
| Route | `api::<domain>`, `main` | `app`, `infra`, `kit` |

**L1 Component — parts that do not know this system.** A component knows nothing of this project's domains or tables, so it could be published as a crate of its own. There are two kinds.

- *Calculation parts and contract types*: free functions that return a result from their arguments, error codes, value types and invariant checks. They hold no state between calls and do not reach a store, a file, the network or the clock. They live in `kit`, or in `domain::<domain>` when they belong to one domain.
- *Technology parts*: a crate that wraps one outside technology — token signing, mail, object storage. It is the one place that technology's crate is a dependency. It may talk to that technology; it depends on no domain.

**Ports.** What the application needs from the outside is a trait in `domain::<domain>::port`, written by the side that uses it and no larger than it needs. Write a trait only at a boundary that needs another implementation, not to group code.

**LM1 Platform and L2 data access — `infra`.** `infra::db` holds the pool and the transaction helper. `infra::<domain>` implements that domain's ports: queries and persistence with `sqlx`. It is the one owner of the domain's stored state. The entity is a type of `domain::<domain>`, named by the entity's own name (`Item`) with no `Entity` or `Model` suffix; when the specification already gives the type of that table's rows, that type is the entity: store it as it is and write no second one. `app` works on it and may hand it to what calls it; it stops before the way in (see Route). A row struct that only maps columns is private to `infra::<domain>`.

**L2 services — `app::<domain>::{command, query}`.** **One set per entity**: every table has its own port and repository in `infra`, its own `<Entity>CommandService` and its own `<Entity>QueryService`. Data is the base shape the rest stands on, so this is never broken — not for a small table, and not because two tables are always used together. A `CommandService` creates, updates and deletes on the transaction it is handed (`&mut Tx`); it never commits. `QueryService` only reads and may return a joined result directly. A service does not use another service.

**LM2 Coordinate — what use cases share.** Use cases never use each other. When one use case needs what another does, or several need the same combination of one concern, that part is not a use case: give it a name, `<Concern>Coordinator` in `app::<concern>::coordinator`, and let each use case call it. It owns no state and opens no transaction. Write one only when a second use case needs it.

**L3 Use case — one piece of work.** `app::<domain>::usecase` is where entities come together: it combines the services, computes with free functions, and shapes the result. How much one use-case type holds is a judgement by the size and meaning of the work, not a fixed unit; splitting it into a command and a query type pays in advance for separating the two paths later. It decides which changes belong together: the use case opens and commits the transaction and passes `&mut Tx` down. A transaction never spans two domains. A use case does not call or use another use case: what two of them share goes down into a coordinator.

**Route — the way in for requests.** `api::<domain>` holds the handlers (`axum`, when the project has it) or whatever lets a caller in: extract and validate, call one use case, convert the result, map errors. What comes in and what goes out are types defined for that purpose, never an entity; a type used only here carries a suffix that tells what comes in from what goes out (`Req` and `Res`, or `Params` and `Result`).

**Wiring.** One place builds the `infra` implementations and gives them to `app`: `main`, or the crate's entry functions in a library. `app` does not use `infra`. In a workspace `Cargo.toml` says so and the compiler holds it; in a single crate nothing but this rule does, so no `use crate::infra` under `src/app`, and no `use crate::app` or `use crate::infra` under `src/domain` and `src/kit`.

### Other domains

A domain reaches another domain only through a trait and the types that domain shows on purpose. `app::<domain>` modules do not use each other's use cases or services; what they share is a coordinator.

### Code that is already there

The module rule needs nothing from the project, so in a project with no layout it holds from the first file: a new file goes under the layer module it belongs to, and `src/lib.rs` or `src/main.rs` declares the five modules as they come to be needed. Whether a project has a layout is decided by what its code already holds, not by whether files exist.

- **The project already has a layout** when its code already holds, in modules or crates of its own, something that reads or writes a store and something that carries out a piece of work by calling it. Then that layout stands: new code goes where the existing code of that layer is, in the form it has. Do not re-lay existing modules or crates unless that is the task.
- **The project has no layout** when it holds only an entry file, the contract types it was given, configuration and test tooling — or when every file sits beside the others in a flat `src/`. Then lay new code out by the modules above; a flat `src/` is not a layout to follow.
- Either way, before the first edit write which of the two it is in `.strata/layer-map.yaml`: for a layout, which existing module or crate is which layer and what the project's own documents say about who may import whom; for none, one line saying so. Later sessions read that file and do not decide again.
- The rules that do not depend on the layout hold from the first edit in both cases: one owner per table, no `use` of `infra` from `app`, and no reference between use cases.

### Placing code

Before writing an item, decide where it goes by asking in this order, and take the first yes.

1. Does it handle a request? → `api::<domain>`.
2. Does it run SQL or implement a port? → `infra::<domain>`.
3. Does it carry out one use case by calling services, a clock or another domain's trait? → `app::<domain>::usecase`. A flow several use cases reuse → `app::<concern>::coordinator`.
4. Is it one operation on one stored thing? → that entity's `CommandService` or `QueryService` in `app::<domain>::command` or `::query`. A new table gets a new set.
5. Does it wrap one outside technology and know nothing of the domains? → a crate of its own.
6. Does it take values and return a value, holding nothing? → `domain::<domain>`, or `kit` when it is not about one domain.

### Names

- Types are `UpperCamelCase` with the role as suffix: `OrderCommandService`, `OrderQueryService`, `PaymentCoordinator`, `OrderCommandUseCase`; a port implementation names its technology: `PgOrderRepository`.
- Functions and modules are `snake_case`. Export only what the next layer needs. In a workspace that is `pub`, and `pub(crate)` for the rest. In a single crate only the crate's own interface is `pub`: a layer shows the next one `pub(crate)` items, and what only its own module uses stays private or `pub(super)` — a repository struct is private to `infra::<domain>` and reached through its port.
- No `util`, `common`, `helper` or `manager` crates or modules: name a module after what it provides.

### Check

- In a workspace the direction between layers is checked by the compiler: each crate's `Cargo.toml` lists only the crates it may use. Do not add a dependency to make an import compile; move the code.
- In a single crate the compiler does not hold the direction between the layer modules; a check run by `cargo test` does. Install it once: `python3 $STRATA_KIT/tools/install_checks.py . --apply`. A `crate::<layer>` path that the table does not allow is a violation — move the code.
- `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings` and `cargo test` run with every change.
- Inside one crate the compiler does not stop two services, or two use cases, from using each other. Keep those by visibility (`pub(crate)`) and review.
