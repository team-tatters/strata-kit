# Backend Rust — Proyección del modelo conceptual

> Canónico: strata-kit `profiles/service.rust/docs/es/backend-rust-layers.md` (2026-10-29, DEC-2026-10-29-06 — la base de la disposición cambió a rutas de módulo el 2026-12-11, DEC-2026-12-11-09)
> Modelo conceptual: `core/docs/es/architecture/backend-cqrs.md` · estilo de código y marcadores: `profiles/service.rust/docs/es/backend-rust.md` (basado en la Google Rust Style Guide, DEC-2026-10-22-01)

## Resumen

- Las capas se expresan como **rutas de módulo** (`kit`, `domain`, `infra`, `app`, `api`). Esto vale en cualquier proyecto: en un solo crate son los módulos de nivel superior del crate (`src/kit`, `src/domain`, `src/infra`, `src/app`, `src/api`), y en un workspace de Cargo son crates del mismo nombre.
- El workspace es un recipiente más fuerte que se pone encima. Si una dependencia no se declara en `Cargo.toml`, el propio import es un error de compilación, de modo que la dirección de las capas la hace cumplir el compilador **en tiempo de compilación**. Un solo crate se deja como un solo crate: solo se convierte en workspace cuando esa es la tarea.
- Stack de referencia: `axum` (HTTP), `tokio` (runtime), `sqlx` (SQL verificado en compilación), `serde`, `thiserror` (errores de biblioteca) / `anyhow` (errores de binario), `tracing`.
- Los nombres de módulo (de crate, en un workspace) usan el vocabulario común del campo de Rust (domain, app, infra, api), y la tabla de abajo decide a qué capa conceptual corresponde cada uno. Los marcadores (`@strata:layer`) usan los nombres de las capas conceptuales.
- Los traits existen solo en los límites que necesitan sustitución (puertos de repositorio, sistemas externos). No los crees solo para agrupar código (backend-rust.md).

## Disposición

En un solo crate, las cinco capas son módulos bajo `src/`. En un workspace, las mismas cinco son crates bajo `crates/` (`[workspace] members = ["crates/*"]`), y el "Depende de" de abajo se escribe en el `Cargo.toml` de cada crate.

```
src/
  main.rs (o lib.rs)      declara los cinco módulos a medida que hacen falta. Ensamblado que construye las implementaciones de infra y las pasa a app
  kit/          L1      funciones puras, códigos de error, tipos de página. Depende de: nada (serde como mucho)
  domain/       L1 (dominio), puertos  entidades, objetos de valor, comprobación de invariantes, cálculo puro, traits de repositorio (puertos). Depende de: kit
  infra/        LM1, L2 nivel inferior  sqlx PgPool, transacciones, implementaciones de puertos (Repository, consultas). Depende de: kit, domain
  app/          L2 nivel superior, LM2, L3  CommandService, QueryService, Coordinator, UseCase. Depende de: kit, domain (no conoce infra)
  api/          Route   axum Router, handlers, extractores, conversión de respuesta. Depende de: app, infra, kit
```

| Capa conceptual | Módulo (en un workspace, el crate del mismo nombre) | Nombres de ejemplo |
|---|---|---|
| L1 | `kit`, tipos y funciones libres de `domain::<dominio>` | `PageRequest`, `fn convert_unit(...)` |
| LM1 | `infra::db` | configuración de `PgPool`, `with_tx` |
| L2 nivel inferior | `infra::<dominio>` — implementaciones de puertos | `PgOrderRepository`, `order_queries.rs` |
| L2 nivel superior | `app::<dominio>::{command, query}` | `OrderCommandService`, `OrderQueryService` |
| LM2 | `app::<preocupación>::coordinator` | `PaymentCoordinator` |
| L3 | `app::<dominio>::usecase` | `OrderCommandUseCase` |
| Route | `api::<dominio>`, `main` | `async fn create_order(State(app): State<AppState>, Json(body): Json<CreateOrder>)` |

- Lo esencial es que `app` no depende de `infra`. `app` solo ve los traits de puerto de `domain`, y las implementaciones las construye y las aporta un único punto de ensamblado (`main` o, en una biblioteca, la función de entrada del crate). En un workspace, `Cargo.toml` hace cumplir esta dirección. En un solo crate el compilador no la hace cumplir; lo hace la comprobación de capas que ejecuta `cargo test` (tabla de cumplimiento de abajo). Bajo `src/app` no se escribe `use crate::infra`, y bajo `src/domain` y `src/kit` no se escribe `use crate::app` ni `use crate::infra`.
- Solo se exporta lo que necesita la capa siguiente, y los demás límites se marcan con la **visibilidad**. En un workspace, solo lo que se exporta a otros crates es `pub`, lo que se usa solo dentro del crate es `pub(crate)` y lo que está dentro de un módulo es privado. Por ejemplo, los ayudantes de escritura a nivel de entidad de `app` son `pub(crate)` para que `api` no pueda llamarlos directamente. En un solo crate, solo la interfaz del propio crate es `pub`, lo que una capa muestra a la capa siguiente es `pub(crate)` y lo que solo usa su propio módulo es privado o `pub(super)`: el struct Repository se deja privado dentro de `infra::<dominio>` y se llega a él por el puerto.
- La entidad es un tipo de `domain::<dominio>` y lleva el nombre propio de la entidad (`Item`, sin sufijo `Entity` ni `Model`). `app` maneja entidades y puede pasarlas a quien lo llama, y la entidad se detiene antes del camino de entrada (Route). Un struct de fila que solo traslada columnas se deja privado dentro de `infra::<dominio>`.
- **Código existente.** Si lo que lee y escribe el almacenamiento y lo que lo llama para llevar a cabo un trabajo ya están en módulos o crates propios, se sigue esa disposición y no se vuelve a disponer. Si solo hay un archivo de entrada, los tipos de contrato recibidos, configuración y herramientas de prueba, o si todos los archivos están planos en `src/`, no hay disposición y el código se coloca según los módulos de arriba. Cuál de los dos casos es se anota en `.strata/layer-map.yaml` antes de la primera modificación.
- L2 es **un juego por entidad**: cada tabla tiene su propio puerto y su Repository en `infra`, y su propio `<Entity>CommandService` y `<Entity>QueryService`.
- La prohibición de referencias en el mismo nivel (servicio ↔ servicio, casos de uso entre sí) es un límite de módulo dentro de `app`, así que el compilador no puede bloquearla. La comprobación de capas de un solo crate informa de un caso de uso que referencia el caso de uso de otro dominio; no mira dos servicios de un mismo módulo que se usan entre sí. Eso se hace cumplir con visibilidad y revisión. Lo que comparten dos casos de uso no se resuelve llamándose entre sí: se baja a una combinación en `app::<preocupación>::coordinator`.

## Puertos y comandos/consultas

```rust
// src/domain/order/port.rs (en un workspace, crates/domain/src/order/port.rs) — puerto (pertenece al lado consumidor)
pub trait OrderStore: Send + Sync {
    // async fn en un trait público da el aviso async_fn_in_trait (error con -D warnings), así que se escribe en la forma que indica Send
    fn insert(&self, tx: &mut Tx, new: NewOrder) -> impl Future<Output = Result<OrderId, StoreError>> + Send;
}

// src/app/order/usecase.rs — L3
pub struct OrderCommandUseCase<S: OrderStore, P: PaymentAuthorizer> {
    cmd: OrderCommandService<S>,
    payments: P,
}
```

- Escritura: `OrderCommandService` no abre transacciones por su cuenta: se ejecuta dentro de la transacción que recibe (una abstracción en `domain` o un handle que pasa `infra`). El repositorio solo recibe la transacción, sin hacer commit. La transacción la abre y la confirma el caso de uso (L3) (DEC-2026-12-09-11).
- Lectura: `OrderQueryService` coloca los resultados de joins directamente en DTO con `sqlx::query_as!`. El modelo de lectura no tiene que pasar por las entidades de dominio.
- Por defecto, los puertos se escriben con retorno `-> impl Future<Output = …> + Send` (Rust 1.75+) y genéricos, como en el ejemplo anterior. Los traits con `async fn` nativo no pueden usarse como `dyn`, así que si necesitas `Arc<dyn Trait>` porque la implementación debe intercambiarse en tiempo de ejecución, usa el crate `async-trait`.

## Herramientas de un solo crate y shells de Tauri

Las herramientas pequeñas y los shells de Tauri que no tienen forma de comandos y consultas reparten los roles de punto de entrada, núcleo y adaptadores con módulos y visibilidad dentro de un solo crate (DEC-2026-12-09-12). Un servicio con estado almacenado se dispone en los cinco módulos de arriba aunque sea un solo crate.

| Módulo | Rol |
|---|---|
| la parte de ensamblado de `main.rs` y `lib.rs` | configuración, creación de adaptadores, registro del estado y los comandos en el `Builder` de Tauri |
| `commands` (Tauri) o `cli` | capa de entrada de peticiones — las funciones `#[tauri::command]` solo validan la entrada, convierten la respuesta y llaman al núcleo |
| módulos del núcleo | el trabajo en sí. Las funciones externas se definen como traits (puertos) |
| módulos adaptadores | archivos, red, procesos, almacenamiento. Se ocultan con `pub(crate)` |

- Los errores de los comandos de Tauri se serializan hacia la pantalla. En lugar de `Result<_, String>`, implementa `serde::Serialize` en un tipo de error de `thiserror` para que la pantalla distinga el tipo de error.
- Dentro de un solo crate, el compilador no impide la dirección entre módulos. Los adaptadores se dejan como `pub(crate)`, y que el núcleo no llame directamente a los adaptadores se comprueba en la revisión.

## Cumplimiento

| Qué | Herramienta |
|---|---|
| Dirección de las capas (`app` → `infra` prohibido, etc.) | workspace: declaraciones de dependencias en el `Cargo.toml` de cada crate — en tiempo de compilación. No se añade una dependencia para que un import compile: se mueve el código |
| Dirección entre los módulos de capa de un solo crate, y un caso de uso que referencia el caso de uso de otro dominio | el compilador no la hace cumplir — lo hace la comprobación de capas que ejecuta `cargo test`. `python3 $STRATA_KIT/tools/install_checks.py . --apply` instala `tools/strata/check_rust_layers.py` y `tests/strata_layers.rs`. Una ruta `crate::<capa>` que la tabla no permite es una infracción: se mueve el código. No se comprueban las rutas escritas con `super::`, las reexportaciones, las rutas construidas por macros ni dos servicios de un mismo módulo que se usan entre sí — visibilidad y revisión. Un workspace no necesita esta comprobación |
| Exposición fuera del crate o del módulo | `pub(crate)`, `pub(super)`, módulos privados |
| Formato y lint | `cargo fmt --check`, `cargo clippy --no-deps -- -D warnings` |
| Pruebas | `cargo test`; las consultas también se verifican en CI mediante los metadatos sin conexión de `sqlx` (`cargo sqlx prepare`) |

## Marcadores

Escríbelos en comentarios de documentación con el nombre de la capa conceptual (`backend-rust.md` §Marcadores de Strata):

```rust
/// @strata:port L2-OrderQueryService
pub struct OrderQueryService { … }
```
