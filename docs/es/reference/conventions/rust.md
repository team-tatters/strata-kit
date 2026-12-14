---
title: Convenciones de Rust
status: ready   # draft | ready — solo se publican las páginas ready
translated_from: 551b84e31376
---

# Convenciones de Rust

## Resumen

Esta página es para quien construye en Rust un servicio, un shell nativo (Tauri) o una herramienta pequeña y quiere saber cómo colocar las capas en módulos y crates y cómo proteger la dirección de las capas. El perfil es `service.rust` y sigue en draft. Eso significa que tiene documentación y reglas, y que el kit tiene una comprobación de capas para un solo crate, pero aún no hay registro de haber ejecutado esa comprobación en un proyecto real. El 2026-12-12 la comprobación pasó sin hallazgos en cinco árboles dispuestos según esta convención, e informó de todas las infracciones añadidas a mano.

Las capas se hacen visibles como cinco **rutas de módulo** (`kit`, `domain`, `infra`, `app`, `api`). Esto vale en cualquier proyecto. En un solo crate son los módulos de nivel superior del crate, y en un workspace de Cargo son crates del mismo nombre. En un workspace, importar una dependencia que no está declarada en `Cargo.toml` da un error de compilación, así que la dirección de las capas la protege el compilador. Un solo crate se deja como un solo crate, y solo se convierte en workspace cuando esa es la tarea. En ambos casos, la clave es que `app` no conozca `infra`. Las herramientas pequeñas y los shells de Tauri que no tienen forma de comandos y consultas reparten los roles de punto de entrada, núcleo y adaptadores con módulos y visibilidad dentro de un solo crate.

Un proyecto que ya contiene su almacenamiento y sus casos de uso en módulos o crates propios conserva esa disposición. Un proyecto que solo tiene un archivo de entrada y configuración, o en el que todos los archivos están planos en `src/`, se considera sin disposición y se coloca según los módulos de arriba. Cuál de los dos casos es se anota en `.strata/layer-map.yaml` antes de la primera modificación.

El reparto de roles es el mismo que en otros lenguajes. La Capa de acceso a datos (L2) solo hace control de datos simple y no abre transacciones por su cuenta. La Capa de composición de casos de uso (L3) agrupa varias llamadas, calcula, da forma de respuesta y abre la transacción del conjunto que se guarda de una vez.

Las reglas completas están en la [documentación de capas](../../../../profiles/service.rust/docs/es/backend-rust-layers.md) y en la [documentación de estilo de código](../../../../profiles/service.rust/docs/es/backend-rust.md).

## Tabla

La correspondencia entre módulos y capas de un servicio es esta. En un workspace son crates del mismo nombre.

| Módulo | Capa | Qué contiene | Módulos que puede referenciar |
|---|---|---|---|
| `kit` | Capa de componentes sin dependencias (L1) | funciones puras, códigos de error, tipos de paginación | ninguno (serde, como mucho) |
| `domain` | L1 (dominio) y puertos | entidades, objetos de valor, comprobación de invariantes, traits de repositorio | `kit` |
| `infra` | Capa de base compartida (LM1), Capa de acceso a datos (L2) nivel inferior | pool de BD y transacciones, implementaciones de los puertos | `kit`, `domain` |
| `app` | L2 nivel superior, Capa de coordinación de dominio (LM2), Capa de composición de casos de uso (L3) | CommandService, QueryService, Coordinator, UseCase | `kit`, `domain` |
| `api`, `main` | Capa de entrada de peticiones (Route) | router y handlers de axum, ensamblado que inyecta las implementaciones en `app` | `app`, `infra`, `kit` |

Las herramientas pequeñas y los shells de Tauri que no tienen forma de comandos y consultas dividen su único crate así.

| Módulo | Qué hace |
|---|---|
| la parte de ensamblado de `main.rs` y `lib.rs` | configuración, creación de adaptadores, registro del estado y los comandos en el `Builder` de Tauri |
| `commands` (Tauri) o `cli` | la capa de entrada de peticiones. Las funciones `#[tauri::command]` solo validan la entrada, convierten la respuesta y llaman al núcleo |
| módulos del núcleo | el trabajo en sí. Definen como traits las funciones externas que necesitan |
| módulos adaptadores | archivos, red, procesos, almacenamiento. Se ocultan fuera del crate con `pub(crate)` |

Estas son las herramientas que protegen cada frontera.

| Qué | Herramienta |
|---|---|
| Dirección de las capas en un workspace (dependencias de `app` hacia `infra`, etc.) | declaración de dependencias en el `Cargo.toml` de cada crate — en tiempo de compilación |
| Dirección entre los módulos de capa de un solo crate, y un caso de uso que referencia el caso de uso de otro dominio | la comprobación de capas del kit: se instala con `"$STRATA_PYTHON" "$STRATA_KIT/tools/install_checks.py" . --apply`, que escribe `tools/strata/check_rust_layers.py` y `tests/strata_layers.rs`, de modo que `cargo test` ejecuta la comprobación. No se comprueban las rutas escritas con `super::`, las reexportaciones ni las rutas construidas por macros — revisión |
| Exposición fuera del crate | `pub(crate)`, módulos privados |
| Otras referencias entre módulos del mismo crate (por ejemplo, dos servicios de un mismo módulo que se usan entre sí) | ni el compilador ni la comprobación de capas lo impiden — visibilidad y revisión |
| Formato, lint, pruebas | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings`, `cargo test` |

## Notas

**Los niveles se separan con la visibilidad.** Solo se exporta lo que necesita la capa siguiente, y las demás fronteras se marcan con la visibilidad. En un workspace, solo lo que se exporta a otros crates es `pub`, lo que solo se usa dentro del crate es `pub(crate)`, y lo que queda dentro de un módulo es privado. En un solo crate, solo la interfaz del propio crate es `pub`, lo que una capa muestra a la capa siguiente es `pub(crate)`, y lo que solo usa su propio módulo es privado o `pub(super)`. Por ejemplo, en un workspace, si los helpers de escritura por entidad de `app` se dejan como `pub(crate)`, `api` no puede llamarlos directamente. En un servicio, `infra` contiene a la vez la base compartida y el nivel inferior de L2, así que entre los dos no vigila el compilador, sino la visibilidad de los módulos y la revisión.

**Los casos de uso no se usan entre sí.** Lo que comparten dos casos de uso se baja a una combinación en `app::<asunto>::coordinator`, y cada caso de uso la llama. Una combinación no tiene estado y no abre transacciones.

**Puertos y asincronía.** Un puerto es un trait que pertenece al lado que lo usa (`domain` o un módulo del núcleo). Si se escribe `async fn` tal cual en un trait público, no se puede prometer que el future devuelto sea `Send`, el compilador da el aviso `async_fn_in_trait` y, con la puerta `-D warnings`, se convierte en error. Los puertos que se vayan a usar en el multihilo de tokio escriben `Send` en el tipo de retorno ([blog de Rust](https://blog.rust-lang.org/2023/12/21/async-fn-rpit-in-traits.html)).

```rust
pub trait OrderStore {
    fn insert(&self, order: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}
```

El crate `async-trait` solo se usa cuando hay que intercambiar la implementación en tiempo de ejecución y por tanto hace falta `Arc<dyn Trait>`. Los traits que hacen de interfaz solo se crean en las fronteras donde se va a intercambiar algo, no para agrupar código.

**Transacciones.** El `OrderCommandService` de L2 no abre transacciones por su cuenta: se ejecuta dentro de la transacción que recibe (algo como `&mut sqlx::Transaction`). El repositorio solo recibe la transacción, sin hacer commit. El caso de uso (L3) abre la transacción, llama a varias operaciones de L2 y luego hace commit. Para la lectura, `OrderQueryService` pone el resultado de la consulta directamente en un DTO con `sqlx::query_as!`, sin necesidad de pasar por entidades de dominio.

**Errores de los comandos de Tauri.** Los errores de `#[tauri::command]` se serializan y llegan a la pantalla. No los aplastes en `Result<_, String>`: implementa `serde::Serialize` en un tipo de error creado con `thiserror` para que la pantalla pueda distinguir el tipo de error.

**Nombres, errores y herramientas.** Los nombres siguen las [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/naming.html) (`as_`, `to_`, `into_`, getters sin `get_`, `new` y `try_new`, sufijo `Ext`). Una simple ausencia es `Option`, si el llamador necesita saber qué pasó es `Result`, y los bugs y las violaciones de invariantes son `panic!`; los errores de biblioteca usan `thiserror` y los de binario, `anyhow`. En lugar de `unwrap()` se usa `?` o un `expect("...")` que indique el motivo. El formato es el predeterminado de [rustfmt](https://rust-lang.github.io/rustfmt/), cero advertencias de `cargo clippy` es el umbral de la CI, y todo bloque `unsafe` lleva un `// SAFETY:` con el motivo. Los lints comunes del workspace se escriben una sola vez en `[workspace.lints]`, y la versión mínima de Rust soportada se indica con `rust-version`.

**Registrar los resultados de las comprobaciones.** Si envuelves la comprobación de capas instalada en un solo crate así, `"$STRATA_PYTHON" "$STRATA_KIT/kb" enforce run --family layers -- python3 tools/strata/check_rust_layers.py .`, el resultado de cada ejecución queda en el vault. Un workspace no necesita esta comprobación: el `Cargo.toml` de cada crate mantiene la dirección. Los detalles están en [Envolver un verificador existente](../../guides/wrap-an-existing-checker.md). Los comandos del kit de esta página se escriben `"$STRATA_PYTHON" "$STRATA_KIT/…"`. En una sesión de Claude Code, el plugin define ambos valores; fuera de una sesión, `sh <plugin>/hooks/run.sh where` los muestra ([Instalación](../../getting-started/01-install.md)).

**Marcadores.** Se dejan en el comentario de documentación. La capa del archivo es `/// @strata:layer L2`, y cuando también se anota el nombre del servicio, `/// @strata:port L2-OrderQueryService`. Qué es un marcador se explica en [Capas y nombres](../../concepts/layers-and-naming.md).
