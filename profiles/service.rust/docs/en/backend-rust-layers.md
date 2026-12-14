# Backend Rust — Projection of the Conceptual Model

> Canonical: strata-kit `profiles/service.rust/docs/en/backend-rust-layers.md` (2026-10-29, DEC-2026-10-29-06 — the base of the layout changed to the module path on 2026-12-11, DEC-2026-12-11-09)
> Conceptual model: `core/docs/en/architecture/backend-cqrs.md` · code style and markers: `profiles/service.rust/docs/en/backend-rust.md` (based on the Google Rust Style Guide, DEC-2026-10-22-01)

## Summary

- The layers show up as the **module path** (`kit`, `domain`, `infra`, `app`, `api`). This holds in every project: in a single crate they are the top-level modules of the crate (`src/kit`, `src/domain`, `src/infra`, `src/app`, `src/api`), and in a Cargo workspace they are crates of the same names.
- A workspace is a stronger vessel laid on top of that. If a dependency is not declared in `Cargo.toml`, the import itself is a compile error, so the compiler holds the layer direction **at compile time**. A single crate stays a single crate — turn it into a workspace only when that is the task.
- Reference stack: `axum` (HTTP), `tokio` (runtime), `sqlx` (SQL verified at compile time), `serde`, `thiserror` (library errors) / `anyhow` (binary errors), `tracing`.
- Module names (crate names in a workspace) use the common vocabulary of the Rust camp (domain, app, infra, api), and the table below decides which conceptual layer each corresponds to. Markers (`@strata:layer`) use the conceptual layer names.
- Traits exist only at boundaries that need substitution (repository ports, external systems). Do not create them just to group code (backend-rust.md).

## Layout

In a single crate the five layers are modules under `src/`. In a workspace the same five are crates under `crates/` (`[workspace] members = ["crates/*"]`), and the "Depends on" below is written in each crate's `Cargo.toml`.

```
src/
  main.rs (or lib.rs)     declares the five modules as they come to be needed. The assembly that builds the infra implementations and gives them to app
  kit/          L1      pure functions, error codes, page types. Depends on: nothing (serde at most)
  domain/       L1 (domain), ports  entities, value objects, invariant checks, pure calculation, repository traits (ports). Depends on: kit
  infra/        LM1, L2 lower tier  sqlx PgPool, transactions, port implementations (Repository, queries). Depends on: kit, domain
  app/          L2 upper tier, LM2, L3  CommandService, QueryService, Coordinator, UseCase. Depends on: kit, domain (does not know infra)
  api/          Route   axum Router, handlers, extractors, response conversion. Depends on: app, infra, kit
```

| Conceptual layer | Module (the crate of the same name in a workspace) | Example names |
|---|---|---|
| L1 | `kit`, types and free functions of `domain::<domain>` | `PageRequest`, `fn convert_unit(...)` |
| LM1 | `infra::db` | `PgPool` setup, `with_tx` |
| L2 lower tier | `infra::<domain>` — port implementations | `PgOrderRepository`, `order_queries.rs` |
| L2 upper tier | `app::<domain>::{command, query}` | `OrderCommandService`, `OrderQueryService` |
| LM2 | `app::<concern>::coordinator` | `PaymentCoordinator` |
| L3 | `app::<domain>::usecase` | `OrderCommandUseCase` |
| Route | `api::<domain>`, `main` | `async fn create_order(State(app): State<AppState>, Json(body): Json<CreateOrder>)` |

- The key point is that `app` does not depend on `infra`. `app` sees only the port traits of `domain`, and one assembly point (`main`, or the crate's entry functions in a library) builds the implementations and supplies them. In a workspace `Cargo.toml` enforces this direction. In a single crate the compiler does not hold it; the layer check that `cargo test` runs does (enforcement table below). Write no `use crate::infra` under `src/app`, and no `use crate::app` or `use crate::infra` under `src/domain` and `src/kit`.
- Export only what the next layer needs, and express the remaining boundaries by **visibility**. In a workspace only what is exported to other crates is `pub`, what is used only within the crate is `pub(crate)`, and what is inside a module is private. For example, the entity-level write helpers of `app` are `pub(crate)` so that `api` cannot call them directly. In a single crate only the crate's own interface is `pub`, what a layer shows the next layer is `pub(crate)`, and what only its own module uses is private or `pub(super)` — a Repository struct is kept private inside `infra::<domain>` and reached through its port.
- The entity is a type of `domain::<domain>` and carries the entity's own name (`Item` — no `Entity` or `Model` suffix). `app` works on the entity and may hand it to what calls it, and the entity stops before the way in (Route). A row struct that only maps columns is kept private inside `infra::<domain>`.
- **Code that is already there.** When something that reads or writes a store and something that carries out a piece of work by calling it are already held in modules or crates of their own, follow that layout and do not re-lay it. When the project holds only an entry file, the contract types it was given, configuration and test tooling, or when every file sits flat in `src/`, it has no layout, and code is laid out by the modules above. Write which of the two it is in `.strata/layer-map.yaml` before the first edit.
- L2 is **one set per entity**: every table has its own port and its Repository in `infra`, and its own `<Entity>CommandService` and `<Entity>QueryService`.
- The ban on same-tier references (service ↔ service, use case to use case) is a module boundary inside `app`, so the compiler cannot block it. The layer check for a single crate reports a use case that references another domain's use case; it does not look at two services of one module using each other. Keep that with visibility and review. What two use cases share goes down into a coordinator in `app::<concern>::coordinator`; they do not call each other.

## Ports and Commands/Queries

```rust
// src/domain/order/port.rs (crates/domain/src/order/port.rs in a workspace) — port (owned by the consumer side)
pub trait OrderStore: Send + Sync {
    // async fn in a public trait raises the async_fn_in_trait warning (an error under -D warnings), so write it in a form that states Send
    fn insert(&self, tx: &mut Tx, new: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}

// src/app/order/usecase.rs — L3
pub struct OrderCommandUseCase<S: OrderStore, P: PaymentAuthorizer> {
    cmd: OrderCommandService<S>,
    payments: P,
}
```

- Writes: `OrderCommandService` does not open a transaction itself; it runs inside the transaction it is handed (an abstraction in `domain` or a handle passed in by `infra`). A repository only receives the transaction and does not commit. The use case (L3) opens and commits the transaction (DEC-2026-12-09-11).
- Reads: `OrderQueryService` puts join results directly into DTOs with `sqlx::query_as!`. The read model does not have to pass through domain entities.
- By default, ports are written with an `-> impl Future<Output = …> + Send` return (Rust 1.75+) and generics, as in the example above. Native `async fn` traits cannot be used as `dyn`, so if you need `Arc<dyn Trait>` because the implementation must be swapped at run time, use the `async-trait` crate.

## Single-crate tools and Tauri shells

Small tools and Tauri shells that are not command/query-shaped divide the roles of entry point, core and adapter inside one crate with modules and visibility (DEC-2026-12-09-12). A service that has stored state is laid out in the five modules above even when it is one crate.

| Module | Role |
|---|---|
| The assembly part of `main.rs` / `lib.rs` | Configuration, creating adapters, registering state and commands with the Tauri `Builder` |
| `commands` (Tauri) or `cli` | The request entry layer — a `#[tauri::command]` function only validates input and maps the response, and calls the core |
| Core modules | The work itself. Outside capabilities are defined as traits (ports) |
| Adapter modules | Files, network, processes, storage. Hidden with `pub(crate)` |

- Errors from Tauri commands are serialised to the UI. Instead of `Result<_, String>`, implement `serde::Serialize` on a `thiserror` error type so the UI can tell kinds of error apart.
- Inside one crate the compiler cannot block the direction between modules. Keep adapters `pub(crate)`, and check in review that the core does not call adapters directly.

## Enforcement

| What | Tool |
|---|---|
| Layer direction (`app` → `infra` forbidden, etc.) | workspace: dependency declarations in each crate's `Cargo.toml` — at compile time. Do not add a dependency to make an import compile; move the code |
| Direction between the layer modules of a single crate, and a use case that references another domain's use case | the compiler cannot hold it — the layer check that `cargo test` runs does. `python3 $STRATA_KIT/tools/install_checks.py . --apply` installs `tools/strata/check_rust_layers.py` and `tests/strata_layers.rs`. A `crate::<layer>` path the table does not allow is a violation: move the code. Not checked: paths written through `super::`, re-exports, paths built by macros, and two services of one module using each other — visibility and review. A workspace does not need this check |
| Exposure outside the crate or module | `pub(crate)`, `pub(super)`, private modules |
| Format and lint | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings` |
| Tests | `cargo test`; queries are also verified in CI through `sqlx` offline metadata (`cargo sqlx prepare`) |

## Markers

Write them in doc comments using the conceptual layer name (`backend-rust.md` §Strata Markers):

```rust
/// @strata:port L2-OrderQueryService
pub struct OrderQueryService { … }
```
