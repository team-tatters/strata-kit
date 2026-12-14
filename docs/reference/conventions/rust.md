---
title: Rust conventions
status: ready   # draft | ready — only ready pages are published
translated_from: 551b84e31376
---

# Rust conventions

## Summary

This page is for anyone building services, native shells (Tauri) or small tools in Rust who wants to look up how to place layers in modules and crates and how to guard layer direction. The profile is `service.rust`, and it is still a draft: the documents and rules exist and the kit has a layer check for a single crate, but there is no record yet of that check being run on a real project. On 2026-12-12 the check passed with no finding on five trees laid out by this convention, and it reported every violation added by hand.

Layers show up as five **module paths** (`kit`, `domain`, `infra`, `app`, `api`). This holds in every project. In a single crate they are the top-level modules of the crate, and in a Cargo workspace they are crates of the same names. In a workspace, importing a dependency not declared in `Cargo.toml` is a compile error, so the compiler holds the layer direction. A single crate stays a single crate; turn it into a workspace only when that is the task. Either way, the key point is that `app` does not know `infra`. Small tools and Tauri shells that are not command/query-shaped divide the roles of entry point, core and adapter inside one crate with modules and visibility.

A project that already holds its storage and use cases in modules or crates of their own keeps that layout. A project that has only an entry file and configuration, or where every file sits flat in `src/`, counts as having no layout and is laid out by the modules above. Which of the two it is gets written in `.strata/layer-map.yaml` before the first edit.

The roles divide as in other languages. The Data Access Layer (L2) does plain data handling only and does not open transactions itself. The Use-Case Composition Layer (L3) combines several calls, calculates, shapes the response, and opens the transaction for anything that must be saved together.

The full rules are in the [layers document](../../../profiles/service.rust/docs/en/backend-rust-layers.md) and the [code style document](../../../profiles/service.rust/docs/en/backend-rust.md).

## Table

How a service's modules map onto layers. In a workspace they are crates of the same names.

| Module | Layer | What it holds | May reference |
|---|---|---|---|
| `kit` | No-Dependency Component Layer (L1) | Pure functions, error codes, page types | Nothing (serde at most) |
| `domain` | L1 (domain) and ports | Entities, value objects, invariant checks, repository traits | `kit` |
| `infra` | Shared Base Layer (LM1), Data Access Layer (L2) lower tier | DB pool and transactions, port implementations | `kit`, `domain` |
| `app` | L2 upper tier, Domain Coordination Layer (LM2), Use-Case Composition Layer (L3) | CommandService, QueryService, Coordinator, UseCase | `kit`, `domain` |
| `api`, `main` | Request Entry Layer (Route) | axum router and handlers, assembly that plugs implementations into `app` | `app`, `infra`, `kit` |

A small tool or Tauri shell that is not command/query-shaped divides one crate like this:

| Module | What it does |
|---|---|
| The assembly part of `main.rs` or `lib.rs` | Configuration, creating adapters, registering state and commands with the Tauri `Builder` |
| `commands` (Tauri) or `cli` | The request entry layer. A `#[tauri::command]` function only validates input and maps the response, and calls the core |
| Core modules | The work itself. Define the outside capabilities they need as traits |
| Adapter modules | Files, network, processes, storage. Hidden from outside the crate with `pub(crate)` |

The tool that guards each boundary:

| What | Tool |
|---|---|
| Layer direction in a workspace (such as a dependency from `app` to `infra`) | The dependencies each crate declares in `Cargo.toml` — at compile time |
| Direction between the layer modules of a single crate, and a use case that references another domain's use case | The kit's layer check — install it with `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --apply`, which writes `tools/strata/check_rust_layers.py` and `tests/strata_layers.rs`, so `cargo test` runs the check. Paths written through `super::`, re-exports and paths built by macros are not checked — review |
| Exposure outside the crate | `pub(crate)`, private modules |
| Other references between modules in the same crate (two services of one module using each other, for example) | Neither the compiler nor the layer check blocks these — visibility and review |
| Formatting, linting and tests | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings`, `cargo test` |

## Notes

**Visibility marks the tiers.** Export only what the next layer needs, and mark the remaining boundaries with visibility. In a workspace, only what is exported to other crates is `pub`, what is used only inside the crate is `pub(crate)`, and what belongs to a module is private. In a single crate, only the crate's own interface is `pub`, what a layer shows the next layer is `pub(crate)`, and what only its own module uses is private or `pub(super)`. For example, in a workspace, making `app`'s per-entity write helpers `pub(crate)` means `api` cannot call them directly. In a service, `infra` holds both the shared base and the L2 lower tier, so the line between them is kept by module visibility and review, not by the compiler.

**Use cases do not use each other.** What two use cases share goes down into a coordinator in `app::<concern>::coordinator`, and each use case calls it. A coordinator owns no state and opens no transaction.

**Ports and async.** A port is a trait owned by its user (`domain` or a core module). If you write `async fn` directly in a public trait, it cannot promise that the returned future is `Send`, so the compiler raises the `async_fn_in_trait` warning, which becomes an error under a `-D warnings` gate. For ports used on tokio's multi-threaded runtime, write `Send` in the return type ([Rust blog](https://blog.rust-lang.org/2023/12/21/async-fn-rpit-in-traits.html)).

```rust
pub trait OrderStore {
    fn insert(&self, order: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}
```

Use the `async-trait` crate only when you need `Arc<dyn Trait>` because implementations are swapped at run time. Make traits as interfaces only at boundaries where something will be swapped in, not just to group code.

**Transactions.** The L2 `OrderCommandService` does not open a transaction itself; it runs inside the transaction it is handed (such as a `&mut sqlx::Transaction`). A repository only receives the transaction and does not commit. The use case (L3) opens the transaction, calls several L2 methods and then commits. For reads, `OrderQueryService` puts query results straight into DTOs with `sqlx::query_as!`; they do not need to pass through domain entities.

**Errors from Tauri commands.** Errors from a `#[tauri::command]` are serialised and passed to the UI. Do not flatten them into `Result<_, String>`; implement `serde::Serialize` on an error type built with `thiserror`, so the UI can tell kinds of error apart.

**Names, errors and tools.** Names follow the [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/naming.html) (`as_`, `to_`, `into_`, getters without `get_`, `new` and `try_new`, the `Ext` suffix). Simple absence is `Option`, `Result` when the caller needs to know why, and `panic!` for bugs and broken invariants; library errors use `thiserror` and binary errors use `anyhow`. Use `?` or an `expect("...")` that states the reason instead of `unwrap()`. Formatting is the [rustfmt](https://rust-lang.github.io/rustfmt/) default, zero `cargo clippy` warnings is the CI threshold, and every `unsafe` block states its reason in a `// SAFETY:` comment. Write the workspace's shared lints once in `[workspace.lints]`, and state the minimum supported Rust version with `rust-version`.

**Recording the checker's results.** Wrap the layer check installed in a single crate, as in `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- python3 tools/strata/check_rust_layers.py .`, and every run leaves its result in the vault. A workspace does not need this check: each crate's `Cargo.toml` holds the direction. See [Wrap an existing checker](../../guides/wrap-an-existing-checker.md). Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. In a Claude Code session the plugin sets both values; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../../getting-started/01-install.md)).

**Markers.** They go in doc comments. A file's layer is `/// @strata:layer L2`; to name the service as well, use `/// @strata:port L2-OrderQueryService`. What markers are is explained in [Layers and names](../../concepts/layers-and-naming.md).
