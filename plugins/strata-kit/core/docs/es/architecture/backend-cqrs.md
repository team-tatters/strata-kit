# Arquitectura de backend — modelo conceptual

> Fuente canónica: strata-kit `core/docs/es/architecture/backend-cqrs.md`. Las reglas legibles por máquina están en `core/rules/layer-rules.yaml`; el motivo de tener la estructura desde el principio está en `core/docs/es/architecture/prepaid-structure.md`.
> Revisado el 2026-10-29 — se separaron el modelo conceptual independiente del lenguaje y las proyecciones por lenguaje (DEC-2026-10-29-06), se reflejó el significado de las referencias dentro de la misma capa (DEC-2026-09-30-04, strata) y se alineó el sufijo de L3 con CompositeService (DEC-2026-10-29-05).

## Resumen

- Este documento define solo lo que es **igual en todos los lenguajes**: el papel de cada capa, la dirección de dependencia, la prohibición de referencias dentro del mismo nivel y la separación entre comandos y consultas. La disposición y los nombres de directorios, paquetes y módulos, y las herramientas de aplicación, los definen los **documentos de proyección por lenguaje** (tabla al final).
- Las capas solo se referencian de abajo hacia arriba: L1 → LM1 → L2 → LM2 → L3 → Route. Las capas de lógica (el nivel de servicios de L2, LM2, L3) no se referencian **entre elementos del mismo nivel**.
- L2 tiene dos niveles. El nivel inferior es el acceso a datos (Repository, DSL Template); el nivel superior son los servicios (Command, Query). Un servicio usa el nivel inferior, y los elementos del mismo nivel no se usan entre sí.
- Cuando hace falta reutilizar, se añade un LM2 Coordinator. El criterio para agrupar no es "si se reutiliza" sino **"si es la misma preocupación de dominio"**. El cálculo puro que no necesita inyección se extrae a un objeto puro fuera de cualquier nivel.
- Una proyección sigue el framework y los modismos más respaldados en ese ámbito. Las capas no se imponen mediante nombres de directorio. Una capa es un **rol**, y el lenguaje decide con qué estructura física se expresa.

## Capas

Los ID de capa (`L1_Component`, etc.) son identificadores que leen las herramientas y se dejan tal cual; el nombre que leen las personas se escribe con nombre completo y abreviatura juntos, como "Capa de componentes sin dependencias (L1)" (DEC-2026-12-09-10). El número que sigue a la L es la altura, y LM es una capa intermedia que, entre dos capas, ayuda a la que tiene justo encima.

| Capa | Rol | Puede referenciar | Referencia dentro de la misma capa |
|---|---|---|---|
| Capa de componentes sin dependencias (L1) | Funciones puras, constantes y tipos independientes del framework, puertos de transacciones y tipos de contrato de dominio | Ninguna | Permitida (utilidades comunes) |
| Capa de base compartida (LM1) | Base común inyectada en L2 — Base Entity con campos de auditoría, configuración de conexión a BD y caché, interfaces Repository comunes, implementación de los puertos de transacciones | L1 | Permitida |
| Capa de acceso a datos (L2) | Acceso a datos por dominio. Solo control simple; no abre transacciones. **Nivel inferior** Repository, DSL Template; **nivel superior** CommandService, QueryService | L1, LM1 | El nivel inferior no conoce al superior. Prohibido entre elementos del mismo nivel |
| Capa de coordinación de dominio (LM2) | Flujo de negocio reutilizable que agrupa una combinación de elementos L2 de la misma preocupación de dominio | L2 | Prohibida |
| Capa de composición de casos de uso (L3) | Un caso de uso — agrupa, calcula, ordena el resultado con la forma de la respuesta y abre la transacción. CompositeService, Listener (eventos), Task (programación) | LM2, L2 | Prohibida |
| Capa de entrada de peticiones (Route) | Recibe HTTP, valida, inyecta el contexto de autenticación, convierte la respuesta, mapea errores | L3 | Permitida (middleware común) |

### L1 Component

Funciones puras, constantes y tipos que no dependen de ningún framework. Ejemplos: utilidades de fechas, reglas de validación, códigos de error, tipos de página, direcciones de ordenación. Se dividen en comunes (todos los dominios), específicos de un dominio y utilidades generales.

### LM1 Inherite

La base que L2 hereda o recibe por inyección. Base Entity (campos de auditoría como createdAt, updatedAt, createdBy), configuración de conexión a BD y caché, interfaces Repository comunes, base de gestión de transacciones.

### L2 DataLayer — dos niveles

| Nivel | Elementos | Regla |
|---|---|---|
| Nivel inferior — acceso a datos | `Repository` (implementa una interfaz ORM u ODM), `Template` (consultas complejas basadas en DSL) | No referencia al nivel superior. Repository y Template tampoco se referencian entre sí |
| Nivel superior — servicios | `CommandService` (crear, modificar, eliminar; se ejecuta dentro de una transacción abierta desde fuera), `QueryService` (solo lectura) | Usa el nivel inferior. Un servicio no debe referenciar a otro servicio |

- Una función trata una sola entidad. Combinar varias entidades es responsabilidad de LM2 y L3.
- L2 solo hace control simple de datos. CommandService no abre transacciones por su cuenta: se ejecuta dentro de la transacción que abrió L3 (o LM2) y solo declara que necesita una transacción (Spring `MANDATORY`, un `*db.Queries` de Go ligado a la transacción, un argumento `&mut Transaction` en Rust). El almacenamiento solo recibe la transacción o la sesión y no hace commit (DEC-2026-12-09-11).
- Las entidades persistentes no llegan a la entrada (controlador, ruta): lo que la entrada recibe y devuelve son tipos definidos para ese fin, y la conversión termina antes de que la respuesta llegue allí. Fuera del dominio solo se ve el nivel superior, y el nivel inferior se oculta con la visibilidad del lenguaje.
- El lado de consulta puede unir varias tablas y devolver un DTO directamente. El modelo de lectura no necesita pasar por el modelo de dominio.

### LM2 Coordinate

Se coloca cuando una combinación de llamadas L2 de la misma preocupación de dominio se usa en varios L3. El criterio para agrupar no es el número de reutilizaciones sino **si la preocupación de dominio es la misma** — no se meten preocupaciones distintas en un mismo Coordinator solo porque "se llaman juntas". Ejemplos: `PaymentCoordinator` (flujo común del procesamiento de pagos), `ReviewCoordinator` (flujo de la línea de aprobación del dominio de revisión).

### L3 Composite

Ejecuta un caso de uso. Hace tres cosas — **agrupa** varias llamadas a L2 y LM2, **calcula** valores llamando a objetos puros sin inyección y **ordena** el resultado con la forma de respuesta del caso de uso (DEC-2026-12-09-11).

- **La transacción la abre L3.** Sea una entidad o varias que deben guardarse de una vez, L3 la abre mediante el puerto de transacciones. El puerto es una interfaz pequeña sin tipos del framework que se coloca en el propio L3 o en L1; la implementación va en LM1 y se conecta en el punto de entrada. Por eso L3 no necesita referenciar LM1 directamente.
- **A otros dominios, solo por contrato.** No se llama a los L3 ni L2 de otro dominio. Solo se llega a través del contrato que publica el dominio proveedor (fachada, API de consulta, eventos) o de un puerto que tiene el lado que lo usa, y los tipos de contrato se colocan a la altura de L1. Qué lado es dueño del contrato lo decide el binding del lenguaje.

- `{Domain}CommandCompositeService` · `{Domain}QueryCompositeService` — si hay que hacer visible la acción, `{Domain}{Action}CompositeService` (ejemplo: `PaymentRefundCompositeService`)
- `{Domain}Listener` — procesamiento en segundo plano basado en eventos
- `{Domain}Task` — procesamiento en segundo plano basado en programación

"Crear pedido" = `OrderCommandCompositeService.createOrder()`. Un CompositeService corresponde a un conjunto de casos de uso.

### Route Controller

Asigna URIs, valida los parámetros y el cuerpo de la petición, inyecta el contexto de autenticación y autorización, convierte a DTO de respuesta y mapea los errores a estados HTTP. **Un Controller no llama directamente a L2** — incluso el CRUD más simple pasa por L3. Los listeners y las Task programadas también son puntos de entrada que llaman al mismo L3, así que añadir adaptadores de entrada deja intacto el código de los casos de uso.

## Cálculo puro

El cálculo que no necesita inyección, como la conversión de unidades o la evaluación de fórmulas, no se coloca en ningún nivel sino que se extrae a un **objeto puro sin inyección** (Kotlin `object`, función de paquete en Go, función libre en Rust, función de módulo en TS). Así, la prohibición de referencias dentro del mismo nivel nunca obliga a duplicar el cálculo ni a crear un Coordinator de forma forzada.

## Dirección de dependencia

```
Route_Controller
    ↓ (solo L3)
L3_Composite
    ↓ (LM2 o L2)
LM2_Coordinate
    ↓ (solo L2)
L2_DataLayer   nivel superior Command·Query → nivel inferior Repository·Template
    ↓ (L1, LM1)
LM1_Inherite
    ↓ (L1)
L1_Component
```

Las referencias en sentido contrario a la flecha están prohibidas. Las referencias dentro del mismo nivel entre capas de lógica también están prohibidas.

## Comandos y consultas

La separación entre comandos y consultas **no es una división en microservicios sino una separación de rutas dentro del mismo proceso**.

- La ruta de consulta no tiene efectos secundarios, así que moverla a otro almacén o cambiarla (réplica, caché, tabla externa, vista) es barato.
- El límite transaccional de la ruta de comandos se convierte en la línea natural de división al separar servicios.
- Si ambas se separan desde el principio, las capas casi no cambian al pasar de un monolito a varias unidades de despliegue (prepaid-structure).

## Variants

Ambas variants comparten la misma dirección de capas y solo difieren en cómo se trata el lado de escritura de L2. Un proyecto elige una mediante `variant` en `layer-map.yaml` (`cqrs` si no existe).

| | CQRS (por defecto) | ES-CQRS |
|---|---|---|
| Fuente de verdad | Filas actuales de la BD | Registro de eventos |
| Lado de escritura de L2 | CommandService | Aggregate → EventStore (ES Track) |
| Lado de lectura de L2 | QueryService | QueryService (igual) |
| Componentes adicionales | Ninguno | Aggregate, EventStore, Projection |
| Cuándo encaja | CRUD ordinario, dominios simples | Pistas de auditoría, doble eje temporal, dominios basados en eventos |

### ES-CQRS

ES-CQRS sustituye el lado de escritura de L2 por el ES Track. Un comando fluye L3 → Aggregate (emite eventos) → EventStore (persiste) → Projection (actualiza el modelo de lectura) → L2 QueryService, y una consulta fluye L3 → L2 QueryService.

| Componente | Regla |
|---|---|
| Aggregate | El modelo de dominio que emite eventos. Referencia solo a L1 y no referencia directamente a otros Aggregate (se comunican mediante Saga o ProcessManager). Crea eventos tras validar las invariantes |
| EventStore | Referencia solo a L1 y LM1. No referencia directamente a Aggregate ni a Projection. PG + JSONB por defecto, snapshots cuando haga falta |
| Projection | El único puente entre el ES Track y las capas. Síncrono (inline) o asíncrono (outbox) |

| Regla | Contenido | Ámbito |
|---|---|---|
| R1 | El punto de entrada de comandos debe pasar por un CompositeService de L3 | ambas |
| R2 | Un Aggregate no importa ninguna capa que no sea L1 | es-cqrs |
| R3 | L2 DataLayer es de solo lectura (sin CommandService) | es-cqrs |
| R4 | La Projection es el único puente de ES al modelo de lectura | es-cqrs |
| R5 | Prohibida la referencia directa entre Aggregate (se comunican mediante Saga) | es-cqrs |
| R6 | La política de Rebase está en el nivel de la Projection (el Aggregate no conoce la política) | es-cqrs |

El nivel de infraestructura se elige por etapas: projection inline usando solo PG (sin coste adicional, consistencia inmediata) → PG outbox + worker en el proceso → bróker de mensajes → EventStore por servicio + bróker.

## Principios comunes a todos los lenguajes

Aparte de las capas, los principios que se cumplen en cualquier lenguaje están en `principles` del archivo de reglas (DEC-2026-12-09-11). Cómo los expresa cada lenguaje lo deciden los documentos de perfil.

- Un puerto se define pequeño, solo con lo que necesita el lado que lo usa, y un único punto de entrada conecta la implementación.
- Las interfaces y los traits se crean solo en las fronteras donde se intercambia la implementación. No se crean para agrupar código.
- Las dependencias no se buscan por nombre ni por cadena (búsqueda de beans por nombre, service locator). La comprobación estática no ve la referencia de tipo.
- Los paquetes o módulos de dominio no se importan directamente entre sí. A otro dominio se llega por contrato.
- Un ciclo entre módulos es una señal de diseño. Se rompe con eventos o subiendo la preocupación común a LM2.
- Las pruebas pueden usar adaptadores o dobles que el código de producción no puede usar. La comprobación de fronteras excluye las pruebas por defecto y lo declara.

Las herramientas de línea de comandos y los demonios que no tienen forma CQRS usan el grupo de capas `cli`, que traslada la misma idea a **punto de entrada → núcleo → adaptadores**. Los adaptadores hacen control simple con el exterior, el núcleo es donde se agrupa el trabajo y un único punto de entrada elige las implementaciones y las conecta (perfil `cli.go`).

## Proyecciones por lenguaje

El mismo significado de las capas se traslada a la estructura mejor respaldada de cada lenguaje. Hay tres principios comunes: la disposición de las capas se describe con **el recipiente que tiene cualquier proyecto de ese lenguaje** (segmento de paquete, ruta de paquete, ruta de módulo, carpeta y sufijo de archivo); un **recipiente más fuerte** (módulos Gradle, workspace de Cargo, módulos Nest), cuando existe, se pone encima como aquello con lo que el compilador o el contenedor hacen cumplir la dirección (que no exista no es motivo para saltarse la disposición); y los límites los bloquean **el compilador, el sistema de paquetes y el linter de ese lenguaje** (DEC-2026-12-11-09).

| Lenguaje | Stack representativo | Expresión de las capas (en cualquier proyecto) | Recipiente más fuerte encima (cuando existe) | Aplicación de los límites | Documento |
|---|---|---|---|---|---|
| Kotlin·Java | Spring Boot · Spring Data JPA · jOOQ | Segmento de paquete + sufijo (CommandService, CompositeService) | Módulos Gradle — `:data:<domain>` por dominio, `:service:<app>` por unidad de despliegue | ArchUnit (lee este YAML de reglas en tiempo de ejecución); si hay módulos, el compilador y Kotlin `internal` | `profiles/backend.kotlin-spring-cqrs/docs/es/backend-kotlin-spring.md` |
| Go | `net/http` estándar (enrutamiento 1.22) · `pgx` · `sqlc` | Directorios de capa bajo `internal/` (`kit`, `platform`, `dataservice`, `coordinate`, `usecase`, `handler`) y un paquete por preocupación | Ninguno aparte — el paquete ya es un límite de compilación | Sin ciclos de import (compilador), `internal/`, identificadores en minúscula, `depguard` | `profiles/backend.go-service/docs/es/backend-go.md` |
| Rust | `axum` · `tokio` · `sqlx` | Rutas de módulo (kit, domain, infra, app, api) — módulos de nivel superior de un solo crate, `pub(crate)` | Crates del mismo nombre en un workspace de Cargo | En un workspace, dirección de dependencia en `Cargo.toml` (en compilación); en un solo crate, visibilidad y comprobación de las líneas `use` | `profiles/service.rust/docs/es/backend-rust-layers.md` |
| TypeScript | NestJS · (Prisma o TypeORM) | Carpetas bajo `src/<domain>/` (`data/`, `coordinate/`) y sufijo de archivo | Módulo Nest (por dominio) y `exports` — las piezas se reciben del contenedor | Nest DI (un provider no exportado no se puede inyectar), `dependency-cruiser` | `profiles/backend.typescript-nest/docs/es/backend-nest.md` |

Los `language_patterns` de las reglas legibles por máquina (`core/rules/layer-rules.yaml`) incluyen cuatro proyecciones — kotlin, go, rust, typescript — y L2 declara sus dos niveles mediante `tiers` (lower, upper) (orden 2026.10.29-07 task-04, verificación cruzada 2026-10-29). Lo único que leen hoy las herramientas de aplicación es la proyección kotlin (la plantilla de ArchUnit) y los `can_reference` y `cross_reference` a nivel de capa, por lo que `tiers` y la prohibición de referencias dentro del mismo nivel en un mismo dominio siguen siendo una declaración — la aplicación se añadirá en un cambio aparte, tras la medición.

## Extensiones pendientes de decisión (fase de análisis)

De los tres puntos del análisis del 2026-10-29, el primero ya se decidió y los otros dos todavía no son decisiones.

- **Contrato público de un módulo** — decidido (DEC-2026-12-09-11): los demás dominios solo ven el contrato (interfaces, tipos dedicados, eventos) (sección L3 anterior). Si las interfaces de llamada remota se mueven al lado del proveedor y se desacoplan del transporte lo decide el binding del lenguaje.
- **Unidad de escritura como agregado** — cambiar el lado de escritura de L2 de "una entidad" a "un agregado", y ocultar las escrituras a nivel de entidad mediante la visibilidad del módulo. Se trata junto con los dos niveles de L2 anteriores.
- **Propiedad del historial de migraciones por el módulo** — un módulo posee su esquema y sus tablas de historial, y las dependencias de BD entre módulos pasan solo por vistas públicas.
