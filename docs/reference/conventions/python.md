---
title: Python conventions (proposal)
status: ready   # draft | ready — only ready pages are published
translated_from: c0b66643071f
---

# Python conventions (proposal)

## Summary

This page is for anyone who wants to try applying strata-kit's layer principles to a Python project. **The kit has no Python profile yet.** There is no detection rule for the wizard to recognise a Python project, no layer checker template, no Python mapping in the layer rules file and no marker format. This page is a first proposal that carries the principles of the other language profiles over to Python. To become part of the kit it needs a profile document, a checker template and a decision adopting them. Until then, Python projects start with the `core.generic` profile, which uses only the shared guidance.

The roles divide as in other languages. The Data Access Layer (L2) does plain data handling only and does not open transactions itself. The Use-Case Composition Layer (L3) combines several calls, calculates, shapes the response, and opens the transaction for anything that must be saved together.

The proposal comes down to three points. Put one domain in one package, and show layers as **modules** inside it. Ports to other domains are defined small, with `typing.Protocol`, by the package that uses them. Python has no mechanism that blocks imports at run time, so layer direction is blocked in CI with **import-linter contracts**.

## Table

How the layers show up in the proposed layout (`src/shop/orders/` is one domain):

| Layer | In Python | Example name |
|---|---|---|
| No-Dependency Component Layer (L1) | Module functions and values that import no framework | `money.convert()`, frozen dataclasses in `orders/models.py` |
| Ports | `typing.Protocol` in `orders/ports.py` | `PaymentAuthorizer` |
| Shared Base Layer (LM1) | `platform/db.py` — engine, session factory, transaction port | `session_scope()` |
| Data Access Layer (L2), lower tier | `orders/repository.py` | `SqlOrderRepository` |
| Data Access Layer (L2), upper tier | `orders/commands.py`, `orders/queries.py` | `create_order()`, `list_orders()` |
| Use-Case Composition Layer (L3) | `orders/use_cases.py` | `place_order()` |
| Request Entry Layer (Route) | `orders/api.py` | `router = APIRouter(prefix="/orders")` |

The tool that guards each boundary:

| What | Tool |
|---|---|
| Layer direction inside a domain | import-linter `layers` contract |
| Direct imports between domain packages | import-linter `independence` contract |
| Framework imports in L1 | import-linter `forbidden` contract |
| References between command and query services | In the same `layers` contract, write the two modules on one line as `"commands \| queries"` so they cannot import each other |
| Formatting, linting, types and tests | `ruff format --check`, `ruff check`, `mypy` or `pyright`, `pytest` |

## Notes

**The basis.** Follow [PEP 8](https://peps.python.org/pep-0008/) and [PEP 257](https://peps.python.org/pep-0257/) (docstrings). The recommended tools are `uv` (dependencies and virtual environments), [`ruff`](https://docs.astral.sh/ruff/) (formatting and linting), `mypy` or `pyright` (types) and `pytest`. The [`src/` layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) is recommended so that tests exercise the installed package. These are recommendations, not requirements; the kit's own engine uses a flat layout and the standard `unittest`. The example stack for a service backend is FastAPI · SQLAlchemy 2.0 · Pydantic v2, but the layer mapping is the same with other frameworks.

**Names.** Modules, functions and variables are `snake_case`, classes are `CapWords`, and constants are `UPPER_SNAKE_CASE`. Ports get no `I` or `Abstract` prefix; they keep the plain role name. If no state is needed, do not make a class; use module functions. Name modules so their purpose shows (`money.py`, `pagination.py`). Avoid names that can hold anything, such as `helpers.py` or `common.py`; if you really need a place to collect things, use `util`, following the kit's shared naming rules.

**Ports are Protocols.** Python uses structural typing, so an implementation does not need to inherit from the port. Having the using package define only the methods it needs as a `Protocol` is the same principle as Go's "small interfaces defined by the user".

**Errors and transactions.** Give each domain a base exception and put concrete exceptions under it. When wrapping, chain the cause with `raise PlaceOrderError(...) from err`, and do not swallow errors with a broad `except Exception`. The use case (L3) opens the transaction with `with session.begin():`; L2 command functions and repositories only receive the session and do not commit. ORM models are not passed outside L2; they are turned into dataclasses or Pydantic models.

**An example of import-linter contracts.** Write the following in `pyproject.toml` and run `lint-imports` in CI. The contract syntax is in the [import-linter documentation](https://import-linter.readthedocs.io/en/stable/contract_types.html).

```toml
[tool.importlinter]
root_package = "shop"
include_external_packages = true   # needed to forbid outside packages such as fastapi

[[tool.importlinter.contracts]]
name = "Layer direction inside a domain"
type = "layers"
containers = ["shop.orders", "shop.payments"]
# "a | b" on one line are siblings at the same height and cannot import each other. Parentheses mark an optional layer.
layers = ["api", "use_cases", "commands | queries", "repository", "(ports)", "models"]

[[tool.importlinter.contracts]]
name = "No direct imports between domains"
type = "independence"
modules = ["shop.orders", "shop.payments"]

[[tool.importlinter.contracts]]
name = "L1 knows no framework"
type = "forbidden"
source_modules = ["shop.money", "shop.orders.models"]
forbidden_modules = ["fastapi", "sqlalchemy"]
```

**Recording the checker's results.** Even without a profile, you can wrap the checker: `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- lint-imports`. See [Wrap an existing checker](../../guides/wrap-an-existing-checker.md). Kit commands on this page are written `"$STRATA_PYTHON" "$STRATA_KIT/…"`. In a Claude Code session the plugin sets both values; outside a session, `sh <plugin>/hooks/run.sh where` shows them ([Install](../../getting-started/01-install.md)).

**Markers (proposal).** The kit's marker rules have no Python format yet. Following the doc-comment format of the other languages, the proposal is to put `@strata:layer L2` on the last line of the docstring, or `@strata:port L2-OrderQueryService` to name the service as well. What markers are is explained in [Layers and names](../../concepts/layers-and-naming.md).
