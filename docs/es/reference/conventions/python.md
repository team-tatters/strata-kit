---
title: Convenciones de Python (propuesta)
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: c0b66643071f
---

# Convenciones de Python (propuesta)

## Resumen

Esta página es para quien quiere aplicar los principios de capas de strata-kit a un proyecto de Python. **El kit todavía no tiene un perfil de Python.** No hay regla de detección para que el asistente reconozca un proyecto de Python, ni plantilla de verificador de capas, ni correspondencia de Python en el archivo de reglas de capas, ni formato de marcador. Esta página es una primera propuesta que traslada a Python los mismos principios que los perfiles de otros lenguajes. Para que entre en el kit hacen falta la documentación del perfil, las plantillas de verificador y una decisión que lo adopte. Hasta entonces, los proyectos de Python empiezan con el perfil `core.generic`, que solo usa la guía común.

El reparto de roles es el mismo que en otros lenguajes. La Capa de acceso a datos (L2) solo hace control de datos simple y no abre transacciones por su cuenta. La Capa de composición de casos de uso (L3) agrupa varias llamadas, calcula, da forma de respuesta y abre la transacción del conjunto que se guarda de una vez.

La propuesta se resume en tres puntos. Cada dominio es un paquete, y las capas se hacen visibles mediante los **módulos** que hay dentro. Los puertos hacia otros dominios los define, pequeños, el paquete que los usa, con `typing.Protocol`. Python no tiene ningún mecanismo que impida imports en tiempo de ejecución, así que la dirección de las capas se protege en la CI con **contratos de import-linter**.

## Tabla

En la ubicación propuesta las capas se hacen visibles así (`src/shop/orders/` es un dominio).

| Capa | En Python | Ejemplo de nombre |
|---|---|---|
| Capa de componentes sin dependencias (L1) | funciones y valores de módulo que no importan ningún framework | `money.convert()`, frozen dataclass en `orders/models.py` |
| Puerto | `typing.Protocol` en `orders/ports.py` | `PaymentAuthorizer` |
| Capa de base compartida (LM1) | `platform/db.py` — motor, factoría de sesiones, puerto de transacciones | `session_scope()` |
| Capa de acceso a datos (L2), nivel inferior | `orders/repository.py` | `SqlOrderRepository` |
| Capa de acceso a datos (L2), nivel superior | `orders/commands.py`, `orders/queries.py` | `create_order()`, `list_orders()` |
| Capa de composición de casos de uso (L3) | `orders/use_cases.py` | `place_order()` |
| Capa de entrada de peticiones (Route) | `orders/api.py` | `router = APIRouter(prefix="/orders")` |

Las herramientas que protegen cada frontera son estas.

| Qué | Herramienta |
|---|---|
| Dirección de las capas dentro de un dominio | contrato `layers` de import-linter |
| Imports directos entre paquetes de dominio | contrato `independence` de import-linter |
| Imports de frameworks en L1 | contrato `forbidden` de import-linter |
| Referencias entre servicios de comandos y servicios de consultas | en el mismo contrato `layers`, los dos módulos se escriben en una sola línea como `"commands \| queries"` para que no puedan importarse entre sí |
| Formato, lint, tipos, pruebas | `ruff format --check`, `ruff check`, `mypy` o `pyright`, `pytest` |

## Notas

**Base.** Se siguen [PEP 8](https://peps.python.org/pep-0008/) y [PEP 257](https://peps.python.org/pep-0257/) (docstrings). Las herramientas recomendadas son `uv` (dependencias y entorno virtual), [`ruff`](https://docs.astral.sh/ruff/) (formato y lint), `mypy` o `pyright` (tipos) y `pytest`. Se recomienda el [layout `src/`](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) para que las pruebas prueben el paquete instalado. Son recomendaciones, no requisitos: el propio motor del kit usa un layout plano y el `unittest` estándar. El stack de ejemplo para un backend de servicio es FastAPI · SQLAlchemy 2.0 · Pydantic v2, pero con otro framework la correspondencia de capas es la misma.

**Nombres.** Módulos, funciones y variables en `snake_case`, clases en `CapWords`, constantes en `UPPER_SNAKE_CASE`. Los puertos no llevan el prefijo `I` ni `Abstract`; se quedan con el nombre de su rol. Si no hace falta estado, no se crea una clase, sino una función de módulo. Los nombres de módulo dejan ver su propósito (`money.py`, `pagination.py`). Se evitan nombres en los que cabe cualquier cosa, como `helpers.py` o `common.py`, y si de verdad hace falta un lugar donde reunir cosas, se usa `util`, según la regla común de nombres del kit.

**Los puertos son Protocol.** Python tiene tipado estructural, así que la implementación no necesita heredar del puerto. Que el paquete que lo usa defina con `Protocol` solo los métodos que necesita es el mismo principio que la «interfaz pequeña definida en el lado que la usa» de Go.

**Errores y transacciones.** Cada dominio tiene una excepción base y las excepciones concretas van por debajo de ella. Al envolver, se encadena la causa con `raise PlaceOrderError(...) from err`, y no se tragan los errores con un `except Exception` amplio. Las transacciones las abre el caso de uso (L3) con `with session.begin():`, y las funciones de comando y el repositorio de L2 solo reciben la sesión, sin hacer commit. Los modelos ORM no salen de L2; se convierten en dataclass o en modelos de Pydantic.

**Ejemplo de contratos de import-linter.** Escribe lo siguiente en `pyproject.toml` y ejecuta `lint-imports` en la CI. La sintaxis de los contratos está en la [documentación de import-linter](https://import-linter.readthedocs.io/en/stable/contract_types.html).

```toml
[tool.importlinter]
root_package = "shop"
include_external_packages = true   # necesario para prohibir paquetes externos como fastapi

[[tool.importlinter.contracts]]
name = "Dirección de las capas dentro de un dominio"
type = "layers"
containers = ["shop.orders", "shop.payments"]
# "a | b" en una línea son hermanos a la misma altura: no pueden importarse entre sí. Entre paréntesis, una capa que puede no existir.
layers = ["api", "use_cases", "commands | queries", "repository", "(ports)", "models"]

[[tool.importlinter.contracts]]
name = "Prohibidos los imports directos entre dominios"
type = "independence"
modules = ["shop.orders", "shop.payments"]

[[tool.importlinter.contracts]]
name = "L1 no conoce ningún framework"
type = "forbidden"
source_modules = ["shop.money", "shop.orders.models"]
forbidden_modules = ["fastapi", "sqlalchemy"]
```

**Registrar los resultados de las comprobaciones.** Aunque no haya perfil, sí se puede envolver el verificador: `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- lint-imports`. Los detalles están en [Envolver un verificador existente](../../guides/wrap-an-existing-checker.md). Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. En una sesión de Claude Code, el plugin define ambos valores; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../../getting-started/01-install.md)).

**Marcadores (propuesta).** Las reglas de marcadores del kit todavía no tienen un formato para Python. Siguiendo el formato de comentarios de documentación de otros lenguajes, se propone poner en la última línea del docstring `@strata:layer L2` y, cuando también se anota el nombre del servicio, `@strata:port L2-OrderQueryService`. Qué es un marcador se explica en [Capas y nombres](../../concepts/layers-and-naming.md).
